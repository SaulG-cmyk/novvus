# Guía de estudio contestada — Tecnologías Computacionales I (LINC49)

**Alumno:** Gutiérrez Zapote Saúl Gabriel · **Cuenta:** 2017338
**Materia:** Tecnologías Computacionales I · **Clave:** LINC49 · **Ciclo:** 2026B
**Profesor:** Dr. J. Servin · **Fecha:** 1 de diciembre de 2026

---

## Cómo está resuelta esta guía

Cada uno de los 30 ejercicios conserva el enunciado abreviado, muestra el procedimiento completo
—fórmulas, sustitución de valores, unidades y redondeos— y cierra con los resultados clave. Cuando
el ejercicio admite más de una respuesta válida se explica el criterio de elección, porque en esta
materia no se califica solo el número: se califica la justificación.

Los datos de precios de nube son hipotéticos, de práctica, tal como indica el enunciado original;
no representan un presupuesto real. Los cálculos se presentan con las unidades explícitas y los
redondeos se conservan a la vista para poder reproducirlos.

| Unidad | Tema | Ejercicios |
|---|---|---|
| 1 | Cómputo en la nube | 1.1 – 1.4 |
| 2 | Contenedores y orquestadores | 2.1 – 2.10 |
| 3 | Modelo de cómputo sin servidor | 3.1 – 3.4 |
| 4 | Agilidad y DevOps | 4.1 – 4.5 |
| 5 | Desarrollo para móviles | 5.1 – 5.5 |
| 6 | Problemas integradores | 6.1 – 6.2 |

**Total: 30 ejercicios resueltos.**

---

## Unidad 1 · Cómputo en la nube

### Ejercicio 1.1 — Clasificación de servicios (BÁSICO)

**Enunciado.** Para cada uno de los seis casos, indique el modelo de servicio (IaaS, PaaS, SaaS o FaaS) y el modelo de despliegue (pública, privada, comunitaria o híbrida). Justifique en una línea los casos que podrían clasificarse de más de una forma: (a) una universidad renta máquinas virtuales y administra el sistema operativo, el runtime y su sistema de control escolar; (b) un centro de datos propio con OpenStack usado sólo por áreas internas; (c) varias alcaldías consumen una plataforma de trámites ya operada y compartida; (d) un equipo sólo aporta código Python que se ejecuta al llegar un archivo; (e) correo y procesador de textos web por suscripción; (f) la base de datos se queda en el centro de datos propio y la demanda del Buen Fin se absorbe con capacidad de un proveedor público.

**Procedimiento.** El criterio es identificar hasta dónde llega la administración del proveedor. En IaaS el proveedor entrega cómputo, red y almacenamiento, y el cliente administra desde el sistema operativo hacia arriba; en PaaS el proveedor administra el runtime y el cliente sólo despliega su aplicación; en SaaS el cliente únicamente usa la aplicación terminada; en FaaS el cliente aporta funciones disparadas por eventos y el proveedor administra runtime y escalado. Para el despliegue se observa quién es el usuario y dónde vive la infraestructura: pública (multi-tenant abierta), privada (una organización), comunitaria (varias organizaciones con interés común) e híbrida (combinación con intercambio de datos).

| Caso | Servicio | Despliegue | Razón |
|---|---|---|---|
| (a) | IaaS | Pública | Se rentan VM; el cliente administra SO, runtime y aplicación. |
| (b) | IaaS | Privada | OpenStack propio, sin multi-tenancy externa. |
| (c) | SaaS (o PaaS) | Comunitaria | Plataforma ya operada y compartida entre alcaldías. |
| (d) | FaaS | Pública | Sólo se aporta la función; el proveedor escala y ejecuta por evento. |
| (e) | SaaS | Pública | El proveedor administra toda la pila; el cliente sólo usa la app. |
| (f) | IaaS elástico | Híbrida | BD on-premise más capacidad pública para el pico, con intercambio de datos. |

Los casos ambiguos se resuelven por contrato: (c) es SaaS si la alcaldía sólo usa la plataforma y PaaS si despliega módulos propios sobre ella; (f) no constituye un modelo de servicio distinto, pues el proveedor público sigue ofreciendo IaaS y lo híbrido es el despliegue; (d) podría verse como PaaS si ejecutara una aplicación completa, pero el disparo por evento y la función efímera lo ubican en FaaS.

**Resultado.** (a) IaaS/pública; (b) IaaS/privada; (c) SaaS/comunitaria; (d) FaaS/pública; (e) SaaS/pública; (f) híbrida con IaaS elástico. La clasificación se decide por la frontera de administración y por quién comparte la infraestructura, no por el nombre comercial del servicio.

### Ejercicio 1.2 — Disponibilidad compuesta (INTERMEDIO)

**Enunciado.** Una aplicación web encadena en serie un proxy Nginx ($A=99.9\,\%$), una API y una base de datos ($A=99.95\,\%$). Cada instancia de la API tiene $A=99.5\,\%$. (a) Calcule la disponibilidad con una instancia de API y la caída esperada en un mes de 30 días, en minutos. (b) Repita con dos réplicas independientes de la API detrás del proxy. (c) Indique qué componente limita ahora, proponga una mejora y explique por qué duplicar la base de datos no equivale a multiplicar las probabilidades de falla como se hizo con la API.

**Procedimiento.** (a) En serie las disponibilidades se multiplican:
$$A_{\text{sistema}} = 0.999 \times 0.995 \times 0.9995 = 0.993508.$$
La indisponibilidad es $1-0.993508=0.006492$. Un mes de 30 días tiene $30\times24\times60=43\,200$ min, así que la caída esperada es $0.006492\times43\,200=280.45$ min, equivalentes a 4 h 40 min 27 s. (b) Dos réplicas independientes están en paralelo: fallan sólo si fallan ambas,
$$A_{\text{API},2}=1-(1-0.995)^2=1-0.000025=0.999975.$$
El sistema queda $0.999\times0.999975\times0.9995=0.998476$; la caída mensual baja a $(1-0.998476)\times43\,200=65.86$ min, es decir, 1 h 6 min. La reducción es $280.45-65.86=214.59$ min, un $76.5\,\%$ menos. (c) Con dos réplicas las disponibilidades individuales son proxy $99.9\,\%$, API $99.9975\,\%$ y BD $99.95\,\%$; el proxy es el menor y por tanto el nuevo cuello de botella. Duplicarlo activo-activo daría $1-0.001^2=99.9999\,\%$ y el límite pasaría a la base de datos.

| Magnitud | Valor |
|---|---|
| Disponibilidad con 1 API | $99.3508\,\%$ |
| Caída mensual con 1 API | $280.45$ min (4 h 40 min 27 s) |
| Disponibilidad de 2 API en paralelo | $99.9975\,\%$ |
| Disponibilidad del sistema con 2 API | $99.8476\,\%$ |
| Caída mensual con 2 API | $65.86$ min (1 h 6 min) |
| Reducción de caída | $214.59$ min ($76.5\,\%$) |

El cálculo de réplicas supone fallas independientes y conmutación instantánea, lo que no se cumple en una base de datos: las réplicas comparten dato, esquema, versión y a menudo zona o almacenamiento, por lo que sus fallas están correlacionadas; además, una réplica activa-pasiva no atiende escrituras hasta el failover, que tiene su propio MTTR, y puede haber lag de replicación o split-brain. La disponibilidad real de la pareja suele estar dominada por el tiempo de conmutación.

**Resultado.** (a) $99.3508\,\%$ y $280.45$ min/mes. (b) $99.8476\,\%$ y $65.86$ min/mes. (c) El proxy ($99.9\,\%$) es el nuevo límite y conviene redundarlo; la base de datos no se modela como réplicas independientes por fallas correlacionadas y tiempo de failover.

### Ejercicio 1.3 — Volumen de datos IoT y cómputo en el borde (INTERMEDIO)

**Enunciado.** Una red agrícola tiene 5 000 sensores; cada uno envía 200 bytes cada 10 s y el protocolo agrega $30\,\%$ de sobrecarga. (a) Calcule el volumen diario en GB y anual en TB que llega a la nube, y el ancho de banda promedio en Mbps con unidades decimales. (b) Un gateway de borde agrega las lecturas en un mensaje por minuto de 120 bytes útiles, con la misma sobrecarga; calcule el nuevo volumen diario y el factor de reducción. (c) Mencione dos riesgos de agregar en el borde y una condición en la que no sería aceptable.

**Procedimiento.** (a) Cada sensor produce $86\,400/10=8\,640$ lecturas al día. El volumen útil es $5\,000\times8\,640\times200=8.64\times10^9$ B, o sea 8.64 GB/día. Con sobrecarga: $8.64\times1.30=11.232$ GB/día; al año, $11.232\times365=4\,099.68$ GB $=4.09968$ TB $\approx4.10$ TB. Para el ancho de banda, la tasa es $5\,000/10=500$ lecturas/s; $500\times200=100\,000$ B/s útiles y $130\,000$ B/s con sobrecarga. Al convertir: $130\,000\times8=1\,040\,000$ bit/s $=1.04$ Mbps. Es un promedio: los picos pueden ser mayores si hay ráfagas o reconexiones. (b) El gateway envía $1\,440$ mensajes/día por sensor; con 120 B útiles y $30\,\%$ de sobrecarga son 156 B en el cable:
$$5\,000\times1\,440\times156=1.1232\times10^9\ \text{B/día}=1.1232\ \text{GB/día}.$$
El factor es $11.232/1.1232=10$; la sobrecarga es la misma y no altera el cociente. (c) Los riesgos son la pérdida de resolución temporal al conservar sólo mínimo, máximo y promedio por minuto, el gateway como punto único de falla y cuello de botella, y la latencia y superficie de ataque que añade el salto. No sería aceptable cuando se requiere detectar eventos de alta frecuencia o auditar el dato crudo: vibración de maquinaria, ECG, incendios con cambios súbitos o un requisito regulatorio de conservar la lectura original.

| Magnitud | Sin borde | Con agregación en el borde |
|---|---|---|
| Volumen diario útil | 8.64 GB | — |
| Volumen diario con sobrecarga | 11.232 GB | 1.1232 GB |
| Volumen anual | 4.10 TB | — |
| Ancho de banda promedio | 1.04 Mbps | — |
| Factor de reducción | — | $10\times$ |

**Resultado.** (a) 8.64 GB/día útil, 11.232 GB/día con sobrecarga, 4.10 TB/año y 1.04 Mbps promedio. (b) 1.1232 GB/día y reducción de $10\times$. (c) Riesgos: pérdida de resolución, gateway como SPOF y latencia/seguridad; no es aceptable si se necesitan picos, auditoría del dato crudo o alarmas subminuto.

### Ejercicio 1.4 — Responsabilidad compartida ante un incidente (AVANZADO)

**Enunciado.** Una startup despliega su API en máquinas virtuales de un proveedor IaaS y sufre tres incidentes: (i) falla un disco físico del proveedor; (ii) un atacante explota una vulnerabilidad de OpenSSL que no se parcheó en el SO de la VM; (iii) un bucket con respaldos queda configurado como público. Indique de quién es la responsabilidad en cada caso, qué cambiaría en (ii) si la API migrara a FaaS y a SaaS, y por qué (iii) sigue siendo responsabilidad del cliente en cualquier modelo.

**Procedimiento.** Se aplica la regla de responsabilidad compartida: el proveedor asegura la nube (hardware, red, energía, hipervisor y, según el modelo, más capas) y el cliente asegura lo que está en la nube (datos, identidades, configuración y, en IaaS, el sistema operativo invitado). (i) El disco físico, la red, la energía y el hipervisor son infraestructura del proveedor; el cliente no tiene acceso ni control sobre ese hardware, y el proveedor debe redundarlo y restaurar. (ii) En IaaS el cliente administra el SO invitado: parches, configuración, usuarios y aplicaciones; OpenSSL dentro de la VM es suyo aunque el hardware sea del proveedor. (iii) La clasificación de datos, las políticas del bucket, IAM, el cifrado y el control de acceso son del cliente; el proveedor no puede decidir qué datos son públicos ni quién debe leerlos.

| Incidente | Responsable en IaaS | Razón |
|---|---|---|
| (i) Disco físico | Proveedor | Hardware e hipervisor fuera del control del cliente. |
| (ii) OpenSSL sin parche | Cliente | El SO invitado y su parcheo son del cliente. |
| (iii) Bucket público | Cliente | Clasificación de datos y control de acceso son del cliente. |

Al migrar a FaaS, el proveedor administra SO, runtime y parcheo de la plataforma, así que el OpenSSL del host deja de ser responsabilidad del cliente; éste sigue respondiendo por el código de la función, las dependencias que empaqueta (por ejemplo, una librería criptográfica incluida en el paquete), la configuración, los permisos IAM y los datos. En SaaS el proveedor administra toda la pila, incluidas la aplicación y sus librerías, y el parcheo es suyo; el cliente sólo responde por cuentas, permisos, integraciones, datos que carga y configuración de compartición. La frontera se mueve, pero no desaparece. (iii) no se delega porque un bucket público no es una falla de infraestructura sino una decisión de configuración y clasificación: el proveedor no sabe si esos respaldos contienen datos personales, secretos o información financiera. Aun en SaaS el cliente decide qué comparte, con quién y con qué permisos; el proveedor puede ofrecer bloqueo de acceso público, cifrado y detección de datos sensibles, pero configurarlos y monitorear accesos sigue siendo del cliente.

**Resultado.** (i) proveedor; (ii) cliente en IaaS y proveedor en FaaS/SaaS, salvo las dependencias que el cliente empaquete; (iii) cliente en todos los modelos, porque implica clasificación de datos y control de acceso. El criterio es quién administra la capa y quién decide sobre los datos, no quién es dueño del hardware.

## Unidad 2 · Contenedores y orquestadores

### Ejercicio 2.1 — Diagnóstico de un Dockerfile (INTERMEDIO)

**Enunciado.** Se analiza el Dockerfile de una API en FastAPI con tiempos medidos de apt-get 90 s, pip install 120 s y el resto despreciable: `FROM python:3.12-slim`, `WORKDIR /code`, `COPY . .`, `RUN apt-get update && apt-get install -y gcc libpq-dev`, `RUN pip install -r requirements.txt`, `RUN rm -rf /var/lib/apt/lists/*` y `CMD uvicorn app.main:app --host 0.0.0.0 --port 8000`. (a) Si cambia una línea de `app/main.py`, ¿qué capas se reconstruyen y cuánto tarda? Reordene para que el mismo cambio tarde menos de 5 s. (b) Explique por qué la línea 6 no reduce el tamaño de la imagen y corríjala. (c) Con la forma shell de `CMD`, `docker stop` tarda unos 10 s; explique la causa y corríjala. (d) Proponga una construcción multietapa que elimine gcc de la imagen final y un `.dockerignore` mínimo.

