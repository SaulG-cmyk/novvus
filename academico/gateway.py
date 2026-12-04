"""Pasarela de la edición empresarial de Novvus.

Además de firmar las peticiones internas y enrutarlas, esta pasarela:
- autentica usuarios reales contra PostgreSQL (scrypt + sesiones opacas);
- aplica permisos por rol y módulo;
- registra una bitácora de acceso y cambios;
- limita intentos de acceso y peticiones por usuario;
- conserva la autenticación básica de la demo académica para no romper el
  contrato existente ni la verificación automatizada.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import hmac
import logging
import os
import re
import threading
import time
from collections import deque
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
from auth_core import (
    ACCIONES,
    ROLES,
    es_admin,
    hash_password,
    hash_token,
    modulos_permitidos,
    nuevo_token,
    permisos_de,
    puede,
    rol_valido,
    validar_password,
    verify_password,
)
from auth_core import (
    MODULOS as MODULOS_CORE,
)
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool
from pydantic import BaseModel, Field

log = logging.getLogger("novvus.gateway")

SECRET = os.environ["NOVVUS_INTERNAL_HMAC_SECRET"]
ORG = os.environ["NOVVUS_ORG_ID"]
USER = os.environ.get("NOVVUS_USER_ID", "")
PERMS = os.environ.get("NOVVUS_PERMS", "*")

WEB_USER = os.environ.get("WEB_USER", "")
WEB_PASSWORD = os.environ.get("WEB_PASSWORD", "")
SESSION_HOURS = max(1, int(os.environ.get("NOVVUS_SESSION_HOURS", "12")))
REMEMBER_DAYS = max(1, int(os.environ.get("NOVVUS_REMEMBER_DAYS", "30")))
# La autenticación Basic existe solo para conservar el contrato de la demo
# académica. En la edición empresarial se desactiva por defecto.
LEGACY_BASIC = os.environ.get("NOVVUS_LEGACY_BASIC", "false").strip().lower() in {
    "1",
    "true",
    "yes",
    "si",
    "sí",
}
DB_URL = os.environ.get("NOVVUS_DATABASE_URL", "").replace(
    "postgresql+psycopg", "postgresql"
)

ENTITLEMENT = "not_required"
FEATURES = ""

MODULOS: dict[str, tuple[str, str]] = {
    "auditorias": (
        "http://auditorias:8100",
        "audits,audit_findings,audit_checklists,audit_reports",
    ),
    # `processes` existe pero desactiva su API en el modelo; no se ofrece en la UI.
    "automatizacion": (
        "http://automatizacion:8100",
        "process_steps,process_executions,process_logs,notifications",
    ),
    "facturacion": ("http://facturacion:8100", "invoices,invoice_lines,payments"),
    "inventario": ("http://inventario:8100", "products,stock_items,stock_movements"),
    "logistica": (
        "http://logistica:8100",
        "shipments,delivery_orders,warehouses,carriers,vehicles",
    ),
    "reclutamiento": (
        "http://reclutamiento:8100",
        "candidates,applications,interviews,offers,job_positions",
    ),
}

assert set(MODULOS) == set(MODULOS_CORE)  # la matriz de permisos cubre todos los módulos

AUTH_SQL = Path(__file__).resolve().parent / "migrations-extra" / "seguridad" / "0001_auth.sql"


@dataclass(frozen=True)
class Principal:
    user_id: str
    username: str
    display_name: str
    role: str
    org_id: str
    email: str | None = None
    legacy: bool = False
    expires_at: str | None = None

    @property
    def permisos(self) -> dict[str, list[str]]:
        return permisos_de(self.role)


# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------

pool: ConnectionPool | None = None
_dummy_hash: str | None = None


def _abrir_pool() -> None:
    global pool
    if not DB_URL:
        log.warning("NOVVUS_DATABASE_URL no está definida; solo se usará Basic.")
        return
    pool = ConnectionPool(
        DB_URL,
        min_size=1,
        max_size=8,
        kwargs={"row_factory": dict_row},
        open=False,
    )
    pool.open(wait=True, timeout=30)


def _aplicar_esquema() -> None:
    if pool is None or not AUTH_SQL.exists():
        return
    sql = AUTH_SQL.read_text(encoding="utf-8")
    with pool.connection() as conn, conn.cursor() as cur:
        for statement in sql.split(";"):
            if statement.strip():
                cur.execute(statement)


def _bootstrap_admin() -> None:
    if pool is None or not WEB_USER or not WEB_PASSWORD:
        return
    with pool.connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) AS total FROM academico.users WHERE org_id = %s",
            (ORG,),
        )
        if cur.fetchone()["total"]:
            return
        cur.execute(
            """
            INSERT INTO academico.users
                (org_id, username, email, display_name, password_hash, role, is_active)
            VALUES (%s, %s, %s, %s, %s, 'admin', TRUE)
            """,
            (
                ORG,
                WEB_USER,
                f"{WEB_USER}@novvus.local",
                "Administrador",
                hash_password(WEB_PASSWORD),
            ),
        )
        log.info("Usuario administrador inicial creado: %s", WEB_USER)


def _iniciar_base() -> None:
    global _dummy_hash
    if not DB_URL:
        return
    ultimo_error: Exception | None = None
    for intento in range(1, 31):
        try:
            _abrir_pool()
            _aplicar_esquema()
            _bootstrap_admin()
            _dummy_hash = hash_password("dummy-password-para-tiempo-constante")
            log.info("Capa de identidad lista (intento %s).", intento)
            return
        except Exception as error:  # pragma: no cover - depende del arranque real
            ultimo_error = error
            if pool is not None:
                with suppress(Exception):
                    pool.close()
            log.warning("Base de datos no disponible (intento %s/30): %s", intento, error)
            time.sleep(2)
    raise RuntimeError(f"No se pudo inicializar la base de datos: {ultimo_error}")


@asynccontextmanager
async def lifespan(_: FastAPI):
    await asyncio.to_thread(_iniciar_base)
    try:
        yield
    finally:
        if pool is not None:
            pool.close()


app = FastAPI(
    title="Novvus pasarela",
    version="2.0",
    description="Pasarela HMAC con identidad, permisos y auditoría.",
    lifespan=lifespan,
)


def _db() -> ConnectionPool:
    if pool is None:
        raise HTTPException(
            status_code=503,
            detail="La base de datos de identidad no está disponible.",
        )
    return pool


def _ip(request: Request) -> str:
    reenviada = request.headers.get("x-forwarded-for", "")
    return (
        request.headers.get("x-real-ip")
        or (reenviada.split(",")[0].strip() if reenviada else "")
        or (request.client.host if request.client else "")
        or "-"
    )


# ---------------------------------------------------------------------------
# Límites de uso
# ---------------------------------------------------------------------------

_limites: dict[str, deque[float]] = {}
_limites_lock = threading.Lock()


def _permitir(clave: str, maximo: int, ventana: float) -> tuple[bool, int]:
    ahora = time.monotonic()
    with _limites_lock:
        cola = _limites.setdefault(clave, deque())
        while cola and ahora - cola[0] > ventana:
            cola.popleft()
        if len(cola) >= maximo:
            espera = int(ventana - (ahora - cola[0])) + 1
            return False, espera
        cola.append(ahora)
        if len(_limites) > 5000:
            for k in list(_limites):
                if not _limites[k]:
                    del _limites[k]
        return True, 0


# ---------------------------------------------------------------------------
# Auditoría
# ---------------------------------------------------------------------------


def _auditar_sync(
    principal: Principal | None,
    accion: str,
    request: Request,
    status_code: int | None,
    *,
    modulo: str | None = None,
    recurso: str | None = None,
    username: str | None = None,
    detalle: dict[str, Any] | None = None,
) -> None:
    if pool is None:
        return
    try:
        with pool.connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO academico.audit_log
                    (org_id, user_id, username, action, module, resource,
                     method, path, status_code, ip, detail)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    principal.org_id if principal else ORG,
                    principal.user_id if principal else None,
                    principal.username if principal else username,
                    accion,
                    modulo,
                    recurso,
                    request.method,
                    request.url.path,
                    status_code,
                    _ip(request),
                    Jsonb(detalle) if detalle is not None else None,
                ),
            )
    except Exception as error:  # pragma: no cover - la auditoría no debe tumbar la API
        log.warning("No se pudo registrar la auditoría: %s", error)


async def auditar(*args: Any, **kwargs: Any) -> None:
    await asyncio.to_thread(_auditar_sync, *args, **kwargs)


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------


def _usuario_por_login(login: str) -> dict[str, Any] | None:
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, org_id, username, email, display_name, role,
                   password_hash, is_active
            FROM academico.users
            WHERE org_id = %s
              AND (lower(username) = lower(%s) OR lower(email) = lower(%s))
            LIMIT 1
            """,
            (ORG, login, login),
        )
        return cur.fetchone()


