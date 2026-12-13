#!/usr/bin/env bash
# Usage: check_distribution.sh <requests>  -> "count container_id" per backend
set -euo pipefail
for _ in $(seq "${1:?usage: $0 <requests>}"); do
  curl -s "http://127.0.0.1:${HOST_PORT:-8080}/"
  echo
done | grep -o '"served_by_container_id": *"[^"]*"' | sed 's/.*: *"//; s/"$//' | sort | uniq -c
