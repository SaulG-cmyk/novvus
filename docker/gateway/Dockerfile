# Pasarela académica: sustituye al kernel comercial para el ejercicio de Docker.
# Firma las peticiones internas con HMAC y exige credenciales a la interfaz.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN useradd --create-home --uid 10001 novvus

WORKDIR /app
RUN pip install --no-cache-dir \
    "fastapi>=0.115,<1" \
    "httpx>=0.27,<1" \
    "uvicorn>=0.30,<1" \
    "psycopg[binary,pool]>=3.1,<4"

COPY --chown=novvus:novvus academico/gateway.py /app/gateway.py
COPY --chown=novvus:novvus academico/auth_core.py /app/auth_core.py
COPY --chown=novvus:novvus academico/migrations-extra/seguridad /app/migrations-extra/seguridad
USER novvus

EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=5s --retries=12 --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"

CMD ["uvicorn", "gateway:app", "--host", "0.0.0.0", "--port", "8080"]
