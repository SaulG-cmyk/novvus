# Reporte técnico — Novvus

**Alumno:** Gutiérrez Zapote Saúl Gabriel · **Cuenta:** 2017338
**Materia:** Tecnologías Computacionales I (LINC49) · **Ciclo:** 2026B
**Profesor:** Dr. J. Servin
**Repositorio:** <https://github.com/SaulG-cmyk/novvus>
**Fecha:** 3 de diciembre de 2026 · **Versión del documento:** 1.1

---

## 1. Resumen ejecutivo

Novvus es una suite empresarial modular que corre sobre contenedores. El sistema completo se
compone de una interfaz web, una pasarela que autentica y enruta las peticiones, seis módulos de
negocio (auditorías, automatización, facturación, inventario, logística y reclutamiento) y una
base PostgreSQL 16 con un esquema aislado por módulo. Cada módulo se declara con un SDK propio
—modelos, permisos, eventos y migraciones— y expone una API REST generada.

El proyecto tiene dos capas deliberadamente separadas:

| Capa | Contenido | Cómo se ejecuta |
|---|---|---|
| **Producto (empresa)** | Núcleo comercial en Rust, capa web Next.js, ocho módulos | Imágenes propias en `ghcr.io/novvus`; se entregó a la empresa por separado, fuera de este repositorio |
| **Académica (esta entrega)** | Pasarela HMAC propia, seis módulos desde código, nginx y PostgreSQL | `docker compose up --build` con imágenes base públicas |

La capa académica es la que se evalúa en este reporte: no depende de imágenes privadas, se
construye desde el repositorio y se levanta con dos comandos. El paquete de la empresa se
conservó intacto en su carpeta original, sin modificar sus PDF, fuentes ni configuración, y no
forma parte de lo que se publica aquí.

**Resultados comprobados.** Once servicios definidos (nueve de larga duración y dos de un solo
uso), seis módulos en estado `healthy`, 24 recursos REST accesibles, seis esquemas `mod_*`,
31 tablas de negocio y autenticación obligatoria en la API. La verificación se automatiza con
`academico/verificar.sh` y se repite en el flujo de integración continua.

---

## 2. Objetivo y alcance

### 2.1 Problema

Una empresa mediana suele operar con una herramienta para vender, otra para ejecutar proyectos,
una hoja de cálculo para el inventario y correos para el resto. El costo no es la licencia: es el
dato duplicado y la reconciliación manual. Novvus propone una suite modular con un solo modelo de
permisos y una integración por eventos, de modo que cada hecho de negocio se capture una vez.

### 2.2 Alcance de la entrega académica

| Componente | Descripción | Estado |
|---|---|---|
| Interfaz web | Panel estático con acceso, tablero de totales, tablas por recurso, vista JSON y buscador | Operativa |
| Pasarela | Firma HMAC, enrutamiento, autenticación básica y healthcheck | Operativa |
| Módulos | Auditorías, automatización, facturación, inventario, logística, reclutamiento | Operativos |
| Base de datos | PostgreSQL 16, un esquema por módulo, migraciones idempotentes | Operativa |
| Semilla | Datos de demostración cargados por `novvus seed` | Operativa |
| Pruebas | Unitarias del SDK, de manifiestos y de humo por módulo; verificación de integración | Operativas |
| CI/CD | Pruebas, construcción, levante real y publicación en GHCR por etiqueta | Operativo |
| Documentación | Este reporte, la guía de estudio, `README.md` y `TABLERO.md` | Entregada |

### 2.3 Fuera de alcance

- **Contabilidad fiscal y nómina.** Facturación emite y cobra documentos, pero no timbra ni calcula
  impuestos declarables.
- **Módulos base `crm` y `projects`.** El producto los incluye como imágenes del núcleo; la capa
  académica trabaja con los seis módulos propios.
- **Eventos entre módulos y modo agente.** Pertenecen al kernel comercial y no se replican.
- **Identidad corporativa (SSO/OIDC).** La demo usa un usuario fijo; se documenta como límite.

---

## 3. Arquitectura

### 3.1 Vista de la capa académica

```mermaid
flowchart LR
    N[Navegador] -->|HTTP :8081| W[web · nginx]
    W -->|/api y /modulos| G[gateway · FastAPI]
    G -->|HMAC + Basic auth| A1[auditorias]
    G --> A2[automatizacion]
    G --> A3[facturacion]
    G --> A4[inventario]
    G --> A5[logistica]
    G --> A6[reclutamiento]
    A1 & A2 & A3 & A4 & A5 & A6 -->|SQL| P[(PostgreSQL 16)]
    I[db-init] -->|migraciones y datos| P
    S[seed] -->|novvus seed| P
    W --- R[red backend]
```

