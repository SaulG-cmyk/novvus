# PostgreSQL 16: el servicio de base de datos del entorno académico.
# Se fija la versión en una imagen propia para que el compose no dependa de un tag móvil
# y para dejar un punto único donde añadir configuración del servidor (por ejemplo,
# ajustes de `postgresql.conf` o extensiones) sin tocar el resto del proyecto.
FROM postgres:16-alpine

LABEL org.opencontainers.image.title="Novvus PostgreSQL" \
      org.opencontainers.image.description="PostgreSQL 16 para el entorno académico de Novvus" \
      org.opencontainers.image.licenses="PostgreSQL"
