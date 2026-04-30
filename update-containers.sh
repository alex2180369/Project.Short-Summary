#!/usr/bin/env bash

set -euo pipefail

# ===== Configurable variables =====
# Project directory where docker-compose.server.yml lives.
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Compose file name can be replaced for another environment.
COMPOSE_FILE="docker-compose.server.yml"
# Docker Hub images (can be changed to versioned tags).
BACKEND_IMAGE="alex2180369/backend:latest"
FRONTEND_IMAGE="alex2180369/frontend:latest"

# ===== Logging helper =====
log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"
}

# ===== Compare image before/after pull =====
check_image_update() {
  local image="$1"
  local before_id=""
  local after_id=""

  # Read current local image ID if already present.
  before_id="$(docker image inspect "$image" --format '{{.Id}}' 2>/dev/null || true)"
  log "Checking image: $image"

  # Pull latest version from Docker Hub.
  docker pull "$image" >/dev/null

  # Read image ID after pull.
  after_id="$(docker image inspect "$image" --format '{{.Id}}' 2>/dev/null || true)"

  if [[ -z "$before_id" ]]; then
    log "Image $image pulled for the first time."
    return 0
  fi

  if [[ "$before_id" != "$after_id" ]]; then
    log "Update detected for $image."
    return 0
  fi

  log "No changes for $image."
  return 1
}

main() {
  cd "$PROJECT_DIR"

  local backend_updated=false
  local frontend_updated=false

  if check_image_update "$BACKEND_IMAGE"; then
    backend_updated=true
  fi

  if check_image_update "$FRONTEND_IMAGE"; then
    frontend_updated=true
  fi

  # Recreate containers only when at least one image changed.
  if [[ "$backend_updated" == true || "$frontend_updated" == true ]]; then
    log "Applying updates with docker compose..."
    docker compose -f "$COMPOSE_FILE" down
    docker compose -f "$COMPOSE_FILE" up -d
    log "Containers restarted with latest images."
  else
    log "No updates found. Current containers are kept running."
  fi

  # Final status output for monitoring.
  docker compose -f "$COMPOSE_FILE" ps
}

main "$@"
