#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/device.log"

mkdir -p "$LOG_DIR"

# demo heartbeat loop (אם כבר יש לך לולאה – רק תדאג שהיא כותבת ל-LOG_FILE)
while true; do
  echo "$(date -Iseconds) heartbeat" >> "$LOG_FILE"
  sleep 1
done

