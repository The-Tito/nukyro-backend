#!/usr/bin/env bash
# Operación de Nukyro en la EC2 de producción (E9, D-50). Corre como root en el servidor, por SSM
# (deploy/desplegar lo invoca desde el equipo del operador). Subcomandos:
#   preparar <pool> <cliente> <host-rds> <secreto-rds>   clona los repos y genera /opt/nukyro/.env
#   iniciar-base                                         crea los roles en RDS (una sola vez)
#   actualizar [ref-backend] [ref-frontend]              trae el código, construye, migra y levanta
#   tareas                                               caducidad, purgas, bitácora y ARCO (cron)
#   respaldo                                             pg_dump a S3, 7 días (A-12, cron)
#   estado                                               contenedores y salud
#   vigilar                                              despliega si cambió main o dev (cron, cada 2 min)
set -euo pipefail

# Se ejecuta desde una copia: `actualizar` cambia el repo, y bash lee el script mientras corre
if [[ -z ${NUKYRO_COPIA:-} ]]; then
  copia=$(mktemp /run/nukyro-servidor.XXXXXX)
  cp "$0" "$copia"
  NUKYRO_COPIA=1 exec bash "$copia" "$@"
fi
trap 'rm -f "$0"' EXIT

BASE=/opt/nukyro
ENV_FILE=$BASE/.env
BACKEND_REPO=https://github.com/The-Tito/nukyro-backend.git
FRONTEND_REPO=https://github.com/lsprz2773/nukyro-frontend.git
BUCKET=nukyro-prod-backups-469332593110
LOCK=/run/nukyro-despliegue.lock
FALLIDO=/var/lib/nukyro-ultimo-fallido
compose() { docker compose -f "$BASE/backend/deploy/compose.prod.yaml" --env-file "$ENV_FILE" "$@"; }
secret() { python3 -c 'import secrets; print(secrets.token_urlsafe(24))'; }
env_get() { grep -E "^$1=" "$ENV_FILE" | head -1 | cut -d= -f2-; }

preparar() {
  local pool=$1 client=$2 host=$3 rds_secret=$4
  [[ -d $BASE/backend ]] || git clone --quiet "$BACKEND_REPO" "$BASE/backend"
  [[ -d $BASE/frontend ]] || git clone --quiet "$FRONTEND_REPO" "$BASE/frontend"
  if [[ -e $ENV_FILE ]]; then
    echo "$ENV_FILE ya existe; no se sobrescribe"
  else
    (
      umask 077
      {
        echo "NUKYRO_DB_HOST=$host"
        echo "NUKYRO_DB_NAME=nukyro"
        echo "NUKYRO_RDS_MASTER_SECRET=$rds_secret"
        for rol in OWNER API ADMIN JOBS ANALYTICS; do echo "NUKYRO_DB_${rol}_PASSWORD=$(secret)"; done
        echo "NUKYRO_ORIGIN=https://nukyro.asolo.tech"
        echo "NUKYRO_COGNITO_USER_POOL_ID=$pool"
        echo "NUKYRO_OIDC_ISSUER=https://cognito-idp.us-east-1.amazonaws.com/$pool"
        echo "NUKYRO_OIDC_AUDIENCE=$client"
      } > "$ENV_FILE"
    )
    echo "escrito $ENV_FILE"
  fi
  install -m 0644 "$BASE/backend/deploy/nukyro.cron" /etc/cron.d/nukyro
}

master_password() {
  aws secretsmanager get-secret-value --region us-east-1 --secret-id "$(env_get NUKYRO_RDS_MASTER_SECRET)" \
    --query SecretString --output text | python3 -c 'import json,sys; print(json.load(sys.stdin)["password"])'
}

iniciar_base() {
  local db; db=$(env_get NUKYRO_DB_NAME)
  PGPASSWORD="$(master_password)" PGSSLMODE=verify-full PGSSLROOTCERT=$BASE/rds-ca.pem \
    psql -h "$(env_get NUKYRO_DB_HOST)" -U nukyro_master -d "$db" -q \
    -v DBNAME="$db" \
    -v owner_user=nukyro_owner -v owner_pw="$(env_get NUKYRO_DB_OWNER_PASSWORD)" \
    -v api_user=nukyro_api_app -v api_pw="$(env_get NUKYRO_DB_API_PASSWORD)" \
    -v admin_user=nukyro_admin_app -v admin_pw="$(env_get NUKYRO_DB_ADMIN_PASSWORD)" \
    -v jobs_user=nukyro_jobs_app -v jobs_pw="$(env_get NUKYRO_DB_JOBS_PASSWORD)" \
    -v analytics_user=nukyro_analytics_app -v analytics_pw="$(env_get NUKYRO_DB_ANALYTICS_PASSWORD)" \
    -f "$BASE/backend/deploy/rds-init.sql"
  echo "roles creados en RDS"
}