**Procedimiento.** (a) Cada `RUN`, `COPY` o `ADD` crea una capa. Al cambiar `app/main.py` cambia el contenido de `COPY . .` (línea 3), su hash de caché deja de coincidir y se invalidan las capas posteriores 4, 5, 6 y 7; se repiten apt-get (90 s) y pip install (120 s), unos 210 s (3 min 30 s) por un cambio de una línea. El orden correcto pone primero lo que cambia poco: dependencias del sistema, luego `requirements.txt`, luego el código. Así un cambio de código sólo invalida `COPY . .` y `CMD` y baja a menos de 5 s; si cambia `requirements.txt` se rehace pip install pero no apt-get. (b) El sistema de capas overlay2 es de sólo lectura hacia abajo y copy-on-write hacia arriba: borrar en una capa superior no elimina los bytes de la inferior, sólo crea un whiteout que los oculta, y `docker history` sigue mostrando el tamaño de la capa de apt-get. La corrección es limpiar en el mismo `RUN` que instala, con `--no-install-recommends` y versiones fijadas. (c) La forma shell no ejecuta uvicorn directamente: Docker la traduce a `/bin/sh -c "uvicorn ..."`, de modo que el PID 1 es `sh`, que no reenvía SIGTERM al hijo; Docker espera los 10 s de gracia y envía SIGKILL, cortando peticiones en vuelo. La forma exec hace que uvicorn sea PID 1 y reciba SIGTERM. (d) La etapa `builder` instala gcc y libpq-dev y construye wheels; la etapa final sólo copia los wheels y la librería runtime libpq5, de modo que gcc y libpq-dev no llegan a la imagen final. El `.dockerignore` debe excluir `.git`, `.github`, `__pycache__`, `*.py[cod]`, `.venv`, `venv`, `.env`, `.env.*`, `.pytest_cache`, `.mypy_cache`, `tests`, `docs`, `*.md`, `Dockerfile` y `.dockerignore`, para no enviar secretos ni cachés al contexto (excluir tests es opcional si se ejecutan dentro de la imagen).

| Punto | Situación | Corrección |
|---|---|---|
| (a) | Se rehacen capas 3–7: ~210 s | Sistema → requirements → pip → `COPY . .` |
| (b) | `rm -rf` en otra capa deja whiteout | Limpiar en el mismo `RUN` |
| (c) | `sh` es PID 1 y no reenvía SIGTERM | `CMD ["uvicorn", ...]` (exec) |
| (d) | gcc y libpq-dev en la imagen final | Multietapa con wheels y libpq5 |

**Resultado.** (a) Se rehacen las líneas 3–7 en ~210 s; con el reordenamiento el cambio de código baja a menos de 5 s. (b) El borrado en otra capa deja un whiteout; se limpia en el mismo `RUN`. (c) `sh` es PID 1 y no reenvía SIGTERM; se usa la forma exec. (d) Multietapa con wheels y libpq5, más `.dockerignore` para secretos y cachés.

### Ejercicio 2.2 — Reparto de CPU con cgroups (AVANZADO)

**Enunciado.** En un anfitrión con 2 núcleos se ejecutan tres contenedores intensivos en CPU: A con `--cpu-shares 1024`, B con `2048` y C con `512`. (a) Si los tres son multihilo y siempre tienen trabajo, ¿qué fracción de núcleo recibe cada uno? (b) Repita si cada proceso es de un solo hilo, redistribuyendo el excedente. (c) ¿Qué recibe A si B y C están ociosos? Compare con `--cpus 0.5`. (d) Escriba los valores de `--cpu-period` y `--cpu-quota` equivalentes a `--cpus 1.5`.

**Procedimiento.** (a) La suma de pesos es $1024+2048+512=3584$. Con 2 núcleos el reparto es proporcional:
$$\text{núcleos}_i=\frac{\text{shares}_i}{3584}\times2.$$
A recibe $1024/3584\times2=0.571$ núcleos ($28.57\,\%$), B $2048/3584\times2=1.143$ ($57.14\,\%$) y C $512/3584\times2=0.286$ ($14.29\,\%$); la suma es 2.000. (b) Un hilo no puede ejecutarse en dos núcleos a la vez, así que B no puede usar sus 1.143 y se queda en 1.000. El excedente $1.143-1.000=0.143$ se reparte entre A y C en la proporción $1024:512=2:1$: A queda en $0.571+(2/3)(0.143)=0.667$ y C en $0.286+(1/3)(0.143)=0.333$. Las fracciones de los 2 núcleos son $33.3\,\%$, $50.0\,\%$ y $16.7\,\%$. (c) `--cpu-shares` es un peso relativo que sólo actúa bajo contención: si B y C están ociosos, A puede usar todo el anfitrión, hasta 2 núcleos si es multihilo o 1 si es de un solo hilo. `--cpus 0.5` es una cuota absoluta y lo topa a 0.5 núcleos aun con el resto ocioso. (d) Con el periodo por defecto de 100 000 µs, la cuota es $\text{cpus}\times\text{period}=1.5\times100\,000=150\,000$ µs. En cgroups v2 se escribe `cpu.max = "150000 100000"`; el periodo debe estar entre 1 000 y 1 000 000 µs y la cuota debe ser al menos 1 000 µs.

| Contenedor | Shares | Multihilo (núcleos) | Un hilo (núcleos) | Fracción de 2 CPU |
|---|---|---|---|---|
| A | 1024 | 0.571 | 0.667 | $33.3\,\%$ |
| B | 2048 | 1.143 | 1.000 | $50.0\,\%$ |
| C | 512 | 0.286 | 0.333 | $16.7\,\%$ |
| Total | 3584 | 2.000 | 2.000 | $100\,\%$ |

**Resultado.** (a) A 0.571, B 1.143 y C 0.286 núcleos. (b) A 0.667, B 1.000 y C 0.333. (c) A usa hasta 2 núcleos sin competencia; con `--cpus 0.5` queda topado a 0.5 siempre. (d) `--cpu-period=100000` µs y `--cpu-quota=150000` µs.

### Ejercicio 2.3 — Planificación de memoria y bin packing (INTERMEDIO)

**Enunciado.** Un servicio corre con Gunicorn y 4 workers Uvicorn; cada worker usa 150 MB en estado estable y el proceso maestro 60 MB. (a) Proponga un límite `--memory` con $25\,\%$ de margen y explique qué ocurre si el contenedor lo rebasa. (b) El clúster tiene nodos de 4 GB, de los cuales 0.5 GB están reservados para el SO y el agente. ¿Cuántas réplicas caben por nodo y cuántos nodos se necesitan para 14 réplicas si debe sobrevivir la caída de un nodo sin perder capacidad? (c) Explique el efecto cascada de aumentar las asignaciones si el límite sube a 1 GB.

**Procedimiento.** (a) El consumo estable es $4\times150+60=660$ MB. Con $25\,\%$ de margen: $660\times1.25=825$ MB, que se declara con `--memory=825m --memory-swap=825m`. Igualar swap y RAM impide que el contenedor crezca usando swap; si se omite, Docker permite swap adicional y el límite efectivo se vuelve menos predecible. En Docker `m` significa MiB, así que 825m son 825 MiB ($\approx865$ MB) y el margen real es algo mayor que $25\,\%$, lo cual es aceptable. Si se rebasa el límite, el kernel intenta reclamar page cache; si no alcanza, el OOM killer del cgroup mata un proceso, normalmente el de mayor consumo (un worker o el maestro); el contenedor termina con código 137 y `docker inspect` muestra `"OOMKilled": true`, pudiendo entrar en crash-loop con política de reinicio. Por eso el límite debe cubrir el pico real, no sólo el promedio. (b) La capacidad usable por nodo es $4-0.5=3.5$ GB $=3\,584$ MB. Con el límite de 825 MB: $\lfloor3\,584/825\rfloor=4$ réplicas por nodo. Para 14 réplicas se requieren $\lceil14/4\rceil=4$ nodos, pero al caer uno quedan $3\times4=12<14$; para tolerar la falla se resuelve $(N-1)\times4\ge14\Rightarrow N\ge4.5\Rightarrow N=5$. Con 5 nodos hay 20 espacios y al perder uno quedan 16, suficientes para 14 con 2 de holgura. (c) Con 1 GB por réplica: $\lfloor3\,584/1\,024\rfloor=3$ por nodo; para 14 se necesitan $\lceil14/3\rceil=5$ nodos y para tolerar una caída $(N-1)\times3\ge14\Rightarrow N=6$. Se pasa de 5 a 6 nodos ($+20\,\%$ de infraestructura) y la densidad baja de 4 a 3.

| Escenario | Réplicas/nodo | Nodos para 14 | Nodos con tolerancia |
|---|---|---|---|
| Límite 825 MB | 4 | 4 | 5 |
| Límite 1 GB | 3 | 5 | 6 |

El margen extra de 175 MB por réplica casi nunca se usa, pero el planificador lo reserva y deja de estar disponible para otros servicios; al replicarse la práctica, el clúster se llena de capacidad ociosa, aparecen pods `Pending`, el autoescalador agrega nodos y sube el costo. Si se suben también los requests se pueden expulsar cargas que antes cabían. La práctica correcta es medir el working set, fijar requests cercanos al uso real con margen pequeño, limits de $1.2$–$1.5\times$ y revisar con datos (VPA/HPA), no “por si acaso”. En Kubernetes se agenda con requests, no con limits: con `requests.memory=660m` y `limits.memory=825m` caben 5 por nodo y bastarían 4 nodos para tolerar una falla, pero si todos llegan al límite el nodo se satura.

**Resultado.** (a) 660 MB reales y límite de 825 MB; al rebasarlo hay OOM kill (código 137, `OOMKilled`). (b) 4 réplicas/nodo; 4 nodos para 14, pero 5 para tolerar la caída de uno. (c) Con 1 GB bajan a 3 por nodo y se necesitan 5 nodos (6 con tolerancia): menos densidad, más costo y riesgo de pods pendientes.

### Ejercicio 2.4 — Volúmenes y permisos UID/GID (INTERMEDIO)

**Enunciado.** Una imagen ejecuta su proceso como `USER app`, UID 1000. El operador ejecuta `docker run -v /srv/uploads:/data/uploads mi-api:1.0`. El directorio `/srv/uploads` del anfitrión pertenece a `root:root` con permisos 755 y la API falla con `Permission denied` al escribir. (a) Explique la causa en términos de UID numéricos. (b) Proponga dos correcciones adecuadas y explique por qué `chmod 777` es una mala corrección. (c) ¿Por qué no ocurre con un volumen nombrado vacío si la imagen ya contiene `/data/uploads` con dueño `app`?

**Procedimiento.** (a) Un montaje bind no traduce propietarios: expone el directorio del anfitrión tal cual. `/srv/uploads` es `root:root` (UID 0, GID 0) con 755, esto es, el dueño puede leer, escribir y ejecutar y el grupo y los demás sólo leer y ejecutar. El proceso corre con UID 1000, que en el anfitrión cae en “otros” (no es el dueño ni pertenece al grupo 0), por lo que no tiene permiso de escritura. El nombre `app` no viaja con el archivo: dentro de la imagen existe un usuario `app` con UID 1000, pero en el anfitrión ese UID puede llamarse de otra forma o no existir; el kernel sólo compara números. Lo mismo aplica al GID: si el directorio fuera `1000:1000` con 755, el proceso sí podría escribir. (b) Primera corrección: alinear el dueño del anfitrión con el UID/GID del proceso mediante `chown -R 1000:1000 /srv/uploads` (o el UID real de `app`), lo más directo cuando el directorio es dedicado al servicio. Segunda: usar un volumen nombrado o un init container que ajuste el dueño; con `docker volume create uploads` y `-v uploads:/data/uploads`, Docker inicializa el volumen con el contenido y los permisos de la imagen, y si `/data/uploads` ya tiene dueño `app`, el proceso escribe. También vale ejecutar con `--user "$(id -u):$(id -g)"` para coincidir con el dueño del host, o usar un grupo común con `chgrp` y permiso 2775 (setgid) para que los archivos nuevos hereden el grupo. `chmod 777` permite leer, escribir y ejecutar a cualquier usuario y proceso del anfitrión y del contenedor: rompe el mínimo privilegio, facilita que un proceso comprometido modifique o borre archivos, impide auditar quién escribió y no arregla la causa (la diferencia de UID), sólo la oculta; además los archivos nuevos quedan con el UID del proceso y un umask que puede reintroducir el problema. En producción se usan dueños numéricos alineados, grupos y permisos 750/770. (c) Al montar un volumen nombrado vacío sobre un directorio que ya existe en la imagen, Docker copia el contenido de ese directorio, incluidos sus metadatos de dueño y permisos, al volumen en el primer uso; si la imagen trae `/data/uploads` con dueño `app` (UID 1000), el volumen nace con ese dueño y el proceso puede escribir. Ese copiado inicial no ocurre con un bind mount, que expone el directorio del host sin copiar nada, ni tampoco si el volumen ya tiene datos o se usa `volume-nocopy`.

**Resultado.** (a) 755 y dueño `root:root` dejan al UID 1000 en “otros”, sin escritura; los nombres de usuario no importan, sólo los UID/GID numéricos. (b) `chown 1000:1000` del directorio o un volumen nombrado/init container; 777 es inseguro y no corrige la causa. (c) Docker copia al volumen vacío el contenido y los permisos del directorio de la imagen; el bind no copia.

### Ejercicio 2.5 — Depuración de un Deployment y Service en Kubernetes (AVANZADO)

**Enunciado.** El manifiesto se aplica sin errores, pero `curl http://api/` desde otro Pod no responde y durante los despliegues los usuarios reciben 502. Identifique cinco problemas, explique la consecuencia de cada uno y proponga su corrección. Explique además por qué una sonda de liveness que consulta la base de datos puede causar una falla en cascada.

**Procedimiento.** Se revisan selector, puertos, sondas, etiquetas de imagen y recursos. Los cinco problemas son: (1) el Service selecciona `app: api` pero los Pods tienen `app: api-web`, por lo que no hay Endpoints y `curl` falla con 503 o “no responde”; se unifica la etiqueta en selector y template. (2) El Service usa `targetPort: 80` pero el contenedor escucha en 8000; el tráfico llega al puerto equivocado y hay conexión rechazada y 502 en el ingress o proxy; se corrige con `targetPort: 8000` (el `containerPort` es informativo). (3) La liveness consulta `/salud-bd`, que depende de la base de datos; si la BD se degrada, todas las réplicas fallan la liveness a la vez y kubelet las reinicia en cascada, se pierde capacidad y se agrava la caída; la liveness debe ser sólo de proceso (`/salud-vivo`, sin dependencias) y la readiness la que compruebe dependencias (`/salud`). (4) No hay `readinessProbe`: durante un rolling update el Service envía tráfico a Pods nuevos que aún no están listos o a los que están terminando, causando 502 intermitentes; se agrega readiness y una `startupProbe` para el arranque lento. (5) La imagen usa `:latest`: no hay trazabilidad ni rollback reproducible, `kubectl set image` con el mismo tag puede no disparar un rollout y cada nodo puede ejecutar una versión distinta; se usa un tag inmutable por versión o digest y `imagePullPolicy: IfNotPresent`.

