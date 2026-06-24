# Fly Multi-Container Microservices Demo

This demo adapts the Session 12 microservice classifier for Fly.io multi-container Machines.

The public API, classifier, and Postgres run as three containers in one Fly Machine:

```text
client -> https://<compose-app>.fly.dev/predict
       -> api / orchestrator container :8000
       -> classifier sidecar on localhost:8001
       -> postgres sidecar on localhost:5432
```

Student goal:

```text
Build and push sidecar images.
Deploy the public API + sidecars as one Fly Machine through fly.toml.
Verify https://<compose-app>.fly.dev/predict.
Register the public URL on youare.bot.
```

## Local Compose

Local Docker Compose builds and runs the full topology:

```text
docker-compose.local.yml
  api:        build ./api_service
  classifier: build ./classifier_service
  postgres:   image postgres:16-alpine
```

## Fly Deployment Shape

The main Fly path uses `fly.toml` with `[build.compose]`. Local Docker Compose is used for development; Fly Compose deploys the same topology as one multi-container Machine:

```text
local: docker compose -f docker-compose.local.yml up
fly:   fly deploy --config fly.generated.toml
```

The Fly deploy uses one buildable API service and pre-built sidecars:

```text
api        -> built by fly deploy from the root Dockerfile
classifier -> pre-built image from registry.fly.io
postgres   -> public postgres:16-alpine image
```

This demo pushes only the classifier sidecar image:

```text
registry.fly.io/<images-app>:classifier-v1
```

Postgres uses the public image:

```text
postgres:16-alpine
```

For larger microservice examples, use the same image registry app and push more tags:

```text
registry.fly.io/<images-app>:classifier-v1
registry.fly.io/<images-app>:llm-v1
registry.fly.io/<images-app>:worker-v1
```

Inside a Fly multi-container Machine the containers share a network namespace, so the API calls internal services through `localhost`:

```text
classifier: http://localhost:8001
postgres:   postgresql://app:app@localhost:5432/app
```

The containers use `APP_PORT` instead of `PORT`, because Fly injects `PORT` for public services.

## Local Run

```bash
./scripts/00_run_local.sh
```

Open:

```text
Public API:  http://127.0.0.1:8013/docs
Classifier:  http://127.0.0.1:8014/docs
Postgres:    127.0.0.1:5434
```

Stop:

```bash
docker compose -f docker-compose.local.yml down
```

## Fly Deploy

Set names prepared by the teacher script:

```bash
export FLY_ORG=harbour-ml-solution-course
export FLY_REGION=fra
export COMPOSE_APP=<your-compose-app>
export IMAGES_APP=<your-images-app>
```

Example:

```bash
export COMPOSE_APP=vladimv-morozov-gmail-com-harbour-compose
export IMAGES_APP=vladimv-morozov-gmail-com-harbour-images
```

Build and push the classifier sidecar image:

```bash
./scripts/01_build_push_images.sh
```

Deploy the multi-container app through `fly.toml`:

```bash
./scripts/02_deploy_fly.sh
```

This generates:

```text
fly.generated.toml
docker-compose.fly.yml
```

They are generated files, so students can inspect them during the demo without committing per-student app names.

Smoke test:

```bash
./scripts/03_test.sh https://$COMPOSE_APP.fly.dev
```

Register this URL on youare.bot:

```text
https://$COMPOSE_APP.fly.dev
```

## What To Explain

- The public API is the only internet-facing container.
- The classifier and Postgres are sidecars running in the same Machine.
- The API is built by `fly deploy`; the classifier is pulled from the Fly private registry.
- On Fly, sidecars are reached through `localhost:<port>`, not Docker service DNS.
- `/ready` verifies that the API can reach both classifier and database.
- The Postgres sidecar is good for a deployment demo. For production, use persistent storage or managed Postgres.

## Fly Compose Limitation To Know

With `flyctl v0.4.60`, Fly Compose accepts this project when the buildable service uses the root build context:

```yaml
api:
  build:
    context: .
```

It failed when the API used `build.context: ./api_service`, even though that is valid Docker Compose syntax. That is why this folder has a small root `Dockerfile` for the Fly deployment. The local Compose file still builds from `./api_service`.

The Fly-specific Compose file also avoids `depends_on` health conditions. In this setup the API has database retry logic and `/ready` checks, which is more reliable than waiting on Compose healthcheck conversion inside Fly Machines.
