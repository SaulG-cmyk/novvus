"""Núcleo de autenticación y permisos de la capa empresarial.

Este módulo no depende de FastAPI ni de PostgreSQL: concentra el hash de
contraseñas, los tokens de sesión y la matriz de permisos para poder probarlo
de forma aislada.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from typing import Any

# Módulos de negocio que expone la pasarela.
MODULOS = (
    "auditorias",
    "automatizacion",
    "facturacion",
    "inventario",
    "logistica",
    "reclutamiento",
)

ACCIONES = ("read", "write", "admin")

# Matriz de permisos por rol. `admin` usa el comodín "*".
ROLES: dict[str, dict[str, Any]] = {
    "admin": {
        "nombre": "Administrador",
        "descripcion": "Acceso total, usuarios y auditoría.",
        "modulos": {"*": ["read", "write", "admin"]},
    },
    "finanzas": {
        "nombre": "Finanzas",
        "descripcion": "Facturación y consulta del resto de la operación.",
        "modulos": {
            "facturacion": ["read", "write"],
            "inventario": ["read"],
            "logistica": ["read"],
            "auditorias": ["read"],
        },
    },
    "almacen": {
        "nombre": "Almacén",
        "descripcion": "Inventario y logística.",
        "modulos": {
            "inventario": ["read", "write"],
            "logistica": ["read", "write"],
            "facturacion": ["read"],
        },
    },
    "rrhh": {
        "nombre": "Recursos Humanos",
        "descripcion": "Reclutamiento y automatización.",
        "modulos": {
            "reclutamiento": ["read", "write"],
            "automatizacion": ["read"],
        },
    },
    "auditor": {
        "nombre": "Auditoría",
        "descripcion": "Auditorías y consulta de la operación.",
        "modulos": {
            "auditorias": ["read", "write"],
            "facturacion": ["read"],
            "inventario": ["read"],
            "logistica": ["read"],
            "reclutamiento": ["read"],
            "automatizacion": ["read"],
        },
    },
    "lectura": {
        "nombre": "Solo lectura",
        "descripcion": "Consulta de todos los módulos sin escritura.",
        "modulos": {modulo: ["read"] for modulo in MODULOS},
    },
}

# Parámetros de scrypt. Se guardan en el propio hash para poder migrarlos.
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _unb64(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"), validate=True)


def hash_password(password: str) -> str:
    """Devuelve un hash scrypt con sal aleatoria y parámetros versionados."""
    if not isinstance(password, str) or not password:
        raise ValueError("La contraseña no puede estar vacía")
    salt = secrets.token_bytes(16)
    derivada = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${_b64(salt)}${_b64(derivada)}"


def verify_password(password: str, encoded: str) -> bool:
    """Comprueba una contraseña contra un hash scrypt, sin filtrar el motivo."""
    try:
        algoritmo, n, r, p, salt, esperado = encoded.split("$")
        if algoritmo != "scrypt":
            return False
        derivada = hashlib.scrypt(
            password.encode("utf-8"),
            salt=_unb64(salt),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(_unb64(esperado)),
        )
        return hmac.compare_digest(derivada, _unb64(esperado))
    except (ValueError, TypeError):
        return False


def nuevo_token() -> str:
    """Token opaco de sesión; solo se guarda su hash en la base."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Hash estable para buscar un token sin almacenarlo en claro."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validar_password(password: str) -> str | None:
    """Devuelve un mensaje de error o None si la contraseña cumple la política."""
    if not isinstance(password, str) or len(password) < 10:
        return "La contraseña debe tener al menos 10 caracteres."
    if len(password) > 128:
        return "La contraseña no puede superar los 128 caracteres."
    if not any(caracter.isalpha() for caracter in password):
        return "La contraseña debe incluir al menos una letra."
    if not any(caracter.isdigit() for caracter in password):
        return "La contraseña debe incluir al menos un número."
    return None


def rol_valido(rol: str) -> bool:
    return rol in ROLES


def permisos_de(rol: str) -> dict[str, list[str]]:
    """Devuelve la matriz de permisos del rol lista para serializar."""
    definicion = ROLES.get(rol)
    if not definicion:
        return {}
    return {modulo: list(acciones) for modulo, acciones in definicion["modulos"].items()}


def puede(rol: str, modulo: str, accion: str) -> bool:
    """Comprueba si un rol puede ejecutar una acción sobre un módulo."""
    definicion = ROLES.get(rol)
    if not definicion or accion not in ACCIONES:
        return False
    modulos = definicion["modulos"]
    if "*" in modulos:
        return accion in modulos["*"]
    return accion in modulos.get(modulo, [])


def modulos_permitidos(rol: str) -> list[str]:
    """Módulos visibles para el rol, en el orden canónico."""
    return [modulo for modulo in MODULOS if puede(rol, modulo, "read")]


def es_admin(rol: str) -> bool:
    return rol == "admin"
