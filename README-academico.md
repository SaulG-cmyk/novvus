# Novvus — entorno académico (Docker)

Versión autocontenida del proyecto para la materia de Docker. **No necesita acceso a
`ghcr.io/novvus`**: las imágenes base son oficiales y públicas (`python:3.12-slim`,
`postgres:16-alpine`, `nginx:1.27-alpine`) y todo el código de los módulos se construye desde
este repositorio.

El paquete de la empresa se conservó intacto fuera de este repositorio: allí el núcleo es una
imagen comercial. Aquí ese núcleo se sustituye por una pasarela mínima escrita en este repo.

## Requisitos

- Docker Engine 24 o superior con Compose v2 (`docker compose version`).
- 4 GB de RAM libres y 3 GB de disco.
- No hace falta Python instalado en el host.

## Arranque

Desde la raíz del repositorio:

```bash
cp .env.example .env
docker compose up --build
```

Espera a que los seis módulos estén `healthy`. Después abre:

- Interfaz web: <http://localhost:8081> — usuario `novvus`, contraseña `Novvus2026`.
- API de la pasarela: <http://localhost:8080/modulos> — pide las mismas credenciales (HTTP Basic).

Los valores están en `.env.example`; se pueden cambiar en `.env` antes del primer arranque.

Para apagar y borrar los datos:

```bash
docker compose down -v
```

## Qué se levanta

| Servicio | Imagen | Dockerfile | Función |
|---|---|---|---|
| `postgres` | construida | `docker/postgres/Dockerfile` | PostgreSQL 16, volumen `pgdata`, healthcheck `pg_isready`. |
| `db-init` | construida | `docker/db-init/Dockerfile` | Crea `mod_<módulo>` y aplica las migraciones SQL. Idempotente. |
| `seed` | construida | `docker/seed/Dockerfile` | Ejecuta `novvus seed` en los seis módulos. Se ejecuta una vez. |
| `auditorias`, `automatizacion`, `facturacion`, `inventario`, `logistica`, `reclutamiento` | construidas | `docker/<módulo>/Dockerfile` | Cada módulo es un contenedor FastAPI independiente en el puerto interno 8100. |
| `gateway` | construida | `docker/gateway/Dockerfile` | Firma las peticiones con HMAC, las enruta a `/api/<módulo>/…` y exige credenciales. |
| `web` | construida | `docker/web/Dockerfile` | Interfaz estática y proxy inverso de `/api/` y `/modulos`. |

Todos los servicios comparten la red `backend`. La base de datos no publica puertos: solo es
accesible desde la red. Las variables de entorno se leen de `.env`; el compose falla con un
mensaje claro si falta alguna (`${VAR:?}`).

## Autenticación de demostración

No hay usuarios por rol ni sesiones del núcleo comercial. La pasarela valida un único par
usuario/contraseña (`WEB_USER`, `WEB_PASSWORD`) con comparación en tiempo constante y responde
`401` a `/modulos` y `/api/*` sin credenciales. La interfaz pide esas credenciales al entrar y
las guarda en `sessionStorage`; el navegador las envía en cada petición.

Esto es suficiente para la demostración, pero **no** es un sistema de identidad: no hay
registro, recuperación ni permisos por usuario. En producción ese papel lo cubre el núcleo.

## Verificación

```bash
bash academico/verificar.sh
```

Comprueba el `401` sin credenciales, recorre los 24 recursos, suma sus registros y lista los
esquemas de PostgreSQL. Además:

```bash
docker compose ps
curl -fsS http://localhost:8080/health
curl -fsS -u novvus:Novvus2026 'http://localhost:8080/api/auditorias/audits?limit=3&with_total=true'
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dn"'
```

En la interfaz web, el inicio muestra los totales reales de los seis módulos. Al abrir un módulo
puedes recorrer sus recursos en una tabla y alternar a la respuesta JSON completa. La búsqueda
(tecla `/`) filtra módulos y recursos. La tipografía Barlow se usa bajo licencia SIL OFL 1.1
(`academico/web/fonts/OFL.txt`).

## Comandos útiles

```bash
docker compose logs -f gateway
docker compose logs -f facturacion
docker compose up --build --force-recreate
docker compose restart
docker compose down          # conserva pgdata
docker compose down -v       # borra también la base
```

## Cómo está construido

- Cada módulo tiene su Dockerfile en `docker/<módulo>/`: instala el SDK desde `dev/sdk`, copia
  solo `dev/modules/<módulo>` y ejecuta el proceso con el usuario `novvus` (UID 10001), sin
  privilegios. No hay secretos ni código de la empresa dentro de la imagen.
- `docker/db-init/Dockerfile` copia `dev/modules`, las migraciones extra y las correcciones de
  datos dentro de la imagen: la inicialización no depende de montajes del host.
- `academico/init-db.sh` aplica `dev/modules/*/migrations/*.sql` y guarda cada versión aplicada
  en `public.academico_applied`, para que reiniciar no duplique tablas.
- `academico/gateway.py` reproduce la firma interna (`x-novvus-signature`) que el SDK verifica
  en `dev/sdk/src/novvus_sdk/security.py`. Es la pieza que en producción aporta el kernel.
- `.dockerignore` mantiene el contexto de build pequeño y excluye `.env`, PDF, capturas, ZIP y
  `venv`.

## Límites deliberados

Esta capa es un ejercicio de Docker, no un clon del núcleo comercial:

- Un solo usuario de demostración, sin permisos por rol: la pasarela usa una organización fija
  y concede `*`.
- No hay eventos entre módulos ni modo agente.
- No se incluyen los módulos base `crm` y `projects`; sí los seis módulos propios del proyecto.
- El módulo `automatizacion` declara `Notification` pero no trae su migración: se añade una
  tabla mínima en `academico/migrations-extra/`. Los datos demo de `inventario` insertan `in`
  donde el modelo espera `in_`: se normaliza en `academico/data-fixes/`. Ninguno de estos
  archivos toca el código entregado a la empresa.
- La semilla original de logística crea almacén y transportista, pero no envíos; por eso algunos
  recursos muestran 0 registros.

Para la entrega a la empresa se conserva su propio paquete, fuera de este repositorio.
