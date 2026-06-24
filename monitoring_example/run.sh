#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

docker compose up -d --build

until curl -fs http://127.0.0.1:8000/ready >/dev/null 2>&1; do
  sleep 1
done

until curl -fs 'http://127.0.0.1:9090/-/ready' >/dev/null 2>&1; do
  sleep 1
done

until curl -fs 'http://127.0.0.1:3000/api/health' >/dev/null 2>&1; do
  sleep 1
done

./test.sh http://127.0.0.1:8000

echo
echo "App docs:   http://127.0.0.1:8000/docs"
echo "Prometheus: http://127.0.0.1:9090"
echo "Grafana:    http://127.0.0.1:3000  login: admin / admin"
echo "Dashboard:  http://127.0.0.1:3000/d/session13-classifier/session-13-classifier-observability"