actualizar() {
  local ref_back=${1:-main} ref_front=${2:-dev}
  exec 9>"$LOCK"
  flock 9  # un despliegue a la vez: manual o automático
  git -C "$BASE/backend" fetch --quiet --tags origin
  git -C "$BASE/backend" checkout --quiet --detach "origin/$ref_back" 2>/dev/null \
    || git -C "$BASE/backend" checkout --quiet --detach "$ref_back"
  git -C "$BASE/frontend" fetch --quiet origin
  git -C "$BASE/frontend" checkout --quiet --detach "origin/$ref_front"
  echo "backend $(git -C "$BASE/backend" rev-parse --short HEAD), frontend $(git -C "$BASE/frontend" rev-parse --short HEAD)"
  [[ -f $BASE/documents.json ]] || { echo "falta $BASE/documents.json" >&2; exit 1; }
  compose build --quiet migrate web
  compose up -d --wait --remove-orphans api web proxy
  docker image prune -f >/dev/null
  install -m 0644 "$BASE/backend/deploy/nukyro.cron" /etc/cron.d/nukyro
  estado
}

# Despliegue automático: compara main del backend y dev del frontend con lo desplegado. Si un par
# de commits falla al construir o al levantar, no se reintenta hasta que llegue otro commit; el sitio
# sigue con la versión anterior, porque Compose no reemplaza contenedores si la construcción falla.
vigilar() {
  flock -n "$LOCK" true || exit 0  # hay un despliegue en curso
  local back front actual
  back=$(git ls-remote "$BACKEND_REPO" refs/heads/main 2>/dev/null | cut -f1 || true)
  front=$(git ls-remote "$FRONTEND_REPO" refs/heads/dev 2>/dev/null | cut -f1 || true)
  [[ -n $back && -n $front ]] || { echo "$(date -u +%FT%TZ) GitHub no respondió"; exit 0; }
  actual="$(git -C "$BASE/backend" rev-parse HEAD) $(git -C "$BASE/frontend" rev-parse HEAD)"
  [[ "$back $front" == "$actual" ]] && exit 0
  [[ -f $FALLIDO && "$(cat "$FALLIDO")" == "$back $front" ]] && exit 0
  echo "$(date -u +%FT%TZ) desplegando backend ${back:0:7} y frontend ${front:0:7} (antes: $actual)"
  # Proceso aparte: dentro de un `if`, bash desactiva set -e y un fallo no detendría el despliegue
  if env -u NUKYRO_COPIA bash "$BASE/backend/deploy/servidor.sh" actualizar main dev; then
    rm -f "$FALLIDO"
    echo "$(date -u +%FT%TZ) desplegado"
  else
    echo "$back $front" > "$FALLIDO"
    echo "$(date -u +%FT%TZ) FALLÓ; sigue la versión anterior hasta el siguiente commit"
  fi
}

tareas() { compose --profile jobs run --rm -T jobs; }

respaldo() {
  local file stamp; stamp=$(date -u +%Y%m%dT%H%M%SZ); file=$(mktemp)
  PGPASSWORD="$(env_get NUKYRO_DB_OWNER_PASSWORD)" PGSSLMODE=verify-full PGSSLROOTCERT=$BASE/rds-ca.pem \
    pg_dump -h "$(env_get NUKYRO_DB_HOST)" -U nukyro_owner -Fc "$(env_get NUKYRO_DB_NAME)" > "$file"
  aws s3 cp --quiet --sse AES256 "$file" "s3://$BUCKET/respaldos/nukyro-$stamp.dump"
  echo "respaldo nukyro-$stamp.dump ($(wc -c < "$file") bytes)"
  rm -f "$file"
}

estado() {
  compose ps --format '{{.Service}} {{.State}} {{.Status}}'
  curl -fsS --max-time 5 https://nukyro.asolo.tech/api/v1/health || echo "salud: sin respuesta por HTTPS"
}

case "${1:-}" in
  preparar) shift; preparar "$@" ;;
  iniciar-base) iniciar_base ;;
  actualizar) shift; actualizar "$@" ;;
  tareas) tareas ;;
  respaldo) respaldo ;;
  estado) estado ;;
  vigilar) vigilar ;;
  *) sed -n 2,11p "$0"; exit 2 ;;
esac
