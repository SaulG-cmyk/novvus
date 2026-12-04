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

echo "== la API exige credenciales"
codigo="$(curl -s -o /dev/null -w '%{http_code}' "$BASE/modulos")"
if [ "$codigo" != "401" ]; then
  echo "ERROR: /modulos respondió $codigo sin credenciales (se esperaba 401)" >&2
  exit 1
fi
echo "   /modulos sin credenciales -> 401"

if [ "${NOVVUS_LEGACY_BASIC:-false}" != "true" ]; then
  codigo="$(curl -s -o /dev/null -w '%{http_code}' \
    -u "${WEB_USER:-novvus}:${WEB_PASSWORD:-Novvus2026}" "$BASE/modulos")"
  if [ "$codigo" != "401" ]; then
    echo "ERROR: Basic respondió $codigo con NOVVUS_LEGACY_BASIC=false (se esperaba 401)" >&2
    exit 1
  fi
  echo "   Basic desactivado -> 401"
fi

echo "== inicio de sesión"
login_json="$(python3 - <<'PY'
import json
import os
print(json.dumps({
    "username": os.environ.get("WEB_USER", "novvus"),
    "password": os.environ.get("WEB_PASSWORD", "Novvus2026"),
    "remember": False,
}))
PY
)"
login_body="$(curl -fsS -H 'Content-Type: application/json' -d "$login_json" "$BASE/auth/login")"
TOKEN="$(printf '%s' "$login_body" | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')"
if [ -z "$TOKEN" ]; then
  echo "ERROR: /auth/login no devolvió un token" >&2
  exit 1
fi
AUTH=(-H "Authorization: Bearer $TOKEN")
cerrar_sesion() {
  curl -fsS -X POST "${AUTH[@]}" "$BASE/auth/logout" >/dev/null 2>&1 || true
}
trap cerrar_sesion EXIT
echo "   sesión iniciada con ${WEB_USER:-novvus}"

echo "== perfil y permisos"
curl -fsS "${AUTH[@]}" "$BASE/auth/me" \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); u=d["user"]; print("   " + u["username"] + " · " + u["role"] + " · " + str(len(d["modules"])) + " módulos"); assert u["role"] == "admin", "se esperaba rol admin"'

echo "== administración"
curl -fsS "${AUTH[@]}" "$BASE/admin/users" \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print("   " + str(len(d["items"])) + " usuarios en la organización")'
curl -fsS "${AUTH[@]}" "$BASE/admin/audit?limit=5" \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print("   " + str(len(d["items"])) + " eventos recientes en la bitácora")'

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