| # | Problema | Consecuencia | Corrección |
|---|---|---|---|
| 1 | Selector `app: api` vs Pods `app: api-web` | Sin Endpoints; 503 | Unificar la etiqueta |
| 2 | `targetPort: 80` con app en 8000 | Conexión rechazada y 502 | `targetPort: 8000` |
| 3 | Liveness consulta la BD | Reinicio en cascada de réplicas | Liveness local; readiness para dependencias |
| 4 | Falta readinessProbe | 502 durante el rollout | Añadir readiness y startupProbe |
| 5 | Imagen `:latest` | Sin trazabilidad ni rollback | Tag inmutable o digest |

La liveness responde a “¿este proceso está vivo y puede recuperarse solo?”. Usarla para comprobar una dependencia externa hace que cualquier lentitud o caída de la BD se interprete como “el proceso está muerto”: kubelet reinicia el contenedor, la app vuelve a conectarse, aumenta la carga sobre una BD ya degradada y falla otra vez; con 3 réplicas pueden reiniciarse casi al mismo tiempo y pasar de “BD lenta” a “cero instancias sirviendo”. La dependencia debe reflejarse en readiness (dejar de enviar tráfico sin matar el proceso), no en liveness. Otros problemas relevantes son la ausencia de `resources.requests/limits`, sondas con valores por defecto sin `initialDelaySeconds`/`timeoutSeconds` y la falta de `PodDisruptionBudget`; sin requests el scheduler no planifica bien y una app lenta puede fallar la liveness antes de arrancar y entrar en `CrashLoopBackOff`. El manifiesto corregido usa `replicas: 3`, `maxSurge: 1`, `maxUnavailable: 0`, `readinessProbe` en `/salud` cada 5 s, `livenessProbe` en `/salud-vivo` con `initialDelaySeconds: 10`, `startupProbe` con `failureThreshold: 30`, `requests: {cpu: 100m, memory: 128Mi}`, `limits: {cpu: 500m, memory: 256Mi}`, Service con `port: 80` y `targetPort: 8000`, y un PDB con `minAvailable: 2`. Con `maxUnavailable: 0` y `maxSurge: 1` el rollout crea un Pod nuevo, espera a que esté ready y sólo entonces retira uno viejo.

**Resultado.** Los cinco problemas son selector desalineado, `targetPort` 80 frente a 8000, liveness que consulta la BD, falta de readiness y tag `:latest`. La liveness con dependencia reinicia todas las réplicas cuando la BD falla; se corrige moviendo esa comprobación a readiness y usando la liveness sólo para el proceso local.

### Ejercicio 2.6 — Aritmética de actualizaciones progresivas (INTERMEDIO)

**Enunciado.** (a) Un Deployment tiene `replicas: 10`, `maxSurge: 25 %` y `maxUnavailable: 25 %`; Kubernetes redondea hacia arriba el surge y hacia abajo la indisponibilidad. ¿Cuál es el número máximo de Pods simultáneos y el mínimo de Pods disponibles? (b) En Docker Swarm, un servicio con 12 réplicas se actualiza con `--update-parallelism 3 --update-delay 15s`; cada tarea tarda 20 s en reemplazarse y quedar sana. Estime la duración total. (c) La versión nueva cambia el nombre de un campo en la respuesta JSON; explique qué problema aparece durante (b) y cómo lo resuelve un despliegue blue-turquoise-green.

**Procedimiento.** (a) $25\,\%$ de 10 es 2.5. El surge se redondea hacia arriba y la indisponibilidad hacia abajo:
$$\text{maxSurge}=\lceil2.5\rceil=3,\qquad \text{maxUnavailable}=\lfloor2.5\rfloor=2.$$
El máximo de Pods es $r+\lceil s\cdot r\rceil=10+3=13$ y el mínimo disponible es $r-\lfloor u\cdot r\rfloor=10-2=8$. Durante la actualización puede haber hasta 13 Pods (10 viejos más 3 nuevos, o una mezcla) y nunca menos de 8 listos; el precio es capacidad extra temporal y el beneficio es no caer por debajo de 8. (b) Con 12 réplicas y paralelismo 3 se forman $12/3=4$ lotes. Cada lote tarda 20 s y entre lotes hay 15 s de espera: si la espera se aplica sólo entre lotes, $4\times20+3\times15=80+45=125$ s $\approx2$ min 5 s; si la herramienta aplica también el delay después del último lote, $4\times(20+15)=140$ s. La estimación útil es 125–140 s, más el tiempo de detección de salud y de programación. (c) Durante el rolling update conviven versiones: unos Pods responden con el campo viejo y otros con el nuevo (`nombre` frente a `nombre_completo`) y el cliente falla aunque el servicio esté “sano”; los errores son intermitentes y dependen de qué réplica atendió, y también puede fallar la lectura si la versión nueva escribe un esquema que la vieja no entiende. Blue-green o blue-turquoise-green levanta un entorno “green” con la versión nueva, lo prueba con tráfico interno y cambia el tráfico de forma atómica (o gradual en la fase “turquesa”, a modo de canario), dejando “blue” intacto para volver en segundos. Para el contrato JSON la transición debe ser compatible: devolver ambos campos durante una ventana, versionar la API (`/v2/`), adaptar los clientes y luego retirar el campo viejo; el cambio de nombre no debe ser un flag day.

**Resultado.** (a) Máximo 13 Pods y mínimo 8 disponibles. (b) 4 lotes: 125 s, hasta 140 s si el delay se aplica al final. (c) Conviven esquemas incompatibles y los clientes fallan de forma intermitente; blue-green/turquesa cambia el tráfico de forma controlada y permite rollback, junto con compatibilidad hacia atrás o versionado.

### Ejercicio 2.7 — Quórum y zonas de disponibilidad (INTERMEDIO)

**Enunciado.** (a) Complete la tabla de tolerancia a fallas para clústeres con 1 a 7 nodos administradores (Raft) y explique por qué 4 administradores no son mejores que 3. (b) Se tienen 5 administradores en 2 zonas (3+2): ¿qué ocurre si cae la zona con 3? Compare con 3 zonas (2+2+1). (c) ¿Qué deja de funcionar y qué sigue funcionando en un Swarm que perdió el quórum?

**Procedimiento.** (a) Con $n$ administradores la mayoría es $\lfloor n/2\rfloor+1$ y se toleran $\lfloor(n-1)/2\rfloor$ fallas. Para $n=1$: mayoría 1 y 0 fallas; $n=2$: 2 y 0, peor que 1 porque se necesitan ambos; $n=3$: 2 y 1, mínimo recomendado para producción; $n=4$: 3 y 1, igual tolerancia que 3 con más costo y latencia; $n=5$: 3 y 2, siguiente salto útil; $n=6$: 4 y 2, igual que 5 pero más costoso; $n=7$: 4 y 3, útil en despliegues grandes. Cuatro no mejora a tres porque ambos toleran una sola falla, pero 4 exige 3 votos para escribir en vez de 2 y mantiene una cuarta copia del log: más tráfico, más latencia de consenso, más costo y más superficie de mantenimiento sin ganar disponibilidad; la tolerancia sólo aumenta al pasar a 5. Los números pares son ineficientes y por eso se usan 3, 5 o 7. (b) Con 5 administradores el quórum es 3. En un reparto 3+2 la zona de 3 es un punto crítico: si cae, quedan 2 < 3 y se pierde el quórum, con lo que el plano de control deja de escribir; si cae la zona de 2, quedan 3 ≥ 3 y sobrevive, pero el reparto es asimétrico y una zona es más peligrosa que la otra. Con 3 zonas (2+2+1) la caída de cualquiera deja 3 o 4 ≥ 3 y el clúster sobrevive a cualquier falla de una zona. La lección es que no basta el número total: importa la distribución, y con 5 nodos 2+2+1 es mejor que 3+2 porque ninguna zona concentra la mayoría. (c) Sin quórum sigue funcionando el plano de datos: los contenedores y tareas ya programados continúan ejecutándose y sirviendo tráfico, y las redes overlay y los volúmenes existentes siguen operando; el clúster no se “apaga” de golpe. Deja de funcionar el plano de control: no se pueden crear, actualizar, escalar ni eliminar servicios, no se programan tareas nuevas, no se promueven nodos y no se reconcilia el estado deseado; si un contenedor muere no se reemplaza y los comandos `docker service ...` fallan o quedan esperando. La recuperación requiere restaurar un manager desde respaldo o, como último recurso, `docker swarm init --force-new-cluster` en un manager, con pérdida de parte del estado y reincorporación de nodos.

| n | Mayoría necesaria | Fallas toleradas | Comentario |
|---|---|---|---|
| 1 | 1 | 0 | Sin redundancia |
| 2 | 2 | 0 | Peor que 1: no tolera fallas |
| 3 | 2 | 1 | Mínimo recomendado |
| 4 | 3 | 1 | Igual que 3, más costo y latencia |
| 5 | 3 | 2 | Siguiente salto útil |
| 6 | 4 | 2 | Igual que 5, más costoso |
| 7 | 4 | 3 | Tolera 3 fallas |

**Resultado.** (a) 1: 1/0; 2: 2/0; 3: 2/1; 4: 3/1; 5: 3/2; 6: 4/2; 7: 4/3. Cuatro no mejora a tres: misma tolerancia con más costo y latencia. (b) 3+2 pierde el quórum si cae la zona de 3; 2+2+1 sobrevive a cualquier zona. (c) Sigue el plano de datos; se detiene el control (sin updates, escala, reprogramación ni autorreparación).

### Ejercicio 2.8 — Agotamiento de puertos efímeros (AVANZADO)

**Enunciado.** Un servicio en contenedores abre una conexión TCP nueva hacia la misma base de datos (IP y puerto fijos) por cada petición y la cierra al terminar. El anfitrión usa `ip_local_port_range = 32768 60999` y los sockets permanecen 60 s en `TIME_WAIT`. (a) ¿Cuántas conexiones nuevas por segundo puede sostener hacia ese destino antes de agotar los puertos? (b) El servicio recibe 600 peticiones/s y aparecen errores `EADDRNOTAVAIL`; calcule la capacidad si se amplía el rango a `25000 65000`, indique si es suficiente y qué precaución exige el cambio. (c) Proponga la solución de fondo y explique por qué es mejor que ajustar el kernel.

**Procedimiento.** (a) El número de puertos es inclusivo: $60\,999-32\,768+1=28\,232$. Cada conexión ocupa un puerto de origen durante 60 s en `TIME_WAIT`; como el destino (IP:puerto) es fijo, el límite se calcula por esa tupla:
$$\text{tasa}_{\max}\approx\frac{28\,232}{60}=470.5\ \text{conexiones/s}.$$
A 600 peticiones/s se necesitan $600\times60=36\,000$ puertos simultáneos en `TIME_WAIT` y faltan 7 768, de ahí los `EADDRNOTAVAIL` intermitentes. (b) Con el rango ampliado: $65\,000-25\,000+1=40\,001$ puertos, o sea $40\,001/60=666.7$ conexiones/s; como $600\times60=36\,000<40\,001$, sí alcanza para 600 peticiones/s con 4 001 puertos de holgura ($\approx11\,\%$). La holgura es pequeña: un pico a 667 peticiones/s o un aumento de `TIME_WAIT` vuelve a agotar el rango, así que no es solución para crecimiento sostenido. El cambio exige cuidar que el rango no se solape con puertos de servicios que escuchan, con el rango NodePort de Kubernetes (30000–32767) ni con puertos reservados, usando `ip_local_reserved_ports` si hace falta; es un cambio del host que afecta a todos los contenedores que comparten su namespace de red, debe aplicarse en todos los nodos y persistirse en `/etc/sysctl.d/`; conviene revisar `nf_conntrack_max` y la tabla de conexiones, porque más puertos implican más entradas, validar firewall/NAT y tener plan de reversa, y no ampliar a ciegas hasta 65 535. (c) El problema no es el rango sino el patrón de abrir y cerrar una conexión por petición. La solución es un pool de conexiones persistentes con keep-alive: el cliente HTTP reutiliza un conjunto acotado de sockets y para la base de datos se usa un pooler como PgBouncer o el pool nativo del driver; con 50–100 conexiones reutilizadas se atienden miles de peticiones/s sin crear 600 sockets por segundo. Es mejor que ajustar el kernel porque elimina el `TIME_WAIT` por petición, reduce el costo de handshake TCP/TLS, baja la latencia, disminuye la carga sobre la base de datos y no depende de un parámetro global del host; el ajuste de kernel sólo pospone el límite y puede afectar a otros servicios.

| Escenario | Puertos | Capacidad | ¿Cubre 600/s? |
|---|---|---|---|
| Rango actual 32768–60999 | 28 232 | 470.5 conn/s | No: faltan 7 768 |
| Rango ampliado 25000–65000 | 40 001 | 666.7 conn/s | Sí, con $\approx11\,\%$ de holgura |

**Resultado.** (a) $\approx470.5$ conexiones/s; a 600/s se necesitan 36 000 puertos y sólo hay 28 232. (b) 40 001 puertos dan 666.7/s: sí alcanza para 600/s con $\approx11\,\%$ de holgura, cuidando solapamientos (NodePort), conntrack, persistencia y alcance host-wide. (c) Pool/keep-alive y PgBouncer; es mejor porque elimina el churn de conexiones en lugar de sólo ampliar el límite.

### Ejercicio 2.9 — Descubrimiento de servicios (INTERMEDIO)

**Enunciado.** Compare los patrones de descubrimiento del lado del cliente y del lado del servidor con respecto a dónde vive la lógica de balanceo, número de saltos de red, acoplamiento del cliente con el registro y comportamiento cuando una instancia muere entre dos consultas. Indique a cuál patrón corresponde un Service ClusterIP de Kubernetes y a cuál el DNS interno de Docker Compose con varias réplicas.

**Procedimiento.** En el patrón del lado del cliente, el cliente consulta el registro, elige una instancia y aplica su propia política (round-robin, least-connections, etc.); el balanceo vive en el cliente, hay normalmente un solo salto de red (cliente → instancia) sin intermediario de datos, el acoplamiento con el registro es alto porque el cliente debe conocer su formato o API, cachear la lista y refrescarla, y si una instancia muere entre consultas el cliente sigue enviando a la IP muerta hasta que expira su caché o detecta el fallo, con timeouts y necesidad de reintento y refresco. En el patrón del lado del servidor el balanceo vive en un balanceador, proxy o VIP: el cliente no elige, envía al punto de entrada y el componente decide; hay un salto adicional (cliente → balanceador → instancia), el balanceador puede ser cuello de botella y hay que redundarlo, el acoplamiento con el registro es bajo porque el cliente sólo conoce un DNS estable o una VIP, y si una instancia muere el balanceador la detecta con health checks, la saca de rotación y reintenta en otra, normalmente sin que el cliente se entere.