Lectura del diagrama:

- El navegador solo alcanza `web`; la base de datos no publica puertos.
- `gateway` es el único componente que conoce a todos los módulos y el único que firma las
  peticiones internas.
- Cada módulo es un contenedor independiente con el mismo runtime; un fallo se aísla y se detecta
  por su healthcheck.
- `db-init` y `seed` son trabajos de un solo uso: preparan la base y terminan.

### 3.2 Vista del producto

El diagrama de arquitectura del producto, generado para la entrega a la empresa, mantiene la
misma regla de confianza con un kernel en Rust y una capa web Next.js:

![Arquitectura del producto](img/arquitectura.svg)

La diferencia con la capa académica es únicamente el componente que ocupa el lugar del kernel:
en producción es un servicio comercial que valida JWT, permisos y licencias; aquí es
`academico/gateway.py`, que reproduce la firma HMAC y añade autenticación básica para la demo.

### 3.3 Flujo de una petición

1. El navegador abre `http://localhost:8081` y nginx entrega la interfaz.
2. Al iniciar sesión, la interfaz guarda las credenciales y las envía en la cabecera
   `Authorization` de cada llamada.
3. nginx reenvía `/api/<módulo>/...` y `/modulos` a `gateway:8080`.
4. La pasarela valida usuario y contraseña con comparación en tiempo constante, calcula la firma
   HMAC del método y la ruta, y añade las cabeceras `x-novvus-*`.
5. El módulo verifica la firma y la vigencia (máximo 60 s de desfase), fija el contexto de
   organización y consulta su esquema.
6. La respuesta JSON vuelve por la pasarela y nginx al navegador.

### 3.4 Límites de responsabilidad

| La pasarela resuelve | Cada módulo resuelve |
|---|---|
| Autenticación de la demo y cabeceras de identidad | Reglas de negocio y validaciones |
| Firma HMAC y ventana de tiempo | Modelos, vistas y permisos declarados |
| Enrutamiento por módulo | Migraciones y evolución de su esquema |
| Punto único de entrada a la API | Índices y consultas de sus tablas |

Ningún módulo es accesible desde el host: solo existen en la red `backend`. La base tampoco se
publica. Esa es la razón por la que el `401` de la pasarela protege también a los módulos.

---

## 4. Modelo de servicio

### 4.1 Servicios

| Servicio | Imagen | Puerto | Depende de | Función |
|---|---|---|---|---|
| `postgres` | `novvus-postgres:local` | 5432 (interno) | — | Datos, volumen `pgdata`, healthcheck `pg_isready` |
| `db-init` | `novvus-db-init:local` | — | `postgres` healthy | Crea esquemas, aplica migraciones y datos |
| `seed` | `novvus-seed:local` | — | `db-init` completado | Ejecuta `novvus seed` en los seis módulos |
| `auditorias` | `novvus-modulo-auditorias:local` | 8100 (interno) | `seed` completado | Auditorías, hallazgos, listas e informes |
| `automatizacion` | `novvus-modulo-automatizacion:local` | 8100 (interno) | `seed` completado | Procesos, pasos, ejecuciones, notificaciones |
| `facturacion` | `novvus-modulo-facturacion:local` | 8100 (interno) | `seed` completado | Facturas, líneas y pagos |
| `inventario` | `novvus-modulo-inventario:local` | 8100 (interno) | `seed` completado | Productos, existencias y movimientos |
| `logistica` | `novvus-modulo-logistica:local` | 8100 (interno) | `seed` completado | Almacenes, transportistas, envíos |
| `reclutamiento` | `novvus-modulo-reclutamiento:local` | 8100 (interno) | `seed` completado | Puestos, candidatos, entrevistas y ofertas |
| `gateway` | `novvus-gateway:local` | 8080 (publicado) | seis módulos healthy | Firma, autenticación y enrutamiento |
| `web` | `novvus-web:local` | 80 → 8081 | `gateway` healthy | Interfaz y proxy inverso |

### 4.2 Reglas del modelo de servicio

- **Un contenedor por responsabilidad.** La base, la inicialización, la semilla, cada módulo y el
  borde web se despliegan por separado y escalan por separado.
