#!/usr/bin/env python3
"""Print a Markdown table of median k6 results per scenario."""
import json, statistics, sys
from pathlib import Path

ORDER = ["single", "initial", "scaled"]

def read(path):
    m = json.loads(path.read_text())["metrics"]
    def get(name):
        try:
            return m[name].get("values", m[name])
        except KeyError:
            raise SystemExit(f"{path}: missing metric {name}")
    d = get("http_req_duration")
    f = get("http_req_failed")
    return (get("http_reqs")["rate"], d["avg"], d["p(95)"],
            100 * f.get("value", f.get("rate")))

def summarize(results):
    rows = ["| Scenario | Runs | Requests/sec (median) | Avg latency ms (median) "
            "| p95 latency ms (median) | Failed % (median) |", "|---|---|---|---|---|---|"]
    for name in ORDER:
        runs = [read(p) for p in sorted(Path(results).glob(f"{name}-[0-9][0-9].json"))]
        if runs:
            med = [statistics.median(col) for col in zip(*runs)]
            rows.append(f"| {name} | {len(runs)} | " + " | ".join(f"{v:.2f}" for v in med) + " |")
    return "\n".join(rows)

if __name__ == "__main__":
    print(summarize(sys.argv[1] if len(sys.argv) > 1 else "results"))
