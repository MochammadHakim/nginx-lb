import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from summarize import summarize

def metrics(rate, avg, p95, failed, nested, failed_key):
    wrap = (lambda v: {"values": v}) if nested else (lambda v: v)
    return {"metrics": {"http_reqs": wrap({"rate": rate}),
                        "http_req_duration": wrap({"avg": avg, "p(95)": p95}),
                        "http_req_failed": wrap({failed_key: failed})}}

for nested, key in [(False, "value"), (True, "rate")]:
    with tempfile.TemporaryDirectory() as d:
        for i, rate in enumerate([10, 30, 20], 1):
            data = metrics(rate, rate * 2, rate * 3, 0.01 * i, nested, key)
            Path(d, f"single-{i:02d}.json").write_text(json.dumps(data))
        out = summarize(d)
        assert "| single | 3 | 20.00 | 40.00 | 60.00 | 2.00 |" in out, out
        assert "initial" not in out
print("ok")