- **Arranque ordenado por condiciones.** `depends_on` usa `service_healthy` y
  `service_completed_successfully`, no solo el orden de creación. Así la semilla nunca corre
  contra una base a medio migrar.
- **Un Dockerfile por servicio.** Once archivos en `docker/<servicio>/Dockerfile`, construidos con
  el contexto de la raíz y un `.dockerignore` que excluye PDF, capturas, ZIP, `.env` y `venv`.
- **Sin privilegios.** Los servicios de aplicación ejecutan como `novvus` (UID 10001); las
  imágenes no contienen secretos ni el archivo `.env`.
- **Red única y privada.** Todos los servicios comparten `backend`; solo `web` y `gateway`
  publican puertos y lo hacen en `localhost` por omisión del compose.
- **Configuración por entorno.** El compose exige las variables con `${VAR:?}`: si falta `.env`,
  falla al instante con un mensaje claro en lugar de arrancar con credenciales vacías.

### 4.3 Persistencia y estado

| Artefacto | Tipo | Supervivencia |
|---|---|---|
| `pgdata` | Volumen nombrado de Docker | Sí: `docker compose down` no lo borra; `down -v` sí |
| Migraciones aplicadas | Tabla `public.academico_applied` | Sí, y evita reaplicar al reiniciar |
| Configuración | `.env` en el host | Fuera de Git y fuera de las imágenes |
| Imágenes | Capas locales | Se reconstruyen con `--build` |

---

## 5. Modelo de despliegue en la nube

### 5.1 Opciones evaluadas

| Opción | Descripción | Costo mensual estimado* | Ventajas | Inconvenientes |
|---|---|---|---|---|
| **A. VM única con Docker Compose** | 1 VM (2 vCPU, 4 GB), disco SSD 40 GB, IP elástica; el mismo `compose.yaml` | USD 24–48 | Idéntico al entorno local, un solo archivo, operación simple | Sin alta disponibilidad; el escalado es vertical |
| **B. Contenedores administrados + base gestionada** | Cada servicio en Cloud Run/ECS Fargate; PostgreSQL en RDS | USD 120–220 | Escalado por servicio, respaldos y parches gestionados | Más piezas, más costo, requiere registro y VPC |
| **C. Kubernetes** | Cluster gestionado con los once despliegues | USD 200–400 | Portabilidad y ecosistema | Complejidad operativa desproporcionada para el volumen |

\* Precios hipotéticos de práctica, como indica la guía de la materia; no son un presupuesto.

### 5.2 Opción elegida y justificación

Para la entrega se elige **A**: una VM con Docker Engine y el mismo `compose.yaml`. La razón es
la reproducibilidad: lo que el profesor levanta en su equipo es exactamente lo que corre en el
servidor, sin traducir manifiestos. El tráfico de una demo es de un solo usuario y no justifica
un orquestador.

El paso a **B** queda documentado y es directo:

| Componente local | Equivalente administrado |
|---|---|
| `postgres` + `pgdata` | RDS for PostgreSQL (o Cloud SQL), respaldos automáticos |
| `auditorias` … `reclutamiento` | Un servicio de contenedores por módulo (Cloud Run, ECS) |
| `gateway` | API Gateway o el mismo contenedor detrás de un balanceador |
| `web` | Contenedor nginx detrás de CDN, o bucket estático + CDN |
| `db-init` / `seed` | Trabajos de migración en el *pipeline*, no en el arranque |
| `.env` | Secret Manager / SSM Parameter Store |
| `docker compose logs` | CloudWatch / Cloud Logging |

### 5.3 Topología de despliegue

```mermaid
flowchart TB
    U[Usuarios] -->|HTTPS 443| LB[Balanceador + TLS]
    LB --> W[web · nginx]
    W --> G[gateway]
    G --> M1[6 módulos]
    G --> M2[...]
    M1 --> DB[(PostgreSQL · volumen persistente)]
    BK[Respaldo programado] --> DB
    OBS[Registro y métricas] --- W & G & M1 & DB
```

Requisitos mínimos para producción: TLS en el borde, respaldos fuera del anfitrión, monitoreo de
los healthchecks y un usuario por persona (OIDC). El diagrama de despliegue del producto, con la
topología WSL2 y el núcleo comercial, se conserva en la entrega de la empresa:

![Despliegue del producto](img/despliegue.svg)

### 5.4 Dimensionamiento