| Dimensión | Lado del cliente | Lado del servidor |
|---|---|---|
| Balanceo | En el cliente, con su política | En LB, proxy o VIP |
| Saltos de red | 1 (cliente → instancia) | 2 (cliente → LB → instancia) |
| Acoplamiento al registro | Alto: formato/API, caché y refresco | Bajo: DNS estable o VIP |
| Instancia muerta | Errores hasta expirar la caché | Health check, expulsión y reintento |

Un Service ClusterIP de Kubernetes es descubrimiento del lado del servidor: el cliente usa un DNS estable (`api`) que resuelve a una IP virtual y kube-proxy (iptables/IPVS) hace DNAT hacia uno de los Endpoints listos; el cliente no consulta el registro ni elige Pod. El precio es un salto lógico y el estado de kube-proxy, pero se gana desacoplamiento y health checking vía readiness. El DNS interno de Docker Compose con varias réplicas es del lado del cliente: el DNS embebido devuelve varias direcciones A y el cliente o la librería HTTP elige a cuál conectarse; no hay balanceador con health checks, así que si una réplica muere el DNS puede seguir devolviendo su IP hasta que expire la caché o el TTL y el cliente debe reintentar. Docker Swarm añade una VIP y routing mesh, lo que se acerca al patrón del lado del servidor; Compose no.

**Resultado.** Cliente: balanceo en el cliente, sin salto extra, alto acoplamiento al registro y errores ante una instancia muerta hasta refrescar. Servidor: balanceo en LB/VIP, un salto extra, bajo acoplamiento y health check con reintento. ClusterIP corresponde al lado del servidor; el DNS de Compose, al lado del cliente.

### Ejercicio 2.10 — Endurecimiento de contenedores (AVANZADO)

**Enunciado.** Un compañero propone ejecutar `docker run -d --privileged -p 80:80 -v /var/run/docker.sock:/var/run/docker.sock dashboard:1.0` para que un dashboard pueda “ver todos los contenedores”. Explique por qué montar el socket de Docker equivale a dar acceso de root al anfitrión, describa un ataque concreto en dos comandos y reescriba la ejecución aplicando mínimo privilegio con `--cap-drop`, `--cap-add`, `--read-only` y `--tmpfs`.

**Procedimiento.** El demonio de Docker corre como root y expone en `/var/run/docker.sock` una API para crear contenedores, montar directorios del host, ejecutar comandos, leer imágenes y secretos y cambiar la configuración de la red. Quien puede hablar con ese socket puede pedirle al demonio que ejecute cualquier cosa con sus privilegios; montarlo dentro de un contenedor no es “sólo lectura” desde el punto de vista de la API, porque aunque el archivo se monte con `:ro` el socket sigue aceptando peticiones de escritura. Es equivalente a dar root en el anfitrión, y `--privileged` lo agrava: desactiva las protecciones, da todas las capabilities, acceso a dispositivos y a otros namespaces; juntos, el socket y `--privileged` convierten al dashboard en un mecanismo de escape trivial. El ataque concreto usa el socket para crear un contenedor privilegiado que monta la raíz del host y luego entra a ella:
```
docker -H unix:///var/run/docker.sock run --rm -it --privileged \
  -v /:/host alpine sh
chroot /host sh
```
El primer comando pide al demonio del host que ejecute un contenedor con la raíz del anfitrión montada en `/host`; el segundo cambia la raíz a ese directorio y obtiene una shell con los archivos, usuarios y claves del host, con lo que puede leer `/etc/shadow`, añadir una clave SSH, modificar el cron o borrar datos. No hace falta explotar una vulnerabilidad del kernel: se usa la API legítima del demonio.

La ejecución endurecida elimina `--privileged` y el montaje del socket, ejecuta como usuario no root, elimina todas las capabilities, usa un sistema de archivos de sólo lectura con un tmpfs acotado, impide ganar privilegios y publica el puerto sólo en loopback:
```
docker run -d --name dashboard \
  --user 1000:1000 \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  -p 127.0.0.1:8080:8080 \
  dashboard:1.0
```
No se añade ninguna capability porque la app escucha en 8080; si necesitara un puerto menor que 1024 se añadiría sólo `NET_BIND_SERVICE` con `--cap-add`. El puerto se publica en loopback, detrás de un proxy con autenticación y TLS, no en todas las interfaces. Si el dashboard realmente necesita información de Docker, no se le da el socket: se usa un proxy de sólo lectura (`docker-socket-proxy`) que expone únicamente los endpoints GET necesarios, en una red privada y con allowlist de contenedores, o mejor se alimenta de métricas de cAdvisor/node-exporter. El proxy reduce la superficie, pero sigue teniendo acceso al socket y hay que tratarlo como componente privilegiado, aislado y auditado.

**Resultado.** El socket permite crear contenedores privilegiados y montar `/`: es root del host. El ataque es `docker ... run --privileged -v /:/host` seguido de `chroot /host`. Se reescribe sin socket ni `--privileged`, con usuario no root, `--cap-drop=ALL`, `--read-only`, `--tmpfs /tmp` y publicación en loopback; si hace falta información de Docker, se usa un proxy de API de sólo lectura.

## Unidad 3 · Modelo de cómputo sin servidor

### Ejercicio 3.1 — Punto de equilibrio: FaaS frente a una máquina virtual (INTERMEDIO)

**Enunciado.** Con precios hipotéticos, FaaS cobra $0.20 por millón de invocaciones más $0.0000166667 por GB·s; una VM que atiende toda la carga cuesta $70/mes. La función usa 512 MB y tarda 200 ms en promedio; se ignora la capa gratuita. Se pide (a) el costo por invocación y el número de invocaciones mensuales a partir del cual la VM es más barata, expresado también en peticiones por segundo con mes de 30 días; (b) repetir con 1 024 MB y 110 ms y decidir si conviene el cambio; (c) citar dos costos que el modelo ignora y favorecen a FaaS y uno que favorece a la VM.

**Procedimiento.**

1. Consumo de cómputo por invocación: la memoria en GB por la duración en segundos.
$$0.5\ \text{GB} \times 0.2\ \text{s} = 0.1\ \text{GB·s}$$
2. Costo por invocación, sumando la parte fija por millón y la parte variable por GB·s:
$$c_{inv} = \frac{0.20}{1\,000\,000} + 0.1 \times 0.0000166667 = 0.0000002 + 0.00000166667 = \$1.86667\times10^{-6}$$
3. Punto de equilibrio: igualar el costo variable total con el costo fijo mensual de la VM y despejar el número de invocaciones $N^*$:
$$N^* = \frac{70}{1.86667\times10^{-6}} = 37\,500\,000\ \text{invocaciones/mes}$$
4. Convertir a tasa promedio. Un mes de 30 días tiene $30 \times 86\,400 = 2\,592\,000$ s:
$$\lambda^* = \frac{37.5\times10^{6}}{2\,592\,000} = 14.47\ \text{peticiones/s}$$
5. Inciso (b): con 1 024 MB y 110 ms el consumo es $1.0 \times 0.11 = 0.11$ GB·s.
$$c_{inv} = 0.0000002 + 0.11 \times 0.0000166667 = \$2.03333\times10^{-6}$$
$$N^* = \frac{70}{2.03333\times10^{-6}} = 34\,426\,000\ \text{invocaciones/mes} \approx 13.28\ \text{req/s}$$
6. Variaciones relativas: el costo por invocación sube $2.03333/1.86667 = 1.0893$, es decir 8.9 %; el punto de equilibrio baja $34.426/37.5 = 0.918$, es decir 8.2 %. La latencia cae de 200 a 110 ms, un 45 %.

| Magnitud | 512 MB / 200 ms | 1 024 MB / 110 ms |
|---|---|---|
| GB·s por invocación | 0.1 | 0.11 |
| Costo por invocación | $1.86667×10⁻⁶ | $2.03333×10⁻⁶ |
| Costo por millón | $1.8667 | $2.0333 |
| Equilibrio mensual | 37.5 M | 34.43 M |
| Equilibrio en req/s | 14.47 | 13.28 |

7. Inciso (c): entre los costos omitidos que favorecen a FaaS están la capacidad ociosa (la VM se paga 24/7 y se dimensiona para el pico, mientras FaaS escala a cero y sólo cobra uso) y el costo operativo de parches, monitoreo, guardias, balanceador, NAT, logs y alta disponibilidad de la VM, que no están en los $70. El que favorece a la VM es el tráfico de salida, el almacenamiento y los servicios auxiliares que en FaaS se facturan aparte, sobre todo el costo por GB·s a carga constante y alta: una VM saturada diluye su costo fijo, mientras FaaS cobra cada milisegundo.

**Resultado.** (a) $1.86667×10⁻⁶ por invocación; la VM conviene a partir de 37.5 M invocaciones/mes, equivalentes a 14.47 req/s promedio. Por debajo de ese umbral FaaS es más barato; por encima, la VM de $70. (b) Con 1 GB el costo sube a $2.03333×10⁻⁶ y el equilibrio adelanta a 34.43 M (13.28 req/s); económicamente el cambio es peor porque cuesta 8.9 % más, pero se justifica si el SLO de latencia exige los 110 ms o si 512 MB provoca throttling de CPU. (c) FaaS gana en capacidad ociosa y operación; la VM gana en egress, almacenamiento y costo a carga sostenida alta. Es un equilibrio de costo, no de latencia ni de operación.

### Ejercicio 3.2 — Concurrencia y arranque en frío (INTERMEDIO)

**Enunciado.** Una función HTTP recibe 300 peticiones/s con duración promedio de 250 ms y la cuenta limita a 50 ejecuciones concurrentes. (a) Calcular las ejecuciones concurrentes necesarias, qué ocurre con el límite actual y el rendimiento máximo. (b) Si la latencia en caliente es 80 ms y un arranque en frío agrega 900 ms al 2 % de las peticiones, calcular la latencia promedio, estimar el p99 y explicar por qué el promedio engaña. (c) Proponer dos técnicas para reducir el impacto del arranque en frío y una desventaja de cada una.

**Procedimiento.**

1. Inciso (a). Por la ley de Little, el número de ejecuciones en vuelo es la tasa de llegadas por el tiempo de servicio:
$$L = \lambda W = 300\ \text{req/s} \times 0.25\ \text{s} = 75\ \text{ejecuciones concurrentes}$$
2. El límite de 50 es insuficiente. El rendimiento máximo sostenible con esa cuota es:
$$\lambda_{máx} = \frac{50}{0.25} = 200\ \text{req/s}$$
3. Las 100 peticiones/s restantes se encolan o se rechazan con 429, según el API Gateway. Si se encolan, la latencia crece sin cota porque la cola se llena; si se rechazan, se pierden solicitudes. Hay que subir el límite al menos a 75 y dejar holgura para picos y arranques en frío: 100–120 es una elección razonable, sujeta a la cuota de la cuenta.
4. Inciso (b). La latencia de una petición fría es la suma del tiempo en caliente más el arranque:
$$980\ \text{ms} = 80 + 900$$
5. Promedio ponderado por la proporción de peticiones frías y calientes:
$$L_{prom} = 0.98 \times 80 + 0.02 \times 980 = 78.4 + 19.6 = 98\ \text{ms}$$
6. El 2 % equivale a 1 de cada 50 peticiones. El percentil 99 cae dentro de ese 2 % superior, de modo que $p99 \approx 980$ ms, mientras $p50$ y $p98$ quedan en 80 ms.

| Escenario | Latencia | Comentario |
|---|---|---|
| Petición en caliente (98 %) | 80 ms | p50 y p98 |
| Petición en frío (2 %) | 980 ms | 80 + 900 de arranque |
| Promedio ponderado | 98 ms | oculta la cola |
| Percentil 99 | ≈ 980 ms | un usuario de cada 50 |

7. El promedio engaña porque 98 ms parece cercano a los 80 ms en caliente, pero mezcla dos poblaciones muy distintas y no describe la cola, que es donde se perciben los timeouts y el abandono. Para latencia se reportan p50, p95 y p99 y se mide la tasa de cold starts; el promedio sólo sirve como costo agregado.
8. Inciso (c). Dos técnicas: la concurrencia aprovisionada o instancias precalentadas mantiene ejecuciones ya inicializadas listas, con la desventaja de pagar capacidad ociosa y de que, si el pico supera lo aprovisionado, vuelven los arranques en frío. Un paquete más pequeño con inicialización perezosa (menos dependencias, runtime ligero y clientes creados fuera del handler para reutilizarlos entre invocaciones) reduce el tiempo de arranque, pero exige disciplina de código y no elimina el arranque del runtime. Una tercera opción, el keep-warm con pings periódicos, no garantiza que la instancia que atenderá la petición esté caliente, consume invocaciones y no escala con el tráfico.

**Resultado.** (a) Se necesitan 75 ejecuciones concurrentes; con 50 el máximo es 200 req/s y sobran 100 req/s, que se encolan o se rechazan. Conviene un límite de 100–120. (b) Promedio 98 ms y p99 ≈ 980 ms: el promedio oculta que 1 de cada 50 usuarios espera casi un segundo. (c) Concurrencia aprovisionada (cuesta capacidad ociosa), paquete ligero e inicialización perezosa (esfuerzo y no elimina el runtime) o keep-warm (no garantiza calidez y gasta invocaciones).

### Ejercicio 3.3 — Diseño orientado a eventos e idempotencia (AVANZADO)

**Enunciado.** Al subir una foto al bucket `fotos`, una función genera una miniatura de 200 px y registra los metadatos en una tabla. La primera versión guarda la miniatura en el mismo bucket con el prefijo `mini-`. (a) Explicar el defecto grave y su efecto en costos. (b) El servicio garantiza entrega al menos una vez: describir qué puede duplicarse y cómo hacer idempotente la función. (c) Reescribir con mínimo privilegio la política IAM `{"Effect":"Allow","Action":"s3:*","Resource":"*"}`. (d) La función construye `f"INSERT ... VALUES ('{evento['nombre']}')"`; explicar el ataque de inyección por evento y su corrección.

**Procedimiento.**