def _usuario_por_id(user_id: str) -> dict[str, Any] | None:
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, org_id, username, email, display_name, role,
                   password_hash, is_active, created_at, last_login_at
            FROM academico.users
            WHERE id = %s AND org_id = %s
            """,
            (user_id, ORG),
        )
        return cur.fetchone()


def _crear_sesion(
    user_id: str,
    token_hash: str,
    expires_at: datetime,
    ip: str,
    user_agent: str,
) -> None:
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM academico.sessions WHERE expires_at < now()")
        cur.execute(
            """
            INSERT INTO academico.sessions
                (user_id, token_hash, expires_at, ip, user_agent)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (user_id, token_hash, expires_at, ip, user_agent[:300]),
        )
        cur.execute(
            "UPDATE academico.users SET last_login_at = now() WHERE id = %s",
            (user_id,),
        )


def _sesion_por_token(token_hash: str) -> dict[str, Any] | None:
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT s.id AS session_id, s.expires_at,
                   u.id, u.org_id, u.username, u.email, u.display_name,
                   u.role, u.is_active
            FROM academico.sessions s
            JOIN academico.users u ON u.id = s.user_id
            WHERE s.token_hash = %s
              AND s.expires_at > now()
              AND u.is_active
            LIMIT 1
            """,
            (token_hash,),
        )
        fila = cur.fetchone()
        if fila:
            cur.execute(
                "UPDATE academico.sessions SET last_seen_at = now() WHERE id = %s",
                (fila["session_id"],),
            )
        return fila


def _borrar_sesion(token_hash: str) -> None:
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM academico.sessions WHERE token_hash = %s",
            (token_hash,),
        )


def _borrar_sesiones_de(user_id: str, excepto: str | None = None) -> None:
    with _db().connection() as conn, conn.cursor() as cur:
        if excepto:
            cur.execute(
                "DELETE FROM academico.sessions WHERE user_id = %s AND token_hash <> %s",
                (user_id, excepto),
            )
        else:
            cur.execute("DELETE FROM academico.sessions WHERE user_id = %s", (user_id,))


def _token_de(request: Request) -> str | None:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip() or None
    return None


def _basic_principal(request: Request) -> Principal | None:
    if not LEGACY_BASIC:
        return None
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("basic ") or not WEB_USER or not WEB_PASSWORD:
        return None
    try:
        decodificado = base64.b64decode(header[6:].strip(), validate=True).decode("utf-8")
        username, password = decodificado.split(":", 1)
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return None
    usuario_ok = hmac.compare_digest(username.encode(), WEB_USER.encode())
    clave_ok = hmac.compare_digest(password.encode(), WEB_PASSWORD.encode())
    if not (usuario_ok and clave_ok):
        return None
    return Principal(
        user_id=USER or "00000000-0000-0000-0000-000000000001",
        username=WEB_USER,
        display_name="Administrador",
        role="admin",
        org_id=ORG,
        legacy=True,
    )


async def require_principal(request: Request) -> Principal:
    """Acepta Bearer (usuarios reales) o Basic (compatibilidad académica)."""
    principal = _basic_principal(request)
    if principal is not None:
        return principal

    token = _token_de(request)
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Se requiere iniciar sesión.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    fila = await asyncio.to_thread(_sesion_por_token, hash_token(token))
    if not fila:
        raise HTTPException(
            status_code=401,
            detail="La sesión expiró o no es válida.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Principal(
        user_id=str(fila["id"]),
        username=fila["username"],
        display_name=fila["display_name"],
        role=fila["role"],
        org_id=str(fila["org_id"]),
        email=fila["email"],
        expires_at=fila["expires_at"].isoformat(),
    )


def _exigir_admin(principal: Principal) -> None:
    if not es_admin(principal.role):
        raise HTTPException(status_code=403, detail="Se requiere el rol de administrador.")


# ---------------------------------------------------------------------------
# Modelos de entrada
# ---------------------------------------------------------------------------


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=1, max_length=200)
    remember: bool = False


class PasswordIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=200)
    new_password: str = Field(min_length=1, max_length=200)


class UsuarioIn(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    email: str = Field(min_length=3, max_length=200)
    display_name: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=1, max_length=200)


class UsuarioPatch(BaseModel):
    email: str | None = Field(default=None, max_length=200)
    display_name: str | None = Field(default=None, max_length=120)
    role: str | None = Field(default=None, max_length=30)
    password: str | None = Field(default=None, max_length=200)
    is_active: bool | None = None


_username_re = re.compile(r"^[A-Za-z0-9._-]{3,40}$")
_email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validar_usuario(datos: UsuarioIn) -> None:
    if not _username_re.match(datos.username):
        raise HTTPException(
            400,
            "El usuario debe tener entre 3 y 40 caracteres: letras, números, "
            "punto, guion o guion bajo.",
        )
    if not _email_re.match(datos.email):
        raise HTTPException(400, "El correo no tiene un formato válido.")
    if not rol_valido(datos.role):
        raise HTTPException(400, "El rol indicado no existe.")
    error = validar_password(datos.password)
    if error:
        raise HTTPException(400, error)


# ---------------------------------------------------------------------------
# Endpoints de sesión
# ---------------------------------------------------------------------------


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "gateway"}


@app.post("/auth/login")
async def login(datos: LoginIn, request: Request) -> dict[str, Any]:
    login_normalizado = datos.username.strip()
    permitido, espera = _permitir(
        f"login:{_ip(request)}:{login_normalizado.lower()}", 10, 300
    )
    if not permitido:
        await auditar(
            None, "login_bloqueado", request, 429, username=login_normalizado
        )
        raise HTTPException(
            status_code=429,
            detail="Demasiados intentos. Espera unos minutos antes de volver a probar.",
            headers={"Retry-After": str(espera)},
        )

    fila = await asyncio.to_thread(_usuario_por_login, login_normalizado)
    if not fila or not verify_password(datos.password, fila["password_hash"]):
        # Mantener un costo similar cuando el usuario no existe.
        if _dummy_hash:
            verify_password(datos.password, _dummy_hash)
        await auditar(
            None, "login_fallido", request, 401, username=login_normalizado
        )
        raise HTTPException(401, "Usuario o contraseña incorrectos.")
    if not fila["is_active"]:
        await auditar(
            None, "login_inactivo", request, 403, username=login_normalizado
        )
        raise HTTPException(403, "El usuario está desactivado.")

    token = nuevo_token()
    horas = REMEMBER_DAYS * 24 if datos.remember else SESSION_HOURS
    expira = datetime.now(UTC) + timedelta(hours=horas)
    principal = Principal(
        user_id=str(fila["id"]),
        username=fila["username"],
        display_name=fila["display_name"],
        role=fila["role"],
        org_id=str(fila["org_id"]),
        email=fila["email"],
        expires_at=expira.isoformat(),
    )
    await asyncio.to_thread(
        _crear_sesion,
        principal.user_id,
        hash_token(token),
        expira,
        _ip(request),
        request.headers.get("user-agent", ""),
    )
    await auditar(principal, "login", request, 200)
    return {
        "token": token,
        "expires_at": expira.isoformat(),
        "user": {
            "id": principal.user_id,
            "username": principal.username,
            "display_name": principal.display_name,
            "email": fila["email"],
            "role": principal.role,
            "org_id": principal.org_id,
        },
        "permissions": principal.permisos,
    }


@app.post("/auth/logout")
async def logout(request: Request) -> dict[str, bool]:
    token = _token_de(request)
    principal: Principal | None = _basic_principal(request)
    if principal is None and token:
        fila = await asyncio.to_thread(_sesion_por_token, hash_token(token))
        if fila:
            principal = Principal(
                user_id=str(fila["id"]),
                username=fila["username"],
                display_name=fila["display_name"],
                role=fila["role"],
                org_id=str(fila["org_id"]),
                email=fila["email"],
            )
    if token:
        with suppress(HTTPException):
            await asyncio.to_thread(_borrar_sesion, hash_token(token))
    if principal:
        await auditar(principal, "logout", request, 200)
    return {"ok": True}


@app.get("/auth/me")
async def me(request: Request) -> dict[str, Any]:
    principal = await require_principal(request)
    return {
        "user": {
            "id": principal.user_id,
            "username": principal.username,
            "display_name": principal.display_name,
            "email": principal.email,
            "role": principal.role,
            "org_id": principal.org_id,
            "legacy": principal.legacy,
        },
        "permissions": principal.permisos,
        "modules": modulos_permitidos(principal.role),
        "expires_at": principal.expires_at,
    }


@app.post("/auth/password")
async def cambiar_password(datos: PasswordIn, request: Request) -> dict[str, bool]:
    principal = await require_principal(request)
    if principal.legacy:
        raise HTTPException(
            400,
            "La sesión de demostración no permite cambiar contraseñas. Usa un usuario real.",
        )
    fila = await asyncio.to_thread(_usuario_por_id, principal.user_id)
    if not fila or not verify_password(datos.current_password, fila["password_hash"]):
        raise HTTPException(400, "La contraseña actual no es correcta.")
    error = validar_password(datos.new_password)
    if error:
        raise HTTPException(400, error)
    token = _token_de(request)
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE academico.users SET password_hash = %s, updated_at = now() WHERE id = %s",
            (hash_password(datos.new_password), principal.user_id),
        )
    await asyncio.to_thread(
        _borrar_sesiones_de, principal.user_id, hash_token(token) if token else None
    )
    await auditar(principal, "password_cambio", request, 200)
    return {"ok": True}


# ---------------------------------------------------------------------------
# Módulos y proxy
# ---------------------------------------------------------------------------


@app.get("/modulos")
async def modulos(request: Request) -> dict[str, dict[str, Any]]:
    principal = await require_principal(request)
    salida: dict[str, dict[str, Any]] = {}
    for nombre, (_, recursos) in MODULOS.items():
        if not puede(principal.role, nombre, "read"):
            continue
        acciones = [accion for accion in ACCIONES if puede(principal.role, nombre, accion)]
        salida[nombre] = {
            "url": f"/api/{nombre}",
            "recursos": recursos.split(","),
            "acciones": acciones,
        }
    return salida


@app.get("/api/{module}/meta")
async def meta_modulo(module: str, request: Request) -> dict[str, Any]:
    principal = await require_principal(request)
    if module not in MODULOS:
        return JSONResponse({"detail": f"módulo desconocido: {module}"}, status_code=404)
    base_url = MODULOS[module][0]
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream = await client.get(
                f"{base_url}/_novvus/meta",
                headers=_signed_headers("GET", "/_novvus/meta", principal),
            )
    except httpx.HTTPError as error:
        await auditar(principal, "error_modulo", request, 502, modulo=module, recurso="_meta")
        return JSONResponse({"detail": "No se pudo contactar con el módulo."}, status_code=502)
    await auditar(principal, "lectura", request, upstream.status_code, modulo=module, recurso="_meta")
    return JSONResponse(content=upstream.json(), status_code=upstream.status_code)


@app.api_route(
    "/api/{module}/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE", "PUT"],
)
async def proxy(module: str, path: str, request: Request) -> Response:
    principal = await require_principal(request)
    if module not in MODULOS:
        return JSONResponse({"detail": f"módulo desconocido: {module}"}, status_code=404)

    recurso = path.split("/", 1)[0] or "*"
    accion = "read" if request.method in {"GET", "HEAD", "OPTIONS"} else "write"
    if not puede(principal.role, module, accion):
        await auditar(
            principal,
            "permiso_denegado",
            request,
            403,
            modulo=module,
            recurso=recurso,
            detalle={"accion": accion},
        )
        return JSONResponse(
            {"detail": f"Tu rol no permite {accion} en {module}."},
            status_code=403,
        )

    permitido, espera = _permitir(f"api:{principal.user_id}", 300, 60)
    if not permitido:
        await auditar(principal, "limite_api", request, 429, modulo=module, recurso=recurso)
        return JSONResponse(
            {"detail": "Demasiadas peticiones. Intenta de nuevo en un momento."},
            status_code=429,
            headers={"Retry-After": str(espera)},
        )

    base_url = MODULOS[module][0]
    target = f"{base_url}/api/{module}/{path}"
    headers = _signed_headers(request.method, f"/api/{module}/{path}", principal)
    body = await request.body()
    content_type = request.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream = await client.request(
                request.method,
                target,
                params=dict(request.query_params),
                content=body,
                headers=headers,
            )
    except httpx.HTTPError as error:
        await auditar(
            principal,
            "error_modulo",
            request,
            502,
            modulo=module,
            recurso=recurso,
            detalle={"error": str(error)[:200]},
        )
        return JSONResponse(
            {"detail": "No se pudo contactar con el módulo."}, status_code=502
        )

    await auditar(
        principal,
        "lectura" if accion == "read" else "escritura",
        request,
        upstream.status_code,
        modulo=module,
        recurso=recurso,
    )
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type"),
    )


# ---------------------------------------------------------------------------
# Administración de usuarios
# ---------------------------------------------------------------------------


@app.get("/admin/roles")
async def listar_roles(request: Request) -> dict[str, Any]:
    principal = await require_principal(request)
    _exigir_admin(principal)
    return {
        "roles": [
            {
                "id": rol,
                "nombre": definicion["nombre"],
                "descripcion": definicion["descripcion"],
                "modulos": definicion["modulos"],
            }
            for rol, definicion in ROLES.items()
        ]
    }


@app.get("/admin/users")
async def listar_usuarios(request: Request) -> dict[str, Any]:
    principal = await require_principal(request)
    _exigir_admin(principal)
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, username, email, display_name, role, is_active,
                   created_at, last_login_at
            FROM academico.users
            WHERE org_id = %s
            ORDER BY display_name, username
            """,
            (ORG,),
        )
        filas = cur.fetchall()
    return {
        "items": [
            {
                "id": str(fila["id"]),
                "username": fila["username"],
                "email": fila["email"],
                "display_name": fila["display_name"],
                "role": fila["role"],
                "is_active": fila["is_active"],
                "created_at": fila["created_at"].isoformat(),
                "last_login_at": fila["last_login_at"].isoformat()
                if fila["last_login_at"]
                else None,
            }
            for fila in filas
        ]
    }


