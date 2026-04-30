#!/usr/bin/env bash

set -euo pipefail

# ===== Configurable variables =====
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UPDATE_SCRIPT="$PROJECT_DIR/update-containers.sh"
LOG_FILE="$PROJECT_DIR/update-containers.log"
CRON_SCHEDULE="0 * * * *"

# Cron command for hourly updates.
CRON_JOB="$CRON_SCHEDULE $UPDATE_SCRIPT >> $LOG_FILE 2>&1"

# Ensure scripts are executable.
chmod +x "$UPDATE_SCRIPT"
chmod +x "$PROJECT_DIR/setup-hourly-cron.sh"

# Install or replace the cron job idempotently.
existing_cron="$(crontab -l 2>/dev/null || true)"
clean_cron="$(echo "$existing_cron" | grep -v "update-containers.sh" || true)"
{
  echo "$clean_cron"
  echo "$CRON_JOB"
} | crontab -

echo "Cron job configured:"
echo "$CRON_JOB"