| Recurso | Demo | Producción inicial |
|---|---|---|
| vCPU | 2 | 4 |
| RAM | 4 GB | 8 GB |
| Disco | 40 GB SSD | 100 GB SSD + respaldos |
| Réplicas por módulo | 1 | 2 detrás del balanceador |
| Retención de respaldos | 7 días | 30 días, copia externa |

---

## 6. Decisiones de diseño

| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| Pasarela propia en Python | Depender del kernel comercial | El profesor debe poder levantar el proyecto sin acceso a `ghcr.io/novvus` |
| Un esquema por módulo | Una sola base con tablas prefijadas | Aísla migraciones y hace visible el límite entre dominios |
| Migraciones idempotentes registradas en tabla | `init.sql` que se ejecuta siempre | Reiniciar no duplica tablas ni datos; el arranque es repetible |
| Semilla dentro de la imagen | Montar SQL desde el host | El contenedor es autocontenido y funciona igual en CI y en un clon limpio |
| Un Dockerfile por servicio | Un Dockerfile parametrizado para los seis módulos | Es explícito, permite divergir y cumple el criterio de la rúbrica |
| Imágenes base oficiales | Imágenes propias del núcleo | Requisito de autonomía: solo `python`, `postgres` y `nginx` |
| Usuario sin privilegios en la app | Ejecutar como root | Reduce la superficie si un módulo se compromete |
| Autenticación básica en la pasarela | Dejar la API abierta | Permite entregar credenciales de prueba reales y protege la demo |
| nginx sirve la interfaz construida en la imagen | Montar el HTML del host | La imagen es inmutable; el host no altera lo que se ejecuta |
| Healthchecks con `python -c` | `curl` dentro de la imagen | Evita instalar paquetes extra en la imagen mínima |
| Compose con `${VAR:?}` | Valores por omisión con contraseñas | Sin `.env` el arranque falla en vez de usar secretos incrustados |

### 6.1 Decisiones de la capa de datos

- **UUIDv6 como clave primaria.** Ordenable por tiempo y sin coordinación entre módulos.
- **Borrado lógico.** Las listas excluyen registros borrados; los totales del reporte se calculan
  igual que la API.
- **Columnas desnormalizadas para nombres.** Evitan que la interfaz resuelva UUID y mantienen las
  listas legibles; se rellenan con migraciones.
- **Correcciones académicas aisladas.** La migración faltante de `Notification` y los valores
  `in` del inventario se corrigen en `academico/`, sin tocar el paquete de la empresa.

### 6.2 Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Fuga de secretos en Git o en la imagen | Crítico | `.gitignore` para `.env`; `.dockerignore`; valores solo en `.env.example` |
| Un módulo tarda en arrancar | Interfaz incompleta | Healthchecks con 20 s de margen y dependencias por condición |
| Migración aplicada dos veces | Tablas duplicadas | Registro `academico_applied` y `CREATE TABLE IF NOT EXISTS` |
| Contraseña de demo en un entorno real | Acceso no autorizado | Se documenta como demo; producción exige OIDC y secretos gestionados |
| Pérdida del volumen | Pérdida de datos | `pg_dump` programado y copia fuera del anfitrión |

---

## 7. Seguridad

- **Secretos fuera del repositorio.** `.env.example` contiene solo valores de demostración; `.env`
  está ignorado y el compose lo exige. Ninguna imagen copia `.env`.
- **Credenciales de la demo.** `novvus` / `Novvus2026` para la interfaz y `novvus` / `novvus_demo`
  para PostgreSQL. Son públicas a propósito y solo válidas en local.
- **Autenticación de la API.** La pasarela responde `401` con `WWW-Authenticate` si faltan
  credenciales; la comparación usa `hmac.compare_digest` para no filtrar tiempos.
- **Firma interna.** HMAC-SHA256 sobre usuario, organización, permisos, marca de tiempo, método y
  ruta; el módulo rechaza firmas con más de 60 segundos de desfase.
- **Aislamiento de red.** Los módulos y la base no publican puertos; solo el borde web y la
  pasarela son alcanzables.
- **Mínimo privilegio.** Usuarios sin privilegios en las imágenes de aplicación, sin escritura
  sobre el sistema de archivos.
- **Dependencias.** Versiones fijadas en los Dockerfile y en `pyproject.toml`; el pipeline
  reconstruye desde cero.

**Límite declarado:** la autenticación básica es una solución de demostración, no un sistema de
identidad. No hay alta de usuarios, roles ni recuperación de contraseña.

