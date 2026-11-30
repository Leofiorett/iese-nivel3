#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-}"
REMOTE_DIR="${REMOTE_DIR:-/opt/iese-nivel3}"
DOMAIN="${DOMAIN:-}"
SSH_KEY="${SSH_KEY:-}"

if [[ -z "$TARGET" ]]; then
  echo "Uso: DOMAIN=[midominio.com] SSH_KEY=~/.ssh/clave scripts/deploy_vps.sh usuario@IP" >&2
  exit 1
fi

if [[ -n "$DOMAIN" && ! "$DOMAIN" =~ ^[A-Za-z0-9.-]+$ ]]; then
  echo "DOMAIN inválido" >&2
  exit 1
fi

SSH_OPTS=(-o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa)
if [[ -n "$SSH_KEY" ]]; then
  SSH_OPTS+=(-i "$SSH_KEY")
fi

RSYNC_SSH="ssh"
for opt in "${SSH_OPTS[@]}"; do
  printf -v RSYNC_SSH '%s %q' "$RSYNC_SSH" "$opt"
done

if [[ -n "$DOMAIN" ]]; then
  CADDYFILE="docker/Caddyfile"
else
  CADDYFILE="docker/Caddyfile.http"
fi

echo "Verificando Docker en $TARGET…"
ssh "${SSH_OPTS[@]}" "$TARGET" 'docker --version >/dev/null && docker compose version >/dev/null && echo OK'

echo "Sincronizando proyecto a $REMOTE_DIR…"
ssh "${SSH_OPTS[@]}" "$TARGET" "mkdir -p '$REMOTE_DIR'"
rsync -az --delete -e "$RSYNC_SSH" \
  --exclude '.git' \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  --exclude 'frontend/node_modules' \
  --exclude 'frontend/dist' \
  --exclude 'backend/data' \
  --exclude 'data' \
  ./ "$TARGET:$REMOTE_DIR/"

echo "Desplegando con DOMAIN=${DOMAIN:-sin-dominio}…"
ssh "${SSH_OPTS[@]}" "$TARGET" "cd '$REMOTE_DIR' && printf 'DOMAIN=%s\nCADDYFILE=%s\n' '$DOMAIN' '$CADDYFILE' > .env && docker compose -f docker-compose.prod.yml config -q && docker compose -f docker-compose.prod.yml pull caddy && docker compose -f docker-compose.prod.yml up -d --build --remove-orphans"

HOST="${TARGET##*@}"
if [[ -n "$DOMAIN" ]]; then
  echo "Listo. https://$DOMAIN"
else
  echo "Listo. http://$HOST"
fi
