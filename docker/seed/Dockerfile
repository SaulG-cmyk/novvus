# Contenedor de un solo uso: ejecuta las funciones @module.seed de los seis módulos.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN useradd --create-home --uid 10001 novvus

WORKDIR /src
COPY dev/sdk /src/sdk
RUN pip install --no-cache-dir /src/sdk

COPY --chown=novvus:novvus dev/modules /modules
COPY --chown=novvus:novvus academico/seed.sh /usr/local/bin/seed.sh
USER novvus

CMD ["bash", "/usr/local/bin/seed.sh"]
