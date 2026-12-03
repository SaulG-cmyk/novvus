#!/usr/bin/env bash
# Comprobación del entorno académico. Se ejecuta en el host:
#   bash academico/verificar.sh
# Lee usuario, contraseña y puertos de .env (o usa los valores de .env.example).
set -euo pipefail

cd "$(dirname "$0")/.."

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

BASE="${BASE_URL:-http://localhost:${API_PORT:-8080}}"
AUTH=(-u "${WEB_USER:-novvus}:${WEB_PASSWORD:-Novvus2026}")

echo "== la API exige credenciales"
codigo="$(curl -s -o /dev/null -w '%{http_code}' "$BASE/modulos")"
if [ "$codigo" != "401" ]; then
  echo "ERROR: /modulos respondió $codigo sin credenciales (se esperaba 401)" >&2
  exit 1
fi
echo "   /modulos sin credenciales -> 401"

echo "== health de la pasarela"
curl -fsS "$BASE/health"; echo

echo "== interfaz web"
WEB="${WEB_URL:-http://localhost:${WEB_PORT:-8081}}"
for _ in $(seq 1 20); do
  if curl -fsS "$WEB/" >/dev/null 2>&1; then break; fi
  sleep 2
done
pagina="$(curl -fsS "$WEB/")"
case "$pagina" in
  *pantalla-login*) ;;
  *)
    echo "ERROR: la interfaz no respondió o no es la esperada" >&2
    exit 1
    ;;
esac
curl -fsS "$WEB/novvus-white.svg" >/dev/null
curl -fsS "$WEB/fonts/Barlow-Regular.ttf" >/dev/null
echo "   interfaz y recursos estáticos -> 200"

echo "== recursos por módulo"
curl -fsS "${AUTH[@]}" "$BASE/modulos" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); [print(k, r) for k,v in d.items() for r in v['recursos']]" \
  | while read -r modulo recurso; do
      total="$(curl -fsS "${AUTH[@]}" "$BASE/api/$modulo/$recurso?limit=1&with_total=true" \
        | python3 -c 'import json,sys; print(json.load(sys.stdin).get("total"))')"
      printf '%-15s %-22s %s registros\n' "$modulo" "$recurso" "$total"
    done

echo "== esquemas en PostgreSQL"
docker compose exec -T postgres sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT table_schema, count(*) AS tablas FROM information_schema.tables WHERE table_schema LIKE '"'"'mod_%'"'"' GROUP BY 1 ORDER BY 1;"'

echo "OK"
