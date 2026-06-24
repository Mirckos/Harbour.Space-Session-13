#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8000}"
BASE_URL="${BASE_URL%/}"

curl -fsS "$BASE_URL/health" | python3 -m json.tool
curl -fsS "$BASE_URL/ready" | python3 -m json.tool

curl -fsS -X POST "$BASE_URL/predict" \
  -H "Content-Type: application/json" \
  -d '{"text":"I want to buy a cheap iPhone"}' | python3 -m json.tool

curl -fsS "$BASE_URL/metrics" | head