1. Inciso (a). El bucket notifica todas las subidas y la miniatura se guarda en el mismo bucket como `mini-foto.jpg`; ese objeto nuevo también genera un evento. La función procesa la miniatura, produce `mini-mini-foto.jpg` y así de forma recursiva, hasta que el proveedor detecta el bucle o se agota la concurrencia.
2. Cada iteración consume invocaciones, escrituras y almacenamiento; el bucket se llena de objetos derivados, se agotan las cuotas y la factura crece sin control. Varias fotos multiplican las cadenas y pueden provocar throttling que afecta a otros usuarios.
3. Corrección: guardar las miniaturas en un bucket distinto (`miniaturas`) o aplicar un filtro de prefijo/sufijo para que la función sólo procese `uploads/` y nunca `mini-`. El bucket separado es más robusto porque origen y destino tienen permisos y ciclos de vida distintos; el filtro es una segunda barrera, no la única.
4. Inciso (b). Con entrega al menos una vez el mismo evento puede llegar dos veces por reintento, duplicación del bus o timeout posterior a la escritura. Pueden duplicarse la miniatura, la fila de metadatos, la notificación al usuario y el cobro de invocaciones y escrituras; también puede haber carrera si dos ejecuciones comprueban "¿existe?" a la vez y ambas escriben.
5. Idempotencia por cuatro mecanismos combinados: clave de destino determinista `miniaturas/{hash(bucket, key, versionId)}.jpg`, de modo que el reintento escriba el mismo objeto con el mismo contenido; escritura condicional con `PutObject` e `If-None-Match: *` o una tabla de idempotencia con el ID del evento; en la base, `UNIQUE` sobre `foto_id` y `UPSERT` (`INSERT ... ON CONFLICT DO NOTHING/UPDATE`) en lugar de "leer y luego insertar" sin transacción; y registro del `event_id` con TTL para descartar duplicados exactos. La idempotencia debe sobrevivir a la concurrencia, no sólo a la repetición secuencial.
6. Inciso (c). La política original concede todos los permisos de S3 sobre todos los recursos, así que un compromiso de la función permite leer, borrar o hacer públicos todos los buckets de la cuenta. La versión corregida separa origen y destino y limita acciones y ARN:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::fotos/uploads/*" },
    { "Effect": "Allow", "Action": ["s3:PutObject"],
      "Resource": "arn:aws:s3:::miniaturas/*" },
    { "Effect": "Allow",
      "Action": ["dynamodb:PutItem", "dynamodb:UpdateItem"],
      "Resource": "arn:aws:dynamodb:mx-central-1:123456789012:table/fotos_meta" }
  ]
}
```

No se concede `s3:DeleteObject`, ni `s3:*`, ni `Resource: "*"`. Si hace falta leer el objeto original por versión, se limita a `s3:GetObjectVersion` sobre el prefijo. La función tampoco debe poder cambiar políticas de bucket ni ACLs.
7. Inciso (d). El nombre del archivo es dato controlado por el usuario. Al concatenarlo en SQL, un nombre como `x'); DROP TABLE fotos; --` cierra la cadena y ejecuta SQL arbitrario; también se pueden insertar subconsultas para exfiltrar datos o modificar otras filas. El evento completo (nombre, metadatos, Content-Type) es entrada no confiable aunque venga del proveedor. Corrección: consultas parametrizadas, nunca f-strings:
```python
cursor.execute(
    "INSERT INTO fotos (nombre, bucket, objeto) VALUES (%s, %s, %s)",
    (evento["nombre"], evento["bucket"], evento["key"]),
)
```
Además, validar el nombre con una allowlist de longitud, caracteres y extensión, no confiar en el Content-Type y usar un usuario de base de datos con sólo `INSERT`/`UPDATE` sobre esa tabla. El escape manual no basta: la parametrización separa datos de código.

**Resultado.** (a) La miniatura en el mismo bucket vuelve a disparar la función: recursión, objetos e invocaciones sin control; se corrige con bucket o prefijo distinto. (b) Se duplican objeto, fila, notificación y cobro; se resuelve con clave determinista, escritura condicional, `UNIQUE`/`UPSERT` y deduplicación por `event_id`. (c) IAM por acción y ARN, sin `s3:*` ni `*`. (d) El nombre del archivo inyecta SQL; se usan parámetros y validación, nunca concatenación.

### Ejercicio 3.4 — ¿Sin servidor o contenedores? (INTERMEDIO)

**Enunciado.** Para cada carga se debe recomendar FaaS, contenedores en un orquestador o una combinación, justificando con al menos dos criterios entre duración, estado, patrón de tráfico, latencia y costo. Casos: (a) webhook de pagos con 200 eventos al día en horario hábil; (b) servidor de juego multijugador con WebSocket de 40 minutos promedio; (c) transcodificación de videos de 2 horas; (d) API de catálogo con tráfico constante de 800 peticiones/s y p99 objetivo de 50 ms.

**Procedimiento.**

1. Inciso (a). Tráfico bajo y en ráfagas con horas muertas: FaaS escala a cero y no se paga capacidad ociosa. Cada evento es independiente y el estado va en la base o en el proveedor de pagos, y la duración es corta, muy por debajo del límite. Es esencial la idempotencia y la verificación de firma, pero eso aplica a cualquier opción.
2. Inciso (b). La partida vive 40 min, mantiene estado en memoria y una conexión bidireccional; FaaS no está pensado para sockets largos ni estado por sesión. Se necesita latencia baja y estable sin arranques en frío, y a carga sostenida los contenedores dedicados salen mejor que cobrar por GB·s. Se recomienda contenedores en un orquestador (por ejemplo Agones/Kubernetes), con FaaS opcional para matchmaking y login.
3. Inciso (c). La duración excede el límite típico de FaaS (15 min en Lambda), así que una sola función no puede ejecutarla. El trabajo es intensivo en CPU/GPU y memoria, y conviene un worker por trabajo con límites; el costo se controla con contenedores batch o un servicio gestionado de trabajos. FaaS puede disparar el trabajo y encolarlo, no ejecutarlo entero. Trocear el video es posible, pero añade complejidad.
4. Inciso (d). El tráfico es constante y alto, por lo que el costo por invocación de FaaS sería elevado y el escalamiento más variable. Se requiere p99 predecible y los arranques en frío y la variabilidad de FaaS atentan contra 50 ms. Instancias cálidas con autoescalado y caché/CDN salen mejor; FaaS sólo para tareas administrativas o picos impredecibles.

| Caso | Recomendación | Criterios decisivos |
|---|---|---|
| (a) Webhook, 200 eventos/día | FaaS | Tráfico en ráfagas, escala a cero, eventos sin estado, duración corta |
| (b) Juego WebSocket, 40 min | Contenedores (Agones/K8s) | Estado en memoria, socket largo, latencia estable, costo sostenido |
| (c) Video de 2 h | Contenedores batch | Excede 15 min, CPU/GPU intensivo, worker por trabajo |
| (d) Catálogo, 800 req/s, p99 50 ms | Contenedores + caché/CDN | Tráfico constante, p99 predecible, costo por invocación alto |

5. Combinaciones razonables: en (b), FaaS para autenticación y matchmaking y contenedores para el game loop; en (c), FaaS para el evento de subida y contenedores para el trabajo pesado; en (d), contenedores para la API y FaaS para procesos batch. La regla práctica: si la carga es corta, intermitente y sin estado, FaaS; si es larga, con estado, sensible a latencia o constante, contenedores; si hay ambas, se separan por función.

**Resultado.** (a) FaaS, por tráfico intermitente, ausencia de estado y duración corta. (b) Contenedores, por WebSocket, estado por sesión y necesidad de latencia estable. (c) Contenedores batch, con FaaS sólo como disparador y encolador. (d) Contenedores más caché/CDN, por tráfico constante alto y p99 de 50 ms. En los tres últimos casos la combinación con FaaS se reserva para las partes cortas y sin estado.

## Unidad 4 · Agilidad y DevOps

### Ejercicio 4.1 — Métricas DORA a partir de una bitácora (INTERMEDIO)

**Enunciado.** Bitácora de dos semanas (10 días hábiles) con 10 despliegues. Tiempos commit → producción en horas: 3, 5, 2, 26, 4, 6, 3, 8, 1, 30. Fallas: despliegue 2 (40 min de restauración), 6 (120 min) y 10 (20 min). (a) Calcular las cuatro métricas DORA; para el tiempo de entrega, media y mediana, y explicar cuál conviene reportar. (b) Las fallas con tiempos de 26 y 30 h, ¿sugieren relación? Proponer una práctica concreta. (c) Indicar la métrica más débil y una acción del pipeline para mejorarla.

**Procedimiento.**

1. Frecuencia de despliegue: 10 despliegues entre 10 días hábiles.
$$\text{DF} = \frac{10}{10} = 1\ \text{despliegue/día} = 5\ \text{por semana}$$
2. Tiempo de entrega (lead time). Suma de los diez valores: $3+5+2+26+4+6+3+8+1+30 = 88$ h.
$$\text{media} = \frac{88}{10} = 8.8\ \text{h}$$
3. Mediana: se ordenan los datos $\{1,2,3,3,4,5,6,8,26,30\}$; con 10 elementos se promedian el quinto y el sexto:
$$\text{mediana} = \frac{4+5}{2} = 4.5\ \text{h}$$
4. Tasa de fallas de cambio: 3 fallas en 10 despliegues.
$$\text{CFR} = \frac{3}{10} = 30\,\%$$
5. Tiempo de restauración (MTTR): media de los tres tiempos y mediana de $\{20,40,120\}$.
$$\text{MTTR}_{medio} = \frac{40+120+20}{3} = \frac{180}{3} = 60\ \text{min} \qquad \text{MTTR}_{mediano} = 40\ \text{min}$$

| Métrica DORA | Cálculo | Resultado |
|---|---|---|
| Frecuencia de despliegue | 10 / 10 días | 1/día (5/semana) |
| Tiempo de entrega (media) | 88 h / 10 | 8.8 h |
| Tiempo de entrega (mediana) | (4 + 5) / 2 | 4.5 h |
| Tasa de fallas de cambio | 3 / 10 | 30 % |
| MTTR (media) | 180 min / 3 | 60 min |
| MTTR (mediana) | valor central | 40 min |

6. Conviene reportar la mediana (4.5 h) porque dos valores extremos de 26 y 30 h arrastran la media a 8.8 h y no representan a la mayoría de los cambios. La media sirve para dimensionar capacidad total; la mediana y el p90 describen la experiencia típica y la cola. Lo ideal es reportar mediana y p90 (aquí 4.5 h y ~30 h), no un solo número.
7. Inciso (b). Las dos fallas ocurrieron en los despliegues de 26 y 30 h, muy por encima del resto (1–8 h). Es compatible con lotes grandes o ramas de vida larga: cuanto más tiempo pasa entre commit y despliegue, más cambios se acumulan, más difícil es aislar la causa y más costoso el rollback. También puede reflejar aprobaciones manuales o cambios que esperan una ventana; no es causalidad demostrada con 10 datos, pero sí motivo de investigación.
8. Práctica concreta: trunk-based development con integración frecuente, PR pequeños y feature flags; desplegar cada merge a producción o a staging automático y limitar el trabajo en curso. Así el tiempo de entrega baja y cada cambio es más pequeño y reversible, complementado con pruebas automáticas y un rollback probado.
9. Inciso (c). La métrica más débil es la tasa de fallas de cambio, 30 %: la frecuencia (1/día) y la mediana de entrega (4.5 h) son razonables y el MTTR (60 min de media, 40 de mediana) es aceptable, pero 3 de cada 10 cambios fallan, lejos del menos de 15 % de las organizaciones de alto desempeño. Acción: hacer que las pruebas sean una compuerta real (sin `|| true`), agregar pruebas de integración y contrato, análisis estático y de dependencias, y desplegar con canario más rollback automático ante errores. También ayuda reducir el tamaño de los cambios y usar feature flags para desacoplar despliegue de liberación.

**Resultado.** (a) 1 despliegue/día; entrega media 8.8 h y mediana 4.5 h (reportar mediana y p90); tasa de fallas 30 %; MTTR medio 60 min y mediano 40 min. (b) Los tiempos largos coinciden con las fallas, patrón de lotes grandes o ramas largas; se corrige con trunk-based, PR pequeños y feature flags. (c) La tasa de fallas es la más débil; se ataca con compuertas de prueba, integración/contrato, canario y rollback automático.

### Ejercicio 4.2 — Revisión de un pipeline de GitHub Actions (AVANZADO)

**Enunciado.** Identificar cinco problemas de seguridad o diseño en un flujo que hace `echo` del token, construye y publica `:latest`, despliega con `kubectl set image` en cualquier `push` y ejecuta `pytest || true` al final, y escribir una versión corregida.

**Procedimiento.**

1. Problema 1: `echo "Token: ${{ secrets.REGISTRY_TOKEN }}"` y `docker login -p`. El secreto queda en los logs —aunque GitHub lo enmascare, se expone a quien tenga acceso— y `-p` lo pone en la línea de comandos, visible en la lista de procesos. Un token filtrado permite publicar imágenes maliciosas. Corrección: no imprimir secretos y usar `docker/login-action` o `docker login --password-stdin`, con credenciales de vida corta u OIDC y rotación si se filtró.
2. Problema 2: las pruebas corren al final y con `|| true`. El pipeline nunca falla por pruebas, así que construye y despliega código roto, y además prueba después de publicar, cuando el artefacto ya salió. Corrección: ejecutar `pytest` sin `|| true` antes de construir, añadir lint y pruebas de integración, y hacer el job obligatorio.
3. Problema 3: tag `:latest` y despliegue con ese tag. No hay trazabilidad commit → imagen ni rollback reproducible; `kubectl set image` con el mismo tag puede no disparar un rollout y cada nodo puede ejecutar una versión distinta. Corrección: construir y publicar `api:${GITHUB_SHA}` (o tag semántico o digest) y desplegar exactamente ese artefacto.
4. Problema 4: se despliega a producción en cualquier `push`, sin entorno, aprobación ni staging. Una rama de trabajo o un PR pueden llegar a producción, no hay prueba previa ni control de concurrencia, y varios pushes simultáneos pueden pisarse. Corrección: limitar a `main`, separar jobs con `needs`, usar `environment: production` con revisores y `concurrency`, y desplegar primero a staging.
5. Problema 5: no hay configuración de `kubectl` ni permisos mínimos; el runner no tiene kubeconfig. El paso falla o, si hay un kubeconfig global, usa un contexto o credenciales incorrectas con permisos excesivos, y el `GITHUB_TOKEN` por defecto puede tener más permisos de los necesarios. Corrección: inyectar un kubeconfig o credencial de vida corta desde secrets u OIDC, declarar `permissions` mínimos, fijar namespace y verificar el rollout.
6. Otros hallazgos: acciones sin fijar a un SHA (riesgo de cadena de suministro), falta de escaneo de imagen y SBOM, ausencia de `timeout-minutes`, de caché y de `docker buildx`, y checkout de todo el historial.

Versión corregida, condensada:

```yaml
name: ci-cd
on:
  push:
    branches: [main]
permissions:
  contents: read
  packages: write
concurrency:
  group: prod-${{ github.ref }}
  cancel-in-progress: false
env:
  IMAGE: registro.mx/api
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12', cache: pip }
      - run: pip install -r requirements-dev.txt
      - run: ruff check .
      - run: pytest -q
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with:
          registry: registro.mx
          username: ci
          password: ${{ secrets.REGISTRY_TOKEN }}
      - run: docker build -t "$IMAGE:${GITHUB_SHA}" .
      - run: docker push "$IMAGE:${GITHUB_SHA}"
      - uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: ${{ env.IMAGE }}:${{ github.sha }}
          exit-code: '1'
          severity: 'HIGH,CRITICAL'
  deploy:
    needs: build
    if: github.ref == 'refs/heads/main'
    environment: production
    runs-on: ubuntu-latest
    steps:
      - run: echo "$KUBECONFIG_B64" | base64 -d > "$RUNNER_TEMP/kubeconfig"
        env:
          KUBECONFIG_B64: ${{ secrets.KUBECONFIG_B64 }}
      - run: kubectl set image deploy/api api="$IMAGE:${GITHUB_SHA}" -n prod
        env:
          KUBECONFIG: ${{ runner.temp }}/kubeconfig
      - run: kubectl rollout status deploy/api -n prod --timeout=120s
        env:
          KUBECONFIG: ${{ runner.temp }}/kubeconfig
```

7. En un entorno real se fijan las acciones a un SHA completo, se usa OIDC hacia el proveedor de nube en lugar de un kubeconfig de vida larga y se agrega un job de staging con smoke tests antes de producción. La idea central: probar antes de construir, construir una vez, desplegar el mismo artefacto inmutable y exigir una compuerta humana para producción.

**Resultado.** Los cinco problemas son: secreto en logs y CLI, pruebas tardías con `|| true`, `:latest` sin trazabilidad, despliegue a producción desde cualquier push sin entorno ni staging, y falta de kubeconfig y permisos mínimos. La versión corregida separa `test`, `build` y `deploy` con `needs`, usa el SHA como tag, login seguro, escaneo con Trivy y `rollout status` verificado.

### Ejercicio 4.3 — Ruta crítica de un pipeline (INTERMEDIO)

**Enunciado.** Etapas y duración en minutos: checkout (0.5); lint (1, tras checkout); pruebas unitarias (6, tras checkout); construir imagen (4, tras checkout); pruebas de integración (8, tras construir imagen); escaneo de seguridad (3, tras construir imagen); publicar imagen (1, tras lint, unitarias, integración y escaneo); desplegar a staging (2); smoke tests (2). (a) Calcular la duración secuencial y con máximo paralelismo e identificar la ruta crítica. (b) ¿Qué etapa conviene optimizar primero? ¿Reducir las unitarias a la mitad acorta el pipeline?

**Procedimiento.**

1. Duración secuencial: suma de todas las etapas.
$$0.5 + 1 + 6 + 4 + 8 + 3 + 1 + 2 + 2 = 27.5\ \text{min}$$
2. Con paralelismo, tras checkout se ejecutan lint, unitarias y build a la vez. Build tarda 4 min; al terminar, integración (8) y escaneo (3) corren en paralelo. Publicar espera a lint, unitarias, integración y escaneo; el camino más largo hasta ahí es build + integración $= 4 + 8 = 12$ min, porque las unitarias terminan a los 6 min y lint a los 1.5.
3. Se calculan inicio, fin y holgura de cada etapa respecto de la ruta crítica de 17.5 min:

| Etapa | Duración | Inicio | Fin | Holgura |
|---|---|---|---|---|
| checkout | 0.5 | 0.0 | 0.5 | 0 |
| lint | 1.0 | 0.5 | 1.5 | 10.5 |
| pruebas unitarias | 6.0 | 0.5 | 6.5 | 6.0 |
| construir imagen | 4.0 | 0.5 | 4.5 | 0 |
| integración | 8.0 | 4.5 | 12.5 | 0 |
| escaneo | 3.0 | 4.5 | 7.5 | 5.0 |
| publicar | 1.0 | 12.5 | 13.5 | 0 |
| staging | 2.0 | 13.5 | 15.5 | 0 |
| smoke tests | 2.0 | 15.5 | 17.5 | 0 |

4. La duración con máximo paralelismo es 17.5 min y la ruta crítica es checkout → construir imagen → integración → publicar → staging → smoke tests:
$$0.5 + 4 + 8 + 1 + 2 + 2 = 17.5\ \text{min}$$
El escaneo tiene 5 min de holgura; lint y unitarias tienen aún más.
5. Inciso (b). Conviene optimizar integración (8 min): está en la ruta crítica y es la de mayor duración. Se puede dividir en suites paralelas, usar contenedores o testcontainers con caché, reutilizar una base de datos efímera o ejecutar sólo las pruebas afectadas. Optimizar lint o escaneo no acorta el total porque tienen holgura.
6. Reducir las unitarias de 6 a 3 min no acorta el pipeline: siguen terminando a los 3.5 min, antes de que integración termine a los 12.5. La ruta crítica no cambia. Sólo cuando integración baje por debajo de ~6 min las unitarias pasarían a ser el camino limitante, y entonces sí valdría optimizarlas. Se optimiza la ruta crítica, no la etapa que parece "grande" por intuición.

**Resultado.** (a) Secuencial 27.5 min; paralelo 17.5 min; ruta crítica checkout → construir imagen → integración → publicar → staging → smoke tests. (b) Optimizar integración (8 min); reducir las unitarias a 3 min no cambia nada porque tienen 6 min de holgura y sólo serían limitantes si integración bajara de ~6 min.

### Ejercicio 4.4 — Idempotencia en gestión de configuración (INTERMEDIO)

**Enunciado.** Un playbook ejecuta la tarea `shell: echo "vm.max_map_count=262144" >> /etc/sysctl.conf`. (a) ¿Qué ocurre si se ejecuta 10 veces? Definir idempotencia y explicar por qué es esencial en IaC. (b) Reescribir la tarea de forma idempotente. (c) Grubor (Cap. 8) describe la dependencia circular del primer despliegue: el servidor de CI que despliega la infraestructura se ejecuta en esa misma infraestructura. Explicar el problema y una forma de resolverlo.

**Procedimiento.**

1. Inciso (a). El módulo `shell` ejecuta el comando siempre y Ansible lo reporta como `changed` en cada corrida. El operador `>>` agrega, no reemplaza: tras 10 ejecuciones hay 10 líneas idénticas en `/etc/sysctl.conf`. El archivo crece, se vuelve ilegible y, si alguna vez se cambia el valor, quedan entradas contradictorias cuyo efecto depende del orden.
2. Además, el comando sólo escribe el archivo y no aplica el valor en el kernel actual; haría falta `sysctl -p` o `sysctl -w`, así que el sistema puede seguir con el valor viejo hasta el próximo arranque.
3. Idempotencia: ejecutar la misma operación una o $n$ veces produce el mismo estado final y no genera efectos adicionales. Es esencial en IaC porque los playbooks se reejecutan para convergencia, corrección de deriva, recuperación y CI/CD; sin idempotencia cada corrida acumula cambios, el estado se vuelve impredecible y no se puede automatizar con seguridad. Un playbook idempotente puede ejecutarse en cualquier momento y sólo cambia lo que esté mal.
4. Inciso (b). La tarea corregida usa el módulo `sysctl`, que comprueba el valor, escribe una sola entrada en el archivo indicado y recarga si es necesario; en la segunda corrida reporta `ok`, no `changed`:

```yaml
- name: Ajustar vm.max_map_count para la BD
  ansible.posix.sysctl:
    name: vm.max_map_count
    value: "262144"
    state: present
    sysctl_set: true
    reload: true
    sysctl_file: /etc/sysctl.d/99-db.conf
  become: true
```

5. Alternativa sin la colección: `ansible.builtin.lineinfile` con `regexp: '^vm\.max_map_count'`, `line: 'vm.max_map_count=262144'` y `create: true`, seguido de `command: sysctl -p` con `changed_when: false` o un handler. La variante `sysctl` es preferible porque maneja archivo y runtime en una sola tarea.
6. Inciso (c). El problema es un huevo y la gallina: el servidor de CI/CD que aplica Terraform/Ansible y despliega la infraestructura vive dentro de esa misma infraestructura. Si aún no existe, no hay CI que la cree; si se cae, no hay CI que la repare. Es un punto único de falla y un bloqueo del primer arranque.
7. Soluciones: un bootstrap separado que cree a mano o con una ejecución local de Terraform una capa mínima de arranque (red, cuentas, estado remoto y un runner/CI fuera del entorno objetivo), que se toca poco y no depende de la aplicación; un CI alojado fuera de la infraestructura (GitHub Actions, GitLab.com o un runner en otra cuenta o región) para que no muera con el clúster que administra; y dividir la pila en dos estados, bootstrap (CI, IAM, estado, red) y app (servicios, base, balanceador), donde el primero se aplica una vez con credenciales de emergencia y el segundo ya lo automatiza el CI. La clave es romper el ciclo con una dependencia externa y documentar el procedimiento de recuperación: cómo se despliega si el CI no existe.

**Resultado.** (a) Diez líneas duplicadas, archivo creciente, `changed` en cada corrida y valor no aplicado en runtime; idempotencia significa el mismo estado tras $n$ ejecuciones y es esencial para reejecutar y converger. (b) `ansible.posix.sysctl` con `state: present`, `sysctl_set` y `reload` (o `lineinfile` más `sysctl -p`). (c) El CI no puede crear la infraestructura de la que depende; se resuelve con bootstrap y CI externos y con estados separados.

### Ejercicio 4.5 — Pronóstico ágil y ley de Little en Kanban (BÁSICO)

**Enunciado.** (a) Las velocidades de los últimos cuatro sprints fueron 21, 34, 18 y 27 puntos, y quedan 160 puntos en el backlog: dar un pronóstico como rango y explicar por qué un solo número es engañoso. (b) Un tablero Kanban tiene un WIP promedio de 12 tarjetas y un rendimiento de 3 tarjetas/día: calcular el tiempo de ciclo promedio y el límite de WIP necesario para bajarlo a 2 días con el mismo rendimiento.

**Procedimiento.**

1. Inciso (a). Velocidad media de los cuatro sprints:
$$\bar{v} = \frac{21 + 34 + 18 + 27}{4} = \frac{100}{4} = 25\ \text{puntos/sprint}$$
2. Pronóstico puntual con la media:
$$\frac{160}{25} = 6.4\ \text{sprints}$$
3. Rango con las velocidades extremas observadas: con la máxima se obtiene el mínimo de sprints y con la mínima el máximo.
$$\frac{160}{34} = 4.7\ \text{sprints} \qquad \frac{160}{18} = 8.9\ \text{sprints}$$
4. Un pronóstico razonable es entre 5 y 9 sprints, con estimación central de 6–7. La mediana de velocidad es 24 (promedio de 21 y 27), que daría $160/24 = 6.7$, es decir 7 sprints.
5. Un solo número engaña porque la muestra es pequeña (4 sprints), la velocidad varía aproximadamente ±32 % y el backlog puede cambiar de alcance. Un "6.4 sprints" transmite una precisión que no existe y se convierte en un compromiso difícil de cumplir. Conviene comunicar un rango con supuestos ("5–9 sprints si el alcance y el equipo se mantienen"), actualizarlo cada sprint y usar percentiles o Monte Carlo si se necesita confianza explícita.
6. Inciso (b). La ley de Little establece $L = \lambda W$, es decir, WIP = rendimiento × tiempo de ciclo. Con WIP 12 y rendimiento 3/día:
$$W = \frac{L}{\lambda} = \frac{12}{3} = 4\ \text{días}$$
7. Para bajar el tiempo de ciclo a 2 días con el mismo rendimiento se despeja el WIP:
$$L = \lambda \times W = 3 \times 2 = 6\ \text{tarjetas}$$
8. Hay que limitar el WIP a 6, o menos si se quiere margen para la variabilidad. Reducir el WIP no crea capacidad por sí solo: puede destapar cuellos de botella y aumentar el tiempo de espera si el rendimiento no se sostiene. La ley supone un sistema estable, así que hay que medir después del cambio y ajustar.

| Magnitud | Valor |
|---|---|
| Velocidad media | 25 puntos/sprint |
| Pronóstico puntual (160/25) | 6.4 sprints |
| Rango con 34 y 18 | 4.7 a 8.9 sprints |
| Rango comunicado | 5–9 sprints (central 6–7) |
| Tiempo de ciclo actual (12/3) | 4 días |
| WIP para 2 días (3×2) | 6 tarjetas |

**Resultado.** (a) Velocidad media 25 puntos/sprint; el pronóstico es de 5 a 9 sprints, con estimación central de 6–7 y 7 si se usa la mediana. Un solo número ignora la variabilidad y el tamaño pequeño de la muestra. (b) El tiempo de ciclo actual es $12/3 = 4$ días; para bajarlo a 2 días con 3 tarjetas/día se necesita un límite de WIP de 6 tarjetas.

## Unidad 5 · Desarrollo para móviles

### Ejercicio 5.1 — El event loop de Dart (AVANZADO)

**Enunciado.** Se analiza un programa Dart que imprime `A`, registra `Future(() => print('B'))`, encola `scheduleMicrotask(() => print('C'))`, encadena `Future.value().then((_) => print('D'))`, hace `await Future.delayed(Duration.zero)` y por último imprime `E`. Hay que predecir la salida exacta y justificar el orden en términos de la cola de microtareas y la cola de eventos.

```dart
void main() async {
  print('A');
  Future(() => print('B'));
  scheduleMicrotask(() => print('C'));
  Future.value().then((_) => print('D'));
  await Future.delayed(Duration.zero);
  print('E');
}
```

**Procedimiento.**

1. `print('A')` es la primera instrucción de `main` y se ejecuta de forma síncrona: la salida empieza con `A`.
2. Se registran tres callbacks sin ejecutarlos todavía: `Future(() => print('B'))` programa un evento en la cola de eventos; `scheduleMicrotask(C)` encola una microtarea; `Future.value().then(D)` encola otra microtarea, porque el future ya está completo y su `.then` no espera a ningún evento.
3. Al llegar a `await Future.delayed(Duration.zero)`, `main` se suspende y se crea un temporizador de duración cero, que también es un evento. El control vuelve al event loop.
4. El event loop vacía primero la cola de microtareas. Se ejecuta `C` y luego `D`; `C` va antes porque se encoló primero. La salida es `A, C, D`.
5. Solo cuando la cola de microtareas está vacía se pasa a la cola de eventos. El callback `B` se programó antes que el temporizador de `Future.delayed`, así que se ejecuta `B`.
6. Al vencer el temporizador, el future de `Future.delayed` se completa y la continuación del `await` se encola como microtarea. El event loop la ejecuta antes de cualquier otro evento y se imprime `E`.

La regla que explica todo el ejercicio es que las microtareas se ejecutan antes que el siguiente evento, y que un `await` no bloquea el hilo: suspende la función y su continuación se reanuda como microtarea cuando el future se completa. `Future(() => ...)` y `Future.delayed(...)` usan la cola de eventos; `scheduleMicrotask` y los `.then` sobre futures ya completos usan la cola de microtareas.

| Elemento | Cola | Orden de ejecución |
|---|---|---|
| `print('A')` | Síncrono | 1.º |
| `scheduleMicrotask(C)` | Microtareas | 2.º |
| `Future.value().then(D)` | Microtareas | 3.º |
| `Future(() => print('B'))` | Eventos | 4.º |
| Temporizador de `Future.delayed` y continuación de `await` | Eventos → microtareas | 5.º |

**Resultado.** La salida es `A, C, D, B, E`. Primero corre lo síncrono; después se vacía la cola de microtareas con `C` y `D`; luego se atiende el evento `B`; finalmente el temporizador completa el `await` y `E` corre como microtarea.

### Ejercicio 5.2 — Bloqueo del hilo principal en Android (INTERMEDIO)

**Enunciado.** Un botón ejecuta `URL("https://api.biblio.mx/libros/").readText()` y después asigna el adaptador con el JSON parseado, todo dentro de `setOnClickListener`. Se pide: (a) qué ocurre al pulsar con un `targetSdk` moderno y qué pasaría si se desactiva la protección y la red tarda 8 s; (b) reescribir con corrutinas dentro de un ViewModel, actualizando la UI en el hilo principal y manejando errores de red; (c) qué sucede al rotar la pantalla con la versión original y con la del inciso (b).

**Procedimiento.**

1. En Android moderno, una operación de red en el hilo principal lanza `NetworkOnMainThreadException`. La app no se congela: falla con una excepción en el hilo de UI y, si no se captura, se cierra. La protección existe porque la red puede tardar cientos de milisegundos o segundos y el hilo de UI debe dibujar y atender eventos.
2. Si se desactiva la protección (por ejemplo con `StrictMode` permisivo o capturando la excepción) y la red tarda 8 s, el hilo principal queda bloqueado esos 8 s. Al superar unos 5 s sin procesar la entrada, el sistema muestra el diálogo ANR (“Application Not Responding”): la app deja de responder, no se puede tocar y el usuario puede cerrarla; además se pierden frames. `readText()` tampoco tiene timeout ni manejo de errores, así que una red lenta o caída empeora el problema.
3. La corrección usa un `ViewModel` que conserva el estado y expone un `StateFlow` con tres estados: `Cargando`, `Listo` y `Error`. La función `cargar()` lanza una corrutina en `viewModelScope` y ejecuta la red con `withContext(Dispatchers.IO)`; al volver, la corrutina continúa en el hilo principal y publica el resultado.
4. El manejo de errores captura `CancellationException` y la relanza (no se debe tragar la cancelación), `IOException` para problemas de red y `HttpException` para respuestas del servidor, cada uno con un mensaje distinto.
5. En la Activity o Fragment se recolecta el estado con `repeatOnLifecycle(Lifecycle.State.STARTED)` y se actualiza la UI solo en `Main`: mostrar progreso, asignar el adaptador o mostrar un `Toast`. El repositorio debe configurar timeouts de conexión y lectura, reintentos solo para errores transitorios y cancelación cooperativa.
6. Al rotar, la Activity se destruye y se recrea. En la versión original, si la petición se lanzó con `lifecycleScope` la corrutina se cancela y la respuesta se pierde; si se lanzó en un hilo sin ciclo de vida, el callback conserva una referencia a la Activity vieja (fuga de memoria) e intenta actualizar una vista que ya no existe. La lista y el estado se pierden y, en el mejor caso, se vuelve a pedir todo.

| Aspecto | Versión original | Versión con ViewModel |
|---|---|---|
| Hilo de red | Hilo principal (excepción o ANR) | `Dispatchers.IO` |
| Estado tras rotar | Se pierde o se duplica la llamada | Sobrevive en el ViewModel |
| Referencia a la Activity | Fuga si el callback la retiene | `StateFlow` recolectado con el ciclo de vida |
| Errores | Sin timeout ni captura | `IOException`/`HttpException` con estado de error |

7. Con el ViewModel, este sobrevive a los cambios de configuración: `viewModelScope` sigue vivo y la petición continúa; la nueva Activity recolecta el mismo `StateFlow` y recibe el estado actual (cargando o listo), sin duplicar la llamada ni perder el resultado. Si el proceso muere en segundo plano, el ViewModel también muere; para eso se usa `SavedStateHandle` o `WorkManager` si la operación debe sobrevivir.

**Resultado.** (a) `NetworkOnMainThreadException` (cierre de la app); si se desactiva la protección y la red tarda 8 s, ANR a los ~5 s. (b) `ViewModel` + `viewModelScope` + `withContext(Dispatchers.IO)` + `StateFlow`, con `try/catch` de `IOException` y `HttpException` y la UI actualizada en `Main`. (c) La versión original cancela o pierde la petición, o fuga la Activity; el ViewModel sobrevive y conserva el estado.

### Ejercicio 5.3 — Reintentos con retroceso exponencial (INTERMEDIO)

**Enunciado.** Una app reintenta una petición fallida hasta 5 veces con retroceso exponencial: espera $\min(c, b \times 2^k)$ antes del reintento $k$ ($k = 0, \dots, 4$), con $b = 200$ ms y $c = 5$ s. (a) Calcule la espera total en el peor caso y repita con $c = 1$ s. (b) Con full jitter, cada espera es uniforme en $[0, \min(c, b \times 2^k)]$; calcule la espera total esperada con $c = 5$ s y explique qué problema del servidor evita el jitter cuando 10 000 apps fallan al mismo tiempo. (c) Indique qué peticiones no deben reintentarse automáticamente y relacione la respuesta con la idempotencia de los métodos HTTP.

**Procedimiento.**

1. Se calcula la espera de cada reintento sin jitter: $200 \times 1 = 200$ ms, $200 \times 2 = 400$ ms, $200 \times 4 = 800$ ms, $200 \times 8 = 1\,600$ ms y $200 \times 16 = 3\,200$ ms.
2. Con $c = 5$ s el tope no se alcanza, porque la mayor espera es 3.2 s; la suma es $200 + 400 + 800 + 1\,600 + 3\,200 = 6\,200$ ms.
3. Con $c = 1$ s los dos últimos reintentos se recortan a 1 s: $200 + 400 + 800 + 1\,000 + 1\,000 = 3\,400$ ms. El tope protege contra esperas demasiado largas cuando crecen el número de reintentos o el factor.
4. Con full jitter, la espera esperada de una uniforme en $[0, M]$ es $M/2$. Por tanto $E[\text{espera}] = 100 + 200 + 400 + 800 + 1\,600 = 3\,100$ ms.
5. El jitter evita el “thundering herd”: si 10 000 apps fallan al mismo tiempo y todas esperan exactamente 200 ms, 400 ms, etc., reintentan sincronizadas y golpean el servidor en oleadas, que pueden volver a saturarlo y provocar otra ronda de fallas (tormenta de reintentos). Al repartir cada espera en un intervalo, los reintentos se distribuyen en el tiempo, el pico se suaviza y el servidor tiene oportunidad de recuperarse. También decorrelaciona clientes que comparten un evento, como una caída de red o un despliegue.
6. No deben reintentarse los errores 4xx del cliente que no son transitorios: 400, 401, 403, 404, 409 y 422; reintentar no cambia el resultado y puede generar bloqueos o cargos. Tampoco las operaciones no idempotentes como un `POST` que crea un recurso o un pago, salvo que exista una clave de idempotencia y el servidor la respete: si el timeout ocurrió después de que el servidor procesó, el reintento puede duplicar el cobro. Lo mismo aplica a transferencias, reservas y envíos de correo.
7. Sí se reintentan los errores transitorios: 408, 429 (respetando `Retry-After`), 500, 502, 503, 504, timeouts y cortes de conexión. Por HTTP, `GET`, `HEAD`, `PUT` y `DELETE` son idempotentes por definición; `POST` no, y `PATCH` no necesariamente. Aun en métodos idempotentes, el reintento debe tener límite, backoff y jitter.

| $k$ | $\min(c, 200\,\text{ms} \times 2^k)$ | Total con $c = 5$ s | Total con $c = 1$ s |
|---|---|---|---|
| 0 | 200 ms | 200 ms | 200 ms |
| 1 | 400 ms | 400 ms | 400 ms |
| 2 | 800 ms | 800 ms | 800 ms |
| 3 | 1 600 ms | 1 600 ms | 1 000 ms |
| 4 | 3 200 ms | 3 200 ms | 1 000 ms |
| — | Suma | 6 200 ms = 6.2 s | 3 400 ms = 3.4 s |

**Resultado.** (a) 6.2 s con $c = 5$ s; 3.4 s con $c = 1$ s. (b) Espera total esperada de 3.1 s; el jitter evita que miles de clientes reintenten sincronizados y saturen al servidor. (c) No reintentar 4xx no transitorios ni operaciones no idempotentes (`POST`, pagos) sin clave de idempotencia; sí reintentar 5xx, timeouts y 429.

### Ejercicio 5.4 — Caché HTTP y consumo de datos (INTERMEDIO)

**Enunciado.** El catálogo `GET /libros/` pesa 400 KB. Un usuario abre la app 20 veces al día y el catálogo cambia 2 veces al día. El servidor soporta `ETag`: si el cliente envía `If-None-Match` y no hubo cambios, responde `304 Not Modified` con ~0.5 KB. (a) Calcule el consumo diario con y sin `ETag` en el peor caso. (b) Diseñe la estrategia sin conexión: qué se guarda localmente, qué ve el usuario sin red y cómo se resuelve el conflicto si solicita un préstamo sin conexión.

**Procedimiento.**

1. Sin `ETag`, cada apertura descarga el catálogo completo: $20 \times 400\ \text{KB} = 8\,000\ \text{KB} = 8$ MB/día.
2. Con `ETag`, el cliente guarda el catálogo y su validador. Si no cambió, manda `If-None-Match` y recibe 304 (0.5 KB); si cambió, recibe 200 con 400 KB. Con 2 cambios al día y caché ya existente al inicio: $2 \times 400 + 18 \times 0.5 = 800 + 9 = 809$ KB/día ≈ 0.81 MB.
3. Si además la primera apertura del día es en frío (sin caché), se agrega una descarga completa: $3 \times 400 + 17 \times 0.5 = 1\,200 + 8.5 = 1\,208.5$ KB ≈ 1.21 MB, que es el peor caso.
4. El ahorro es de ~85–90 %: de 8 MB a 0.8–1.2 MB diarios, es decir, unos 24–36 MB al mes. El 304 no elimina la petición: ahorra bytes, no ida y vuelta. Para reducir también la latencia se puede usar `Cache-Control: max-age` corto y revalidar en segundo plano; el `ETag` es la red de seguridad para no mostrar datos viejos.
5. Para el modo sin conexión se guarda localmente el catálogo en una base local (Room/SQLite en Android, Hive/Isar en Flutter) con el JSON normalizado, las imágenes en caché de archivos, el `ETag`/`Last-Modified`, la fecha de última actualización y un outbox de operaciones pendientes (solicitudes de préstamo). Se cifra si contiene datos personales y se borra al cerrar sesión.
6. Sin red, el usuario ve la última copia disponible con un aviso “sin conexión · actualizado hace X” y puede buscar y filtrar localmente. Las acciones que requieren red se pueden iniciar, pero quedan marcadas como pendientes de sincronizar; no se finge que ya se completaron.
7. Para el conflicto del préstamo, el servidor es la autoridad. La app encola la solicitud con una clave de idempotencia y la envía al recuperar red. El servidor valida disponibilidad, límite de préstamos y vigencia; si el libro ya fue prestado, responde 409 y la app muestra “no disponible, actualiza el catálogo” y refresca. No se usa “last write wins” para el inventario: el préstamo no es un dato editable, es una transición de estado que debe confirmar el servidor. Si la solicitud se reintenta, la clave de idempotencia evita duplicados, y `WorkManager` (Android) o un isolate/worker (Flutter) se encargan del reintento con backoff.

| Escenario | Descargas completas | Respuestas 304 | Consumo diario |
|---|---|---|---|
| Sin `ETag` | 20 | 0 | 8 MB |
| Con `ETag`, caché caliente | 2 | 18 | 0.809 MB |
| Con `ETag`, primera apertura en frío (peor caso) | 3 | 17 | 1.209 MB |

**Resultado.** (a) Sin `ETag`, 8 MB/día; con `ETag`, 0.809 MB/día y 1.209 MB si la primera apertura es en frío: ahorro de ~85–90 %. (b) Guardar catálogo, imágenes, `ETag` y outbox; mostrar la copia local con aviso de antigüedad; el préstamo se encola con clave de idempotencia y el servidor resuelve el conflicto con 409, sin last-write-wins.

### Ejercicio 5.5 — Secretos en aplicaciones móviles (BÁSICO)

**Enunciado.** Un equipo embebe su llave de una API de pago en `const apiKey = "sk_live_..."` dentro de una app Flutter, “ofuscada” con `--obfuscate`. Explique por qué la llave puede extraerse y proponga una arquitectura correcta.

**Procedimiento.**

1. El binario de la app se ejecuta en un dispositivo que el atacante controla. `--obfuscate` renombra símbolos y dificulta la ingeniería inversa, pero no cifra las cadenas: la llave sigue siendo un literal en el snapshot AOT de Dart (`libapp.so`) o en los recursos.
2. Herramientas como `strings`, `blutter`, Ghidra o Frida pueden localizarla; también se puede volcar la memoria en ejecución, interceptar el tráfico si no hay pinning, o extraerla del APK/IPA. La ofuscación solo eleva el esfuerzo, no cambia el hecho de que todo lo que llega al cliente es público.
3. Una llave `sk_live_` es especialmente grave: permite cobrar, reembolsar o leer datos de la cuenta. Debe rotarse de inmediato si estuvo publicada.
4. La arquitectura correcta nunca incluye la llave secreta en la app. La app habla con un backend for frontend propio; el backend guarda la llave en un gestor de secretos (AWS Secrets Manager, Vault, Secret Manager) y llama al proveedor de pagos. La app solo recibe tokens de corta duración.
5. Para cobrar en el cliente se usa la llave publicable (`pk_`) y el SDK de tokenización; el secreto nunca sale del servidor. El backend confirma el pago con webhooks firmados.
6. La autenticación de usuario se hace con OAuth 2.0/OIDC + PKCE y tokens de acceso de vida corta, almacenados en Keychain (iOS) o Keystore (Android), no en `SharedPreferences` en claro.
7. Como defensa en profundidad se usa HTTPS obligatorio y certificate pinning, atestación de app (Play Integrity/App Attest), límites de tasa y detección de abuso. No sustituyen al backend, solo dificultan el ataque. Las llaves deben tener alcance limitado, rotación periódica, auditoría y revocación, separando entornos de prueba y producción.

| Qué puede vivir en el cliente | Qué debe vivir en el servidor |
|---|---|
| Clave publicable `pk_` | Llave secreta `sk_live_` |
| Token de sesión efímero | Credenciales del proveedor de pagos |
| Identificador de la app | Lógica de cobro, reembolso y firma de webhooks |

**Resultado.** `--obfuscate` no cifra cadenas: la llave está en el binario o en memoria y se extrae con `strings`, Frida y herramientas similares. La solución es un backend que guarde la llave en un gestor de secretos, use el SDK de tokenización con clave publicable, tokens cortos y atestación, y rote la llave filtrada. La regla mental: si el secreto debe estar en el dispositivo, ya no es un secreto.

## Problemas integradores

### Ejercicio 6.1 — Monitoreo de invernaderos de extremo a extremo (AVANZADO)

**Enunciado.** Una cooperativa tiene 40 invernaderos con 25 sensores cada uno (temperatura y humedad, una lectura cada 30 s). Requiere: (1) alerta en el celular del encargado en menos de 60 s si la temperatura pasa de 35 °C; (2) históricos de 2 años; (3) una app Flutter con gráficas; (4) presupuesto bajo y un equipo de 3 personas sin experiencia en operación de servidores. Se pide: (a) arquitectura y justificación de qué va en FaaS, contenedores y servicios administrados; (b) mensajes por segundo y volumen anual con 150 bytes por mensaje; (c) pipeline de CI/CD y despliegue sin interrupción de la API; (d) dos riesgos principales y su mitigación.

**Procedimiento.**

**(a) Arquitectura.** La restricción decisiva no es el volumen, que es bajo, sino el equipo: 3 personas sin operación de servidores. Por eso se maximizan servicios administrados y FaaS, y se evita mantener un clúster propio.

| Capa | Componente | Modelo | Justificación |
|---|---|---|---|
| Sensores y gateway | LoRaWAN/NB-IoT + gateway con buffer local | Borde | Los invernaderos pueden tener conectividad intermitente; el gateway almacena y reenvía. No se administra un servidor en campo. |
| Ingreso | AWS IoT Core (o MQTT equivalente) | PaaS administrado | Autenticación por dispositivo, ingesta MQTT y reglas; el proveedor cubre escalamiento y disponibilidad. |
| Validación y alerta | Lambda por evento + SNS | FaaS | Es event-driven y de corta duración, con picos y horas muertas; escala a cero y la alerta se dispara en segundos. |
| Histórico | Timestream (o InfluxDB gestionado) + S3 | Servicio administrado | Series temporales con retención de 2 años, consultas por rango y bajo costo; S3 guarda el crudo para reprocesar. |
| API de la app | API Gateway + Lambda; alternativa: contenedor pequeño | FaaS o contenedores | El tráfico es bajo y en ráfagas; FaaS evita operación. Si las gráficas exigen consultas pesadas o constantes, un contenedor con autoescalado da mejor p99. |
| App | Flutter + Cognito + gráficas | Cliente | Una sola base de código para Android/iOS, autenticación administrada y gráficas con datos agregados por la API. |
| Observabilidad | CloudWatch + alarmas, X-Ray | Servicio administrado | Sin servidores que mantener; alarmas de ingestión, errores, latencia y sensores silenciosos. |

Por qué no todo contenedores: un clúster de Kubernetes para 33 msg/s y una app con pocos usuarios sería desproporcionado para 3 personas, pues habría que operar el plano de control, actualizaciones, monitoreo y respaldos. Por qué no todo FaaS: el histórico y la autenticación se resuelven mejor con servicios administrados; además, si las gráficas requieren consultas pesadas, un contenedor con caché puede dar mejor p99. La combinación recomendada es FaaS para el evento y la alerta, administrado para datos e identidad, y contenedores solo si la API lo necesita.

**(b) Estimación.** Los sensores totales son $40 \times 25 = 1\,000$. Cada uno envía una lectura cada 30 s, así que la tasa de llegada es $\lambda = 1\,000 / 30\ \text{s} = 33.33$ mensajes/s. Al día: $33.33 \times 86\,400 = 2\,880\,000$ mensajes. Con 150 B por mensaje: $2\,880\,000 \times 150 = 432\,000\,000$ B/día = 432 MB/día. En un año: $432 \times 365 = 157\,680$ MB ≈ 157.68 GB/año ≈ 0.158 TB/año; para 2 años, 315.36 GB. Es un volumen pequeño: el costo dominante no será el almacenamiento, sino las invocaciones, la retención de series temporales y el tráfico de la app. Un margen de protocolo de 20 % no cambia el orden de magnitud.

**(c) Pipeline de CI/CD.** El objetivo es probar antes de construir, construir una vez y desplegar el mismo artefacto inmutable:

1. CI en cada push/PR: lint y pruebas del backend (`pytest`), `flutter analyze` y `flutter test`, análisis de dependencias y SAST. Si falla, no se construye.
2. Build inmutable: empaquetar la Lambda (o imagen) con la versión del commit; construir el AAB/IPA de Flutter, firmar con secretos del CI y publicar en el registro o en Play Console internal testing.
3. Infraestructura como código: Terraform/CDK para IoT Core, Lambda, Timestream, API Gateway, alarmas y permisos; aplicar primero a staging y revisar el plan.
4. Despliegue a staging y smoke tests: publicar una versión/alias, enviar una lectura de prueba, verificar que la alerta llega y que la API responde; pruebas de integración con datos sintéticos.
5. Producción con canario/linear: para Lambda, publicar una versión nueva y usar un alias con pesos (10 % → 50 % → 100 %) o canary en API Gateway; para contenedores, rolling update con readiness. Monitorear errores, latencia y tasa de alertas, con rollback automático si se rompe un umbral y migraciones de base compatibles hacia atrás.
6. App móvil: primero internal testing/TestFlight, luego despliegue gradual por porcentaje; la app debe tolerar versiones viejas de la API mediante versionado o campos opcionales.

Nunca se hace un big bang ni se cambia el contrato JSON de golpe; durante la transición conviven dos versiones compatibles.

**(d) Riesgos.** El primero es la conectividad y la energía en campo: un invernadero sin enlace o sin luz deja de enviar datos, se pierden lecturas y la alerta de 60 s no se cumple. Se mitiga con gateway con buffer local y store-and-forward, batería o panel solar, enlaces redundantes (LoRaWAN + celular), una alarma de “sensor silencioso” si no llega una lectura en X minutos y generación de la alerta también en el borde para no depender de la nube. El segundo es la seguridad y las credenciales de los dispositivos: 1 000 sensores son una superficie amplia y una credencial filtrada permite inyectar datos falsos o denegar el servicio. Se mitiga con certificados por dispositivo, rotación, permisos mínimos (cada sensor solo publica en su tópico), red privada, cifrado en tránsito, actualizaciones firmadas, monitoreo de patrones anómalos y alarmas de costo para detectar abuso. Un tercer riesgo es la dependencia del proveedor (lock-in) y el costo de las consultas, que se mitiga con IaC, formatos abiertos (S3/Parquet), presupuesto y una capa de abstracción para el histórico; para un equipo de 3 personas, sin embargo, la simplicidad operativa pesa más que la portabilidad total.

**Resultado.** (a) Sensores → IoT Core → Lambda/SNS para alertas; Timestream/S3 para histórico; API Gateway + Lambda (o contenedor pequeño); Flutter + Cognito; todo administrado salvo el borde. (b) 33.33 msg/s, 2.88 M mensajes/día, 432 MB/día, 157.68 GB/año (315.36 GB en 2 años). (c) CI con pruebas, build inmutable, IaC, staging, canario con alias y rollback, y app con despliegue gradual. (d) Conectividad/energía (buffer y alarma de silencio) y seguridad de dispositivos (certificados y mínimo privilegio).

### Ejercicio 6.2 — De Docker Compose a producción (AVANZADO)

**Enunciado.** Un sistema con nginx, api (FastAPI) y db (PostgreSQL) funciona con Docker Compose en la laptop del equipo y debe pasar a producción con 2 000 usuarios. (a) Liste las diferencias entre “funciona con `docker compose up`” y “está listo para producción” en al menos seis dimensiones: persistencia, secretos, observabilidad, respaldos, escalamiento y seguridad de red. (b) Elija entre Docker Swarm, Kubernetes administrado y un PaaS de contenedores, justificando con los criterios del Cap. 9 de Grubor: necesidades técnicas, popularidad y competencia técnica del equipo. (c) Describa cómo migrar el esquema de la base de datos (agregar una columna obligatoria) sin interrumpir el servicio durante un rolling update.

**Procedimiento.**

**(a) Seis dimensiones.**

| Dimensión | “Funciona en mi laptop” | “Listo para producción” |
|---|---|---|
| Persistencia | Volumen local o bind; los datos viven en el disco de una máquina y se pierden si se borra el contenedor o la laptop. | Base administrada o volumen persistente replicado, con snapshots, cifrado y ciclo de vida; datos separados de la aplicación y respaldo definido. |
| Secretos | `.env` o variables en el YAML, a menudo en el repositorio; la contraseña de PostgreSQL queda en texto plano. | Gestor de secretos (Vault, Secrets Manager, Secrets cifrados), rotación, permisos mínimos y ningún secreto en la imagen ni en Git. |
| Observabilidad | `docker logs` y quizá `docker stats`; sin métricas, trazas ni alertas. | Logs centralizados, métricas (Prometheus/CloudWatch), trazas, dashboards, SLO y alertas; health checks y correlación por request ID. |
| Respaldos | `pg_dump` manual “cuando alguien se acuerda”; nunca se probó restaurar. | Respaldos automáticos fuera del host, con retención y pruebas de restauración; RPO/RTO definidos y PITR para PostgreSQL. |
| Escalamiento | `docker compose --scale` en una sola máquina; sin balanceador, réplicas en otra zona ni autoescalado. | Orquestador o PaaS con réplicas en varias zonas, balanceador, autoescalado por CPU/latencia, requests/limits y PodDisruptionBudget o equivalente. |
| Seguridad de red | Red bridge por defecto; la base puede quedar publicada en 5432, HTTP sin TLS y todos los servicios se ven entre sí. | Subredes privadas, security groups o network policies, solo el ingress expuesto, TLS, WAF, non-root, imágenes escaneadas y ningún puerto de base al público. |

Otras diferencias son las actualizaciones sin interrupción y el rollback, el CI/CD reproducible, la configuración y el DNS/TLS, los límites de recursos, las pruebas de carga, la gestión de incidentes con runbooks y el cumplimiento y la auditoría. “Funciona” valida la funcionalidad, no la operación.

**(b) Elección de plataforma.**

| Opción | Necesidades técnicas | Popularidad / ecosistema | Competencia del equipo (3 personas) | Veredicto |
|---|---|---|---|---|
| Docker Swarm | Cubre rolling updates, réplicas y VIP; ecosistema limitado para secretos, autoscaling y observabilidad. | En declive frente a Kubernetes; menos integraciones y soporte administrado. | Curva baja si ya saben Docker, pero la operación a largo plazo queda en el equipo. | Viable para algo pequeño, pero no la mejor apuesta para 2 000 usuarios y crecimiento. |
| Kubernetes administrado (EKS/GKE/AKS) | Muy completo: autoscaling, PDB, ingress, secrets y ecosistema; el control plane lo administra el proveedor. | El estándar de facto y el mayor ecosistema. | Curva alta: manifiestos, RBAC, red, almacenamiento y upgrades; con 3 personas sin experiencia consume mucho tiempo. | Buena opción si el equipo ya tiene K8s o si la portabilidad es un requisito fuerte. |
| PaaS de contenedores (ECS Fargate, Cloud Run, Render/Railway) | Cubre LB, TLS, autoscaling, rolling y secretos con mucha menos configuración; se escala por servicio. | Popularidad creciente; ecosistema del proveedor, algo de lock-in. | La más baja: el equipo se concentra en la app, no en el clúster. | Recomendada para este caso: 2 000 usuarios es una carga modesta y el equipo es pequeño. |

La recomendación es un PaaS de contenedores (por ejemplo ECS Fargate o Cloud Run) con PostgreSQL administrado (RDS/Cloud SQL), balanceador y secretos del proveedor. Cumple los requisitos técnicos de réplicas, rolling, TLS, backups y autoscaling sin que el equipo opere un plano de control. Si más adelante se necesita portabilidad multi-nube o el equipo incorpora experiencia en K8s, se puede migrar; empezar con K8s “porque es el estándar” sería sobreingeniería para 3 personas. Con los criterios de Grubor: las necesidades técnicas las cubren las tres opciones, la popularidad favorece a Kubernetes y la competencia técnica y el costo operativo favorecen al PaaS. La decisión correcta es la que el equipo puede operar de forma sostenible, no la más poderosa en abstracto.

**(c) Migración del esquema.** Agregar una columna `NOT NULL` directamente falla si hay filas existentes, y hacerlo en el mismo release que el código nuevo rompe a los Pods viejos. Se usa el patrón expand–contract, con la migración ejecutada como job o init container antes del rollout (no en cada réplica), con `lock_timeout` y `statement_timeout` para no colgar la base y probada en staging con una copia:

1. Expandir de forma compatible: agregar la columna como nullable, sin valor obligatorio. En PostgreSQL 11+ un `ADD COLUMN` sin default es una operación de metadatos rápida; si se necesita un default, también es rápido en versiones recientes, pero se puede optar por backfill.
   ```sql
   ALTER TABLE usuarios ADD COLUMN telefono text;
   ```
2. Desplegar código compatible: la versión nueva escribe `telefono` cuando lo recibe y lee con fallback; la versión vieja sigue funcionando porque la columna es opcional. Ambas conviven durante el rolling update.
3. Backfill por lotes: rellenar las filas existentes en lotes pequeños, fuera de una transacción larga, para no bloquear la tabla, repitiendo hasta que no queden nulos y monitoreando locks y réplicas.
   ```sql
   UPDATE usuarios SET telefono = ... WHERE telefono IS NULL AND id BETWEEN ...;
   ```
4. Agregar la restricción: crear un `CHECK (telefono IS NOT NULL) NOT VALID` y validarlo con `VALIDATE CONSTRAINT` (menos bloqueante), o usar `SET NOT NULL` después del backfill. Para índices, `CREATE INDEX CONCURRENTLY`.
5. Contraer: desplegar el código que ya exige el campo y retirar el fallback; más adelante, eliminar la columna vieja o el código legacy. Cada paso es reversible o compatible hacia atrás.

Nunca se hace `DROP` o `RENAME` en el mismo release que el cambio de código: primero se expande y luego se contrae. Si algo falla, se revierte el despliegue de la app, no la migración ya aplicada.

**Resultado.** (a) Persistencia, secretos, observabilidad, respaldos, escalamiento y seguridad de red, más CI/CD y actualizaciones sin interrupción. (b) PaaS de contenedores + PostgreSQL administrado: cubre los requisitos con la menor carga operativa para 3 personas; K8s si hay experiencia o portabilidad; Swarm no es la mejor apuesta. (c) Expand–contract: columna nullable → código compatible → backfill por lotes → restricción `NOT NULL`/`CHECK` validada → código que exige el campo, con la migración como job previo y sin operaciones destructivas en el mismo release.