@app.post("/admin/users", status_code=201)
async def crear_usuario(datos: UsuarioIn, request: Request) -> dict[str, Any]:
    principal = await require_principal(request)
    _exigir_admin(principal)
    _validar_usuario(datos)
    try:
        with _db().connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO academico.users
                    (org_id, username, email, display_name, password_hash, role, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, TRUE)
                RETURNING id
                """,
                (
                    ORG,
                    datos.username,
                    datos.email,
                    datos.display_name,
                    hash_password(datos.password),
                    datos.role,
                ),
            )
            nuevo_id = str(cur.fetchone()["id"])
    except Exception as error:
        if "unique" in str(error).lower() or "duplicate" in str(error).lower():
            raise HTTPException(
                409, "Ya existe un usuario o correo con ese valor en la organización."
            ) from error
        raise
    await auditar(
        principal,
        "usuario_creado",
        request,
        201,
        detalle={"usuario": datos.username, "rol": datos.role},
    )
    return {"id": nuevo_id, "ok": True}


@app.patch("/admin/users/{user_id}")
async def actualizar_usuario(
    user_id: str, datos: UsuarioPatch, request: Request
) -> dict[str, bool]:
    principal = await require_principal(request)
    _exigir_admin(principal)
    fila = await asyncio.to_thread(_usuario_por_id, user_id)
    if not fila:
        raise HTTPException(404, "El usuario no existe en esta organización.")

    if datos.role is not None and not rol_valido(datos.role):
        raise HTTPException(400, "El rol indicado no existe.")
    if datos.email is not None and not _email_re.match(datos.email):
        raise HTTPException(400, "El correo no tiene un formato válido.")
    if datos.display_name is not None and not datos.display_name.strip():
        raise HTTPException(400, "El nombre no puede estar vacío.")
    if datos.password is not None:
        error = validar_password(datos.password)
        if error:
            raise HTTPException(400, error)

    pierde_admin = fila["role"] == "admin" and (
        (datos.role is not None and datos.role != "admin")
        or datos.is_active is False
    )
    if pierde_admin:
        with _db().connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT count(*) AS total FROM academico.users
                WHERE org_id = %s AND role = 'admin' AND is_active AND id <> %s
                """,
                (ORG, user_id),
            )
            if cur.fetchone()["total"] == 0:
                raise HTTPException(
                    400, "Debe quedar al menos un administrador activo."
                )

    campos: list[str] = []
    valores: list[Any] = []
    for columna, valor in (
        ("email", datos.email),
        ("display_name", datos.display_name),
        ("role", datos.role),
        ("is_active", datos.is_active),
    ):
        if valor is not None:
            campos.append(f"{columna} = %s")
            valores.append(valor)
    if datos.password is not None:
        campos.append("password_hash = %s")
        valores.append(hash_password(datos.password))
    if not campos:
        return {"ok": True}

    campos.append("updated_at = now()")
    valores.append(user_id)
    with _db().connection() as conn, conn.cursor() as cur:
        try:
            cur.execute(
                f"UPDATE academico.users SET {', '.join(campos)} WHERE id = %s",
                valores,
            )
        except Exception as error:
            if "unique" in str(error).lower() or "duplicate" in str(error).lower():
                raise HTTPException(
                    409, "Ya existe un usuario o correo con ese valor."
                ) from error
            raise
    if datos.password is not None or datos.is_active is False:
        await asyncio.to_thread(_borrar_sesiones_de, user_id, None)
    await auditar(
        principal,
        "usuario_actualizado",
        request,
        200,
        detalle={"usuario": fila["username"], "campos": [c.split(" =")[0] for c in campos]},
    )
    return {"ok": True}


