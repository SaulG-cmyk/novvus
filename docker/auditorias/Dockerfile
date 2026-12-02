# Módulo auditorías — API FastAPI construida desde el código del repositorio.
# No usa imágenes privadas: solo python:3.12-slim y el SDK local (dev/sdk).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Usuario sin privilegios: el proceso no puede escribir en el sistema de archivos de la imagen.
RUN useradd --create-home --uid 10001 novvus

WORKDIR /src
COPY dev/sdk /src/sdk
RUN pip install --no-cache-dir /src/sdk

COPY --chown=novvus:novvus dev/modules/auditorias /app/module
WORKDIR /app/module
USER novvus

EXPOSE 8100
HEALTHCHECK --interval=10s --timeout=5s --retries=12 --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8100/health', timeout=2)"

CMD ["novvus", "run", "--host", "0.0.0.0", "--port", "8100"]
