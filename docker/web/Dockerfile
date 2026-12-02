# Interfaz web: nginx sirve la página estática y hace de proxy inverso hacia la pasarela.
# Los archivos quedan dentro de la imagen: el contenedor no depende de montajes del host.
FROM nginx:1.27-alpine

COPY academico/web/index.html /usr/share/nginx/html/index.html
COPY docker/web/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
HEALTHCHECK --interval=10s --timeout=3s --retries=6 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
