# Harbour.Space Session 13: ML Service Deployment and Observability

This repository contains lecture materials and demos for Session 13.

The session focuses on two production ML topics:

- deploying a small ML microservice system to Fly.io;
- observing an ML service with Prometheus and Grafana.

## Contents

- `Session-13-ML-service-deployment-and-observability.pptx` - lecture slides.
- `Session-13-ML-service-deployment-and-observability.pdf` - PDF export of the slides.
- `monitoring_example/` - local Prometheus + Grafana observability demo.
- `fly_compose_microservices/` - local Docker Compose plus Fly.io multi-container Machine demo based on the Session 12 microservice example.

Instructor-only organization scripts, student lists, credentials, private keys, and generated Fly files are intentionally excluded from this repository.

## Demo 1: Monitoring

Start the local monitoring stack:

```bash
cd monitoring_example
./run.sh
```

Open:

```text
App docs:   http://127.0.0.1:8000/docs
Prometheus: http://127.0.0.1:9090
Grafana:    http://127.0.0.1:3000
```

Grafana login:

```text
admin / admin
```

Generate traffic:

```bash
./load_test.sh
```

What to show:

- `/predict` returns predictions.
- `/metrics` exposes Prometheus metrics.
- Prometheus scrapes `app:8000`.
- Grafana visualizes request rate, p50/p95 latency, and prediction labels.

Stop:

```bash
docker compose down
```

## Demo 2: Fly.io Multi-Container Microservices

The local version uses Docker Compose. The Fly version uses `fly.toml` with `[build.compose]`, so students keep the familiar Fly workflow while still deploying several containers into one Machine.

This demo uses:

```text
api / orchestrator -> built by fly deploy from the root Dockerfile
classifier         -> registry.fly.io/<images-app>:classifier-v1
postgres           -> public postgres:16-alpine image
```

The public request flow:

```text
client -> https://<compose-app>.fly.dev/predict
       -> api container on port 8000
       -> classifier sidecar on localhost:8001
       -> postgres sidecar on localhost:5432
```

### Local Run

```bash
cd fly_compose_microservices
./scripts/00_run_local.sh
```

Stop:

```bash
docker compose -f docker-compose.local.yml down
```

### Fly Deploy

Your instructor will provide two Fly app names:

```text
<student-slug>-harbour-compose
<student-slug>-harbour-images
```

The slug is generated from the full email address, for example:

```text
vladimv-morozov-gmail-com-harbour-compose
vladimv-morozov-gmail-com-harbour-images
```

Set them locally:

```bash
export FLY_ORG=harbour-ml-solution-course
export FLY_REGION=fra
export COMPOSE_APP=<student-slug>-harbour-compose
export IMAGES_APP=<student-slug>-harbour-images
```

Build and push the classifier sidecar image:

```bash
./scripts/01_build_push_images.sh
```

Deploy the multi-container app:

```bash
./scripts/02_deploy_fly.sh
```

Smoke test:

```bash
./scripts/03_test.sh https://$COMPOSE_APP.fly.dev
```

Expected public endpoint:

```bash
curl -X POST https://$COMPOSE_APP.fly.dev/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello"}'
```

Register this public URL on youare.bot:

```text
https://$COMPOSE_APP.fly.dev
```

## Why Push Service Images First?

Local Docker Compose can build several services. For Fly, the most predictable educational path is to build the public API with `fly deploy` and pull sidecars as images:

```text
1. Build/push sidecar images into one per-student image namespace.
2. Deploy the public API with fly.toml + [build.compose].
3. Run API, model service, and storage sidecar in the same network namespace.
```

This keeps the demo close to real microservice deployment while staying simple enough for students.

With `flyctl v0.4.60`, the buildable Compose service must use the root context in this project. That is why `fly_compose_microservices/` has a small root `Dockerfile` for the Fly deployment.

## Fly.io References

- Multi-container Machines and Docker Compose: https://fly.io/docs/machines/guides-examples/multi-container-machines/
- Fly private Docker registry: https://fly.io/docs/blueprints/using-the-fly-docker-registry/
- Invite students into an organization: https://fly.io/docs/flyctl/orgs-invite/
