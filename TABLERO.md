# Tablero de tareas

Tablero del proyecto Novvus para Tecnologías Computacionales I (LINC49). Las tarjetas se
numeran `T-xx` y cada una apunta al criterio de la rúbrica que atiende, a la evidencia en el
repositorio y al commit o *pull request* donde se cerró.

El tablero se lleva en GitHub Projects (`Projects → New project → Board`) con las columnas
**Pendiente**, **En curso** y **Hecho**. Este archivo es la copia versionada del tablero: se
actualiza en el mismo commit que el cambio que cierra la tarjeta, para que el historial de Git
y el estado del trabajo no se separen.

## Hecho

| ID | Tarea | Criterio | Evidencia |
|---|---|---|---|
| T-01 | Separar la entrega comercial de la capa académica | 2 | El paquete de la empresa queda fuera del repo; `compose.yaml` solo usa código del repo |
| T-02 | Publicar el repositorio y excluir secretos y artefactos | 7 | `.gitignore`, `.dockerignore`, `git log` sin `.env` |
| T-03 | Sustituir el kernel comercial por una pasarela HMAC | 2, 8 | `academico/gateway.py` |
| T-04 | Crear un esquema de PostgreSQL por módulo | 2 | `academico/init-db.sh`, 6 esquemas `mod_*` |
| T-05 | Migraciones idempotentes y datos de demostración | 2, 4 | tabla `public.academico_applied`, servicio `seed` |
| T-06 | Un Dockerfile por servicio | 3 | `docker/*/Dockerfile` (11 imágenes) |
| T-07 | Contexto de build mínimo | 3 | `.dockerignore` |
| T-08 | `compose.yaml` con healthchecks y dependencias ordenadas | 4 | `compose.yaml`, `docker compose config -q` |
| T-09 | Variables de entorno y `.env.example` sin secretos | 7 | `.env.example`, `${VAR:?}` en el compose |
| T-10 | Usuario sin privilegios en las imágenes de aplicación | 3, 7 | `USER novvus` en los Dockerfile |
| T-11 | Inicio de sesión de demostración en interfaz y API | 2 | `academico/web/index.html`, `require_user` en la pasarela |
| T-12 | Verificación automática del stack | 4, 8 | `academico/verificar.sh` |
| T-13 | Pruebas unitarias del SDK y de los manifiestos | 6, 8 | `dev/sdk/tests/` |
| T-14 | Pruebas de humo de cada módulo | 6 | `dev/modules/*/tests/` |
| T-15 | Pipeline de integración continua | 6 | `.github/workflows/ci.yml` (jobs `pruebas` y `humo`) |
| T-16 | Entrega continua a GHCR con etiquetas | 6 | job `publicar` del flujo de trabajo |
| T-17 | Persistencia de datos entre `down` y `up` | 4 | volumen `pgdata`; sección «Datos» del `README.md` |
| T-18 | Guía de estudio contestada (30 ejercicios) | 5 | `GZSG_2017338_guia.md` |
| T-19 | Reporte técnico con arquitectura y despliegue | 1, 8 | `GZSG_2017338_reporte.md` |
| T-20 | Documentación de arranque en un solo paso | 4 | `README.md` |

## En curso

| ID | Tarea | Criterio | Estado |
|---|---|---|---|
| T-21 | Defensa oral: repaso de decisiones y demostración | 8 | Guion de 10 minutos preparado a partir del reporte |

## Pendiente

| ID | Tarea | Criterio | Nota |
|---|---|---|---|
| T-22 | Añadir los módulos base `crm` y `projects` al entorno académico | 2 | Fuera del alcance actual: el paquete de la empresa los aporta como imágenes |
| T-23 | Eventos entre módulos y modo agente | 2 | Limitación declarada en `README-academico.md` |
| T-24 | Reemplazar la autenticación de demostración por OIDC | 2, 7 | La contraseña de `.env.example` es pública y solo para clase |

## Flujo de trabajo

1. Cada tarjeta se abre como *issue* con la etiqueta `criterio-N` y se mueve a **En curso** al
   empezar.
2. La rama se nombra `t-xx-descripcion-corta`; el *pull request* cita la tarjeta (`Cierra #xx`).
3. El *pull request* solo se fusiona con el flujo `CI` en verde: pruebas, `docker compose config`
   y levantamiento real del stack con `academico/verificar.sh`.
4. Al fusionar, la tarjeta pasa a **Hecho** y se actualiza esta tabla en el mismo commit.
