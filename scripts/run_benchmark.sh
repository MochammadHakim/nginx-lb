#!/usr/bin/env bash
# Usage: run_benchmark.sh <scenario> <replicas> <run>   (run from the repo root)
set -euo pipefail
scenario=${1:?usage: $0 <scenario> <replicas> <run>}; replicas=${2:?}; run=$(printf '%02d' "${3:?}")
set -a; . ./.env; set +a
mkdir -p results/logs
docker compose up -d --scale backend="$replicas"
docker compose restart loadbalancer   # upstream is static: re-resolve backends
curl -sf --retry 30 --retry-delay 1 --retry-all-errors "http://127.0.0.1:$HOST_PORT/health" > /dev/null ||
  { echo "ERROR: /health not reachable on port $HOST_PORT" >&2; exit 1; }
dist=$(scripts/check_distribution.sh $((12 * replicas)))
echo "$dist"
if [ "$(grep -c . <<< "$dist")" -ne "$replicas" ]; then
  echo "ERROR: expected $replicas distinct containers" >&2; exit 1
fi
# same warm-up and cool-down before every run, so runs start from the same state
for _ in 1 2 3 4 5; do curl -sf "http://127.0.0.1:$HOST_PORT/work" > /dev/null; done
sleep 15
uptime
log=results/logs/$scenario-$run.log
code=0
k6 run -e LAB_PORT="$HOST_PORT" -e LAB_ID="$LAB_ID" -e PEAK_VUS="$PEAK_VUS" \
  --summary-export="results/$scenario-$run.json" tests/stress_test.js 2>&1 | tee "$log" || code=$?
echo "k6 exit code: $code (99 = threshold failed, result still valid)"
docker stats --no-stream $(docker compose ps -q) | tee -a "$log"
