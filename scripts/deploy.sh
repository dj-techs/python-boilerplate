#!/usr/bin/env bash
# Build + push the production image and trigger a deploy.
# Replace the body of this script with your team's actual deploy mechanism
# (kubectl, helm, fly deploy, terraform apply, etc.). The shell shape and
# safety checks should stay.

set -euo pipefail
cd "$(dirname "$0")/.."

ENV="${1:-staging}"
TAG="${2:-$(git rev-parse --short HEAD)}"
IMAGE="${IMAGE:-ghcr.io/your-org/app}"

# --- safety ---
if [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: working tree is dirty. Commit or stash first." >&2
  exit 1
fi

if [[ "$ENV" == "production" ]]; then
  CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
  if [[ "$CURRENT_BRANCH" != "main" ]] && ! git describe --exact-match --tags HEAD 2>/dev/null; then
    echo "ERROR: production deploys must be on main or a tag" >&2
    exit 1
  fi
fi

# --- build ---
echo "==> Building image $IMAGE:$TAG ..."
docker build -t "$IMAGE:$TAG" .
docker tag "$IMAGE:$TAG" "$IMAGE:$ENV"

# --- push ---
echo "==> Pushing $IMAGE:$TAG ..."
docker push "$IMAGE:$TAG"
docker push "$IMAGE:$ENV"

# --- migrations ---
echo "==> Running migrations against $ENV ..."
# Replace with your migration runner (e.g., kubectl run, fly ssh console).
echo "  (placeholder) alembic upgrade head"

# --- deploy ---
echo "==> Deploying $IMAGE:$TAG to $ENV ..."
# Replace with your deploy mechanism.
echo "  (placeholder) helm upgrade app charts/app --set image.tag=$TAG --namespace $ENV"

echo "==> Deploy submitted. Watch the rollout for health."