---

## 8. Pruebas

### 8.1 Pruebas automatizadas

| Nivel | Qué comprueba | Comando |
|---|---|---|
| Unitaria (SDK) | Firma HMAC determinista, permisos con comodines, `403` sin permiso, rechazo de decoradores síncronos | `pytest dev/sdk/tests` |
| Manifiestos | Los seis `novvus.toml` cargan, el id coincide con su carpeta y declaran permisos | `pytest dev/sdk/tests` |
| Humo por módulo | El manifiesto de cada módulo es válido | `pytest dev/modules/<m>/tests` |
| Integración | El stack levanta, la API exige credenciales, los 24 recursos responden y existen los seis esquemas | `bash academico/verificar.sh` |
| Pipeline | Las pruebas anteriores más `docker compose config -q`, construcción y levante real | `.github/workflows/ci.yml` |

### 8.2 Resultados de la última verificación

| Comprobación | Resultado |
|---|---|
| Servicios definidos | 11 (9 de larga duración + `db-init` y `seed`) |
| Módulos en `healthy` | 6 de 6 |
| Recursos REST | 24 |
| Esquemas `mod_*` | 6 |
| Tablas de negocio | 31 |
| `GET /modulos` sin credenciales | `401` |
| `GET /modulos` con credenciales | `200` con 6 módulos |
| `verificar.sh` | `OK` |
| Interfaz web | Acceso, tablero con totales, tablas por recurso, vista JSON, búsqueda y tema | `OK` |
| Pipeline `CI` (corrida más reciente de `main`) | `success`: pruebas, construcción, levante y verificación |

La salida completa se conserva en `academico/evidencia-verificacion.txt` y se reproduce con los
comandos del `README.md`. El historial público del pipeline está en
<https://github.com/SaulG-cmyk/novvus/actions>.

### 8.3 Pruebas manuales

1. Abrir `http://localhost:8081` e intentar entrar con una contraseña incorrecta: se muestra el
   error y no se cargan datos.
2. Entrar con las credenciales de `.env`: el tablero muestra los totales reales de los seis módulos
   (368,198 MXN facturados, 13 facturas, 13 productos, 1 almacén, 1 candidato, 1 auditoría y 6 pasos).
3. Abrir Facturación y recorrer sus recursos: la tabla muestra 13 facturas, 12 líneas y 6 pagos;
   el botón `JSON` muestra la respuesta completa y `Copiar` la lleva al portapapeles.
4. Usar el buscador con `/` para filtrar módulos o recursos; alternar el tema claro/oscuro y cerrar
   sesión: la interfaz vuelve al acceso y limpia la sesión.
5. Apagar con `docker compose down` y volver a levantar: los totales se conservan.
6. Ejecutar `docker compose down -v` y `up --build`: la base se reconstruye con la semilla.

### 8.4 Alcance no cubierto

- Carga concurrente y pruebas de estrés.
- Navegadores distintos de Chromium.
- Restauración completa en un anfitrión limpio (se verificó el respaldo, no la restauración).
- Envío real de correo: la automatización registra, no envía.
- Cumplimiento fiscal.

---

## 9. Operación

### 9.1 Arranque y parada

```bash
cp .env.example .env
docker compose up --build       # primer arranque
docker compose down             # conserva pgdata
docker compose down -v          # borra también la base
```

### 9.2 Diagnóstico

```bash
docker compose ps
docker compose logs -f gateway
curl -fsS http://localhost:8080/health
bash academico/verificar.sh
```

### 9.3 Respaldo y restauración

```bash
docker compose exec -T postgres sh -c \
  'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > novvus_$(date +%F).dump

# restauración sobre una base vacía
docker compose exec -T postgres sh -c \
  'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' < novvus_2026-12-01.dump
```

El respaldo se guarda fuera del equipo antes de una migración. Un volcado que nunca se restauró
no es todavía un respaldo.

### 9.4 Actualización

1. Traer los cambios y revisar migraciones nuevas.
2. Respaldar la base.
3. `docker compose up --build -d`; `db-init` aplica solo lo pendiente.
4. Ejecutar `academico/verificar.sh` y revisar los totales.

---

## 10. Código de terceros y licencias

