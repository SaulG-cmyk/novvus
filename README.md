# Novvus

[![CI](https://github.com/SaulG-cmyk/novvus/actions/workflows/ci.yml/badge.svg)](https://github.com/SaulG-cmyk/novvus/actions/workflows/ci.yml)

Plataforma de gestión empresarial que corre en contenedores: seis módulos de negocio propios
sobre una pasarela HMAC, una interfaz web en nginx y PostgreSQL 16 con un esquema aislado por
módulo. El proyecto nació como producto para una empresa y se entrega aquí en un entorno
académico autocontenido: **solo se necesitan imágenes públicas** (`python`, `postgres`, `nginx`).

- Reporte técnico: [`GZSG_2017338_reporte.md`](GZSG_2017338_reporte.md)
- Guía de estudio contestada: [`GZSG_2017338_guia.md`](GZSG_2017338_guia.md)
- Tablero de tareas: [`TABLERO.md`](TABLERO.md)
- Detalle del entorno académico: [`README-academico.md`](README-academico.md)

## Requisitos

- Docker Engine 24 o superior con Compose v2 (`docker compose version`).
- 4 GB de RAM libres y 3 GB de disco.
- Linux, macOS o Windows con WSL2. No hace falta Python ni Node en el host.

## Arranque

```bash
git clone https://github.com/SaulG-cmyk/novvus.git
cd novvus
cp .env.example .env
docker compose up --build
```

El único paso previo es copiar `.env.example` a `.env`. Los valores de ejemplo son de
demostración y están pensados para clase; `.env` no se versiona.

Cuando los seis módulos estén `healthy` (unos dos minutos la primera vez):

| Qué | URL | Usuario | Contraseña |
|---|---|---|---|
| Interfaz web | <http://localhost:8081> | `novvus` | `Novvus2026` |
| API (pasarela) | <http://localhost:8080/modulos> | `novvus` | `Novvus2026` |
| PostgreSQL | `localhost` no publicado; dentro de la red `postgres:5432` | `novvus` | `novvus_demo` |

Las credenciales de la interfaz son `WEB_USER` y `WEB_PASSWORD`; las de la base son
`POSTGRES_USER` y `POSTGRES_PASSWORD`. Ambas están en `.env.example`, se cargan al crear la
base y son las mismas que se usan en la demostración: no hay credenciales escritas en el código.

Para apagar:

```bash
docker compose down       # conserva los datos
docker compose down -v    # borra también el volumen de PostgreSQL
```

## Qué se levanta

| Servicio | Imagen | Función |
|---|---|---|
| `postgres` | `docker/postgres` | PostgreSQL 16 con volumen `pgdata` y healthcheck `pg_isready`. |
| `db-init` | `docker/db-init` | Crea los esquemas `mod_*` y aplica migraciones y datos demo. Idempotente. |
| `seed` | `docker/seed` | Ejecuta `novvus seed` en los seis módulos. Una sola vez. |
| `auditorias`, `automatizacion`, `facturacion`, `inventario`, `logistica`, `reclutamiento` | `docker/<módulo>` | API FastAPI independiente en el puerto interno 8100. |
| `gateway` | `docker/gateway` | Firma cada petición con HMAC, la enruta al módulo y exige credenciales. |
| `web` | `docker/web` | Interfaz estática y proxy inverso de `/api/` y `/modulos`. |

Todos los servicios comparten la red `backend`. La base de datos no publica puertos: solo es
accesible desde esa red. Cada servicio tiene su propio Dockerfile en `docker/<servicio>/`.

## Verificación

```bash
bash academico/verificar.sh
```

Comprueba que la API rechaza peticiones sin credenciales (`401`), recorre los 24 recursos de
los seis módulos, suma sus registros y lista los esquemas y tablas de PostgreSQL. La salida de
referencia está en [`academico/evidencia-verificacion.txt`](academico/evidencia-verificacion.txt).

Comprobaciones manuales:

```bash
curl -fsS http://localhost:8080/health
curl -fsS -u novvus:Novvus2026 http://localhost:8080/modulos
curl -fsS -u novvus:Novvus2026 \
  'http://localhost:8080/api/auditorias/audits?limit=3&with_total=true'
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dn"'
```

### Pruebas

Las pruebas se ejecutan sin contenedores, con Python 3.12:

```bash
python3 -m venv /tmp/novvus-venv
. /tmp/novvus-venv/bin/activate
pip install ./dev/sdk pytest pytest-asyncio
pytest dev/sdk/tests
for dir in dev/modules/*/; do (cd "$dir" && pytest -q); done
```

Cubren la firma HMAC, los permisos, los seis manifiestos `novvus.toml` y una prueba de humo
por módulo. El flujo de integración continua ejecuta exactamente estos comandos.

### Datos

El volumen `pgdata` conserva la base entre `docker compose down` y un nuevo `up`. La semilla es
idempotente: deja una marca en `public.academico_seed` y no vuelve a insertar datos al reiniciar.
Para recargar la demostración desde cero:

```bash
docker compose down -v
docker compose up --build
```

## Estructura

| Ruta | Qué es |
|---|---|
| `compose.yaml` | Los once servicios del entorno académico. |
| `docker/<servicio>/Dockerfile` | Una imagen por servicio, construida solo con código del repo. |
| `academico/` | Pasarela HMAC, scripts de inicialización y verificación, interfaz web. |
| `dev/sdk/` | SDK declarativo de módulos, con sus pruebas. |
| `dev/modules/` | Los seis módulos de negocio y sus migraciones. |
| `img/` | Diagramas SVG que usa el reporte técnico. |
| `GZSG_2017338_reporte.md` | Reporte técnico de la entrega académica. |
| `GZSG_2017338_guia.md` | Guía de estudio contestada (30 ejercicios). |
| `TABLERO.md` | Tablero de tareas y criterios de aceptación. |

No se versionan: el paquete comercial de la empresa, el `.env` real, los entornos virtuales, los
respaldos `.dump` ni los archivos generados. El repositorio contiene solo lo necesario para
construir y evaluar la entrega académica.

## Integración y entrega continuas

`.github/workflows/ci.yml` se ejecuta en cada *push* y *pull request*:

1. **pruebas**: instala el SDK, corre `pytest` sobre el SDK y los seis módulos y revisa el
   estilo de la capa académica con `ruff`.
2. **humo**: copia `.env.example`, valida el compose, construye las imágenes, levanta el stack,
   espera a la pasarela y ejecuta `academico/verificar.sh` sobre los contenedores reales.
3. **publicar**: en etiquetas `v*` o ejecución manual, publica las once imágenes en
   `ghcr.io/<repo>/novvus-*` con la etiqueta de la versión.

## Entrega a la empresa

El paquete comercial (PDFs, fuentes, capturas y el despliegue con las imágenes del núcleo en
`ghcr.io/novvus`) se conservó intacto **fuera de este repositorio**, en su carpeta local
original. Este repositorio contiene únicamente la entrega académica y no lo modifica.

## Solución de problemas

- **El puerto 8080 u 8081 está ocupado**: cambia `API_PORT` o `WEB_PORT` en `.env` y vuelve a
  ejecutar `docker compose up -d`.
- **Cambié la contraseña y la base no la acepta**: PostgreSQL solo aplica `POSTGRES_PASSWORD`
  al crear el volumen. Usa `docker compose down -v` antes de cambiar credenciales.
- **Un módulo queda en `starting`**: `docker compose logs <módulo>`; el healthcheck da 20 s de
  margen porque la primera migración del SDK es la más lenta.
- **Quiero empezar de cero**: `docker compose down -v --remove-orphans && docker compose up --build`.

## Código de terceros

FastAPI, SQLAlchemy, Pydantic, Alembic, httpx y Uvicorn (licencias permisivas), PostgreSQL
(licencia PostgreSQL), nginx (licencia BSD de 2 cláusulas) y las imágenes oficiales de Docker
Hub. El detalle y las atribuciones están en la sección 10 del reporte.
