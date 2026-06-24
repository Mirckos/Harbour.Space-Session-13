#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

: "${IMAGES_APP:?Set IMAGES_APP, for example: export IMAGES_APP=alice-harbour-images}"

FLY_ORG="${FLY_ORG:-harbour-ml-solution-course}"
CLASSIFIER_IMAGE_TAG="${CLASSIFIER_IMAGE_TAG:-classifier-v1}"
CLASSIFIER_IMAGE="registry.fly.io/$IMAGES_APP:$CLASSIFIER_IMAGE_TAG"
SERVICE_DIRS="${SERVICE_DIRS:-classifier_service}"

if [[ -z "${FLY_API_TOKEN:-}" && -f "$HOME/.fly/config.yml" ]]; then
  FLY_API_TOKEN="$(awk -F': ' '/^access_token:/{print $2}' "$HOME/.fly/config.yml")"
  export FLY_API_TOKEN
fi

if ! command -v fly >/dev/null 2>&1; then
  echo "fly CLI is not installed. Install it from https://fly.io/docs/flyctl/install/" >&2
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker CLI is not installed or Docker Desktop is not running." >&2
  exit 1
fi

fly auth whoami >/dev/null

if ! fly apps list --org "$FLY_ORG" --quiet | awk '{print $1}' | grep -qx "$IMAGES_APP"; then
  fly apps create "$IMAGES_APP" --org "$FLY_ORG" --yes
fi

fly auth docker

for service_dir in $SERVICE_DIRS; do
  case "$service_dir" in
    classifier_service)
      image="$CLASSIFIER_IMAGE"
      ;;
    *)
      service_name="${service_dir%_service}"
      image="registry.fly.io/$IMAGES_APP:${service_name}-v1"
      ;;
  esac

  echo
  echo "Building $service_dir -> $image"
  docker build --platform linux/amd64 -t "$image" "./$service_dir"
  docker push "$image"
  docker manifest inspect "$image" >/dev/null
done

echo
echo "Sidecar images pushed."
echo "Default classifier image:"
echo "  $CLASSIFIER_IMAGE"
echo
echo "To push more sidecar services later:"
echo "  SERVICE_DIRS=\"classifier_service llm_service\" ./scripts/01_build_push_images.sh"
echo
echo "Use it for the Fly TOML deploy:"
echo "  export CLASSIFIER_IMAGE=$CLASSIFIER_IMAGE"