| Componente | Versión | Licencia | Uso |
|---|---|---|---|
| FastAPI | ≥0.115,<1 | MIT | API de módulos y pasarela |
| Uvicorn | ≥0.30,<1 | BSD-3-Clause | Servidor ASGI |
| SQLAlchemy | ≥2.0.35 | MIT | ORM y acceso a datos |
| Pydantic | ≥2.9 | MIT | Validación de modelos y manifiestos |
| Alembic | ≥1.13 | MIT | Soporte de migraciones |
| httpx | ≥0.27,<1 | BSD-3-Clause | Cliente HTTP de la pasarela |
| psycopg | ≥3.2 | LGPL-3.0 | Driver de PostgreSQL |
| uuid6 | ≥2024.7.10 | MIT | Identificadores ordenables |
| openpyxl | ≥3.1 | MIT | Exportación a Excel del SDK |
| PostgreSQL | 16-alpine | PostgreSQL License | Base de datos |
| nginx | 1.27-alpine | BSD-2-Clause | Interfaz estática y proxy |
| Barlow | Regular, SemiBold y Bold | SIL OFL 1.1 | Tipografía de la interfaz (`academico/web/fonts`) |
| Python | 3.12-slim | PSF-2.0 | Runtime de módulos y pasarela |

**Código propio.** El SDK (`dev/sdk`) y los seis módulos (`dev/modules`) son código del proyecto;
los manifiestos declaran licencia MIT. Los módulos base `crm` y `projects` se incluyen en
`dev/` como referencia de desarrollo.

**Código no redistribuido.** El núcleo (`ghcr.io/novvus/core`) y la capa web
(`ghcr.io/novvus/web`) son componentes comerciales de la empresa: no se incluyen en este
repositorio ni se usan en la capa académica. La evidencia de su ejecución se limita a huellas
`sha256` y capturas que se entregaron a la empresa por separado.

**Documentación.** Los dos diagramas SVG de este reporte (`img/`) se produjeron con Mermaid 11.

---

## 11. Referencias

1. Docker Inc. *Docker Compose specification*. <https://docs.docker.com/compose/compose-file/>
2. Docker Inc. *Best practices for writing Dockerfiles*.
   <https://docs.docker.com/develop/develop-images/dockerfile_best-practices/>
3. PostgreSQL Global Development Group. *PostgreSQL 16 Documentation*.
   <https://www.postgresql.org/docs/16/>
4. FastAPI. *Documentation*. <https://fastapi.tiangolo.com/>
5. nginx. *ngx_http_proxy_module*. <https://nginx.org/en/docs/http/ngx_http_proxy_module.html>
6. GitHub. *Understanding GitHub Actions*. <https://docs.github.com/actions>
7. OWASP. *Docker Security Cheat Sheet*.
   <https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html>
8. NIST. *Application Container Security Guide* (SP 800-190).
9. Documentación del proyecto: `README.md`, `README-academico.md`, `TABLERO.md`.
10. Solucionario de la guía LINC49 (material de la materia), base de `GZSG_2017338_guia.md`.

---

## 12. Anexos

### 12.1 Estructura del repositorio

```text
novvus/
├── compose.yaml                 # 11 servicios
├── .env.example                 # variables sin secretos reales
├── docker/<servicio>/Dockerfile # una imagen por servicio
├── academico/                   # pasarela, init, semilla, web, verificación
├── dev/sdk/                     # SDK y pruebas
├── dev/modules/                 # seis módulos y migraciones
├── img/                        # diagramas que usa este reporte
├── .github/workflows/ci.yml     # CI/CD
├── GZSG_2017338_reporte.md      # este documento
├── GZSG_2017338_guia.md         # guía contestada
├── README.md                    # arranque en un paso
└── TABLERO.md                   # tablero de tareas
```

### 12.2 Credenciales de prueba

| Elemento | Valor |
|---|---|
| Interfaz | <http://localhost:8081> |
| Usuario de la interfaz | `novvus` |
| Contraseña de la interfaz | `Novvus2026` |
| API | <http://localhost:8080/modulos> |
| PostgreSQL (interno) | `novvus` / `novvus_demo`, base `novvus` |
| Organización de demostración | `01a1a51b-372e-74f3-b194-1b03e034628e` |

### 12.3 Reproducción

```bash
git clone https://github.com/SaulG-cmyk/novvus.git
cd novvus
git rev-parse HEAD
cp .env.example .env
docker compose up --build
bash academico/verificar.sh
```

Con eso se reconstruye el entorno descrito en este reporte, sin imágenes privadas ni pasos
manuales ocultos.
