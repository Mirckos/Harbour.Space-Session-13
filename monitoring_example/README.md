# Monitoring Demo

This demo runs a classifier API, Prometheus, and Grafana locally.

```text
FastAPI app -> /metrics -> Prometheus -> Grafana dashboard
```

## Run

```bash
./run.sh
```

Open:

```text
App docs:   http://127.0.0.1:8000/docs
Prometheus: http://127.0.0.1:9090
Grafana:    http://127.0.0.1:3000
Dashboard:  http://127.0.0.1:3000/d/session13-classifier/session-13-classifier-observability
```

Grafana login:

```text
admin / admin
```

The dashboard is provisioned automatically:

```text
Dashboards -> Session 13 -> Session 13 Classifier Observability
```

## Demo Flow

1. Open `http://127.0.0.1:8000/docs` and call `/predict` once.
2. Open `http://127.0.0.1:8000/metrics` and show raw Prometheus metrics.
3. Open Prometheus at `http://127.0.0.1:9090`, go to `Status -> Target health`, and show `classifier-api` is `UP`.
4. In Prometheus Graph, run:

```promql
sum(rate(predict_requests_total[1m]))
```

5. Open Grafana dashboard and show that it is initially quiet.
6. Run `./load_test.sh`, then return to Grafana and show request rate, latency, and labels changing.

## Generate Traffic

```bash
./load_test.sh
```

Useful Prometheus queries:

```promql
sum(rate(predict_requests_total[1m]))
histogram_quantile(0.95, sum(rate(predict_latency_seconds_bucket[5m])) by (le))
sum by (label) (increase(predict_requests_total[5m]))
```

## Stop

```bash
docker compose down
```
