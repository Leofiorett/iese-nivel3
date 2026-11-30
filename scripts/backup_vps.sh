#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-}"
REMOTE_DIR="${REMOTE_DIR:-/opt/iese-nivel3}"
SSH_KEY="${SSH_KEY:-}"
SALIDA="${SALIDA:-iese-backup-$(date +%Y%m%d-%H%M%S).sql}"

if [[ -z "$TARGET" ]]; then
  echo "Uso: SSH_KEY=~/.ssh/clave scripts/backup_vps.sh usuario@IP" >&2
  exit 1
fi

SSH_OPTS=(-o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa)
if [[ -n "$SSH_KEY" ]]; then
  SSH_OPTS+=(-i "$SSH_KEY")
fi

ssh "${SSH_OPTS[@]}" "$TARGET" "cd '$REMOTE_DIR' && docker compose -f docker-compose.prod.yml exec -T api python -c 'import sqlite3; con=sqlite3.connect(\"/app/data/iese.db\"); [print(x) for x in con.iterdump()]'" > "$SALIDA"

echo "Backup guardado en $SALIDA"
