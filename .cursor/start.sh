#!/usr/bin/env bash
# Per-boot startup: ensure a local MongoDB instance is running and ready.
# The app's dev servers run in the "app" terminal (see .cursor/environment.json).
set -euo pipefail

DATA_DIR="${MONGODB_DATA_DIR:-$HOME/.mongodb/data}"
LOG_FILE="${MONGODB_LOG:-$HOME/.mongodb/mongod.log}"
mkdir -p "$DATA_DIR" "$(dirname "$LOG_FILE")"

is_up() {
  mongosh --quiet --host 127.0.0.1 --port 27017 --eval 'db.runCommand({ ping: 1 })' >/dev/null 2>&1
}

if is_up; then
  echo "MongoDB is already running."
  exit 0
fi

echo "Starting MongoDB (dbpath=$DATA_DIR)..."
mongod --dbpath "$DATA_DIR" --bind_ip 127.0.0.1 --port 27017 --logpath "$LOG_FILE" --fork

for _ in $(seq 1 30); do
  if is_up; then
    echo "MongoDB is ready."
    exit 0
  fi
  sleep 1
done

echo "MongoDB failed to become ready within 30s. See $LOG_FILE" >&2
exit 1