@app.get("/admin/audit")
async def listar_auditoria(
    request: Request, limit: int = 100, offset: int = 0
) -> dict[str, Any]:
    principal = await require_principal(request)
    _exigir_admin(principal)
    limite = max(1, min(limit, 200))
    desplazamiento = max(0, offset)
    with _db().connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, username, action, module, resource, method, path,
                   status_code, ip, created_at
            FROM academico.audit_log
            WHERE org_id = %s
            ORDER BY created_at DESC, id DESC
            LIMIT %s OFFSET %s
            """,
            (ORG, limite, desplazamiento),
        )
        filas = cur.fetchall()
    return {
        "items": [
            {
                "id": fila["id"],
                "username": fila["username"],
                "action": fila["action"],
                "module": fila["module"],
                "resource": fila["resource"],
                "method": fila["method"],
                "path": fila["path"],
                "status_code": fila["status_code"],
                "ip": fila["ip"],
                "created_at": fila["created_at"].isoformat(),
            }
            for fila in filas
        ]
    }


# ---------------------------------------------------------------------------
# Firma HMAC
# ---------------------------------------------------------------------------


def _sign(canonical: str) -> str:
    return hmac.new(SECRET.encode(), canonical.encode(), hashlib.sha256).hexdigest()


def _signed_headers(
    method: str, path: str, principal: Principal | None = None
) -> dict[str, str]:
    user_id = principal.user_id if principal else USER
    org_id = principal.org_id if principal else ORG
    perms = "*" if principal and es_admin(principal.role) else PERMS
    if principal and not es_admin(principal.role):
        perms = ",".join(
            f"{modulo}:{accion}"
            for modulo, acciones in principal.permisos.items()
            for accion in acciones
        )
    ts = str(int(time.time()))
    signature = _sign(f"{user_id}\n{org_id}\n{perms}\n{ts}\n{method}\n{path}")
    entitlement_sig = _sign(
        f"entitlement\n{ENTITLEMENT}\n{FEATURES}\n{ts}\n{method}\n{path}"
    )
    return {
        "x-novvus-user": user_id,
        "x-novvus-org": org_id,
        "x-novvus-perms": perms,
        "x-novvus-timestamp": ts,
        "x-novvus-signature": signature,
        "x-novvus-locale": "es-MX",
        "x-novvus-entitlement": ENTITLEMENT,
        "x-novvus-features": FEATURES,
        "x-novvus-entitlement-signature": entitlement_sig,
    }
