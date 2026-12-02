# Inicialización de la base: crea un esquema por módulo, aplica migraciones y datos demo.
# Las migraciones y los datos viajan dentro de la imagen; no se montan desde el host.
FROM postgres:16-alpine

RUN apk add --no-cache bash

COPY academico/init-db.sh /init-db.sh
COPY dev/modules /modules
COPY academico/migrations-extra /extra
COPY academico/data-fixes /fixes

RUN chmod +x /init-db.sh

ENTRYPOINT ["/bin/bash", "/init-db.sh"]
