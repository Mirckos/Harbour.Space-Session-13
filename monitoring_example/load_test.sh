#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8000}"
BASE_URL="${BASE_URL%/}"
REQUESTS="${REQUESTS:-120}"
SLEEP_SECONDS="${SLEEP_SECONDS:-0.1}"

texts=(
  "hello there"
  "I want to buy a cheap iPhone"
  "can your assistant help automate this"
  "urgent crypto discount"
  "normal support message"
)

for i in $(seq 1 "$REQUESTS"); do
  text="${texts[$((i % ${#texts[@]}))]}"
  curl -fsS -X POST "$BASE_URL/predict" \
    -H "Content-Type: application/json" \
    -d "{\"text\":\"$text\"}" >/dev/null
  sleep "$SLEEP_SECONDS"
done

echo "Sent $REQUESTS requests to $BASE_URL/predict"
