#!/usr/bin/env bash
# Prints the services that must be rebuilt, one per line.
# Usage: scripts/changed_services.sh <base-commit>   (empty base = all services)
set -euo pipefail
ALL="user-service booking-service notification-service frontend"
BASE="${1:-}"

if [[ -z "$BASE" ]] || ! git cat-file -e "${BASE}^{commit}" 2>/dev/null; then
  echo "$ALL" | tr ' ' '\n'; exit 0          # first build, forced build or unknown base
fi

FILES=$(git diff --name-only "$BASE" HEAD)
# Shared build inputs affect every service.
if grep -qE '^(Jenkinsfile|docker-compose[^/]*\.yml|ruff\.toml|pytest\.ini|scripts/|tests/integration/)' <<<"$FILES"; then
  echo "$ALL" | tr ' ' '\n'; exit 0
fi
for svc in user-service booking-service notification-service; do
  grep -q "^services/${svc}/" <<<"$FILES" && echo "$svc"
done
grep -qE '^frontend/' <<<"$FILES" && echo "frontend"
exit 0
