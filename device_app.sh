#!/usr/bin/env bash
LOG="$HOME/embedded_lab/logs/device.log"
mkdir -p "$(dirname "$LOG")"
echo "Starting device_app, pid $$" >> "$LOG"
i=0
while true; do
  echo "$(date -Is) INFO device_app heartbeat i=$i" >> "$LOG"
  i=$((i+1))
  sleep 1
done
