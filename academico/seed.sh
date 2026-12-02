#!/usr/bin/env bash
# Carga datos de demostración llamando al comando `novvus seed` de cada módulo.
# Es idempotente: la primera ejecución deja una marca en public.academico_seed y las
# siguientes no vuelven a insertar. Para recargar desde cero: docker compose down -v.
set -euo pipefail

ya_sembrado="$(
  python - <<'PY'
import os

import psycopg

url = os.environ["NOVVUS_DATABASE_URL"].replace("postgresql+psycopg", "postgresql")
with psycopg.connect(url) as conn, conn.cursor() as cur:
    cur.execute("SELECT to_regclass('public.academico_seed')")
    print("si" if cur.fetchone()[0] else "no")
PY
)"

if [ "$ya_sembrado" = "si" ]; then
  echo "Los datos de demostración ya están cargados; no se repiten."
  exit 0
fi

for dir in /modules/*; do
  [ -f "$dir/module.py" ] || continue
  echo "== sembrando $(basename "$dir")"
  (cd "$dir" && novvus seed --org "$NOVVUS_ORG_ID")
done

python - <<'PY'
import os
from datetime import datetime, timezone

import psycopg

url = os.environ["NOVVUS_DATABASE_URL"].replace("postgresql+psycopg", "postgresql")
with psycopg.connect(url) as conn, conn.cursor() as cur:
    cur.execute(
        "CREATE TABLE IF NOT EXISTS public.academico_seed ("
        "  seeded_at TIMESTAMPTZ NOT NULL"
        ")"
    )
    cur.execute(
        "INSERT INTO public.academico_seed (seeded_at) VALUES (%s)",
        (datetime.now(timezone.utc),),
    )
PY

echo "Datos de demostración cargados."
