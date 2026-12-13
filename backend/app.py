import os
import re
import socket
from math import sqrt
from time import perf_counter

from flask import Flask, jsonify

app = Flask(__name__)
CONTAINER_ID = socket.gethostname()
LAB_ID = os.getenv("LAB_ID", "DEMO")
WORK_ITERATIONS = int(os.getenv("WORK_ITERATIONS", "150000"))

if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", LAB_ID):
    raise ValueError("LAB_ID must be 1–32 letters, digits, underscores or hyphens")
if not 1 <= WORK_ITERATIONS <= 500_000:
    raise ValueError("WORK_ITERATIONS must be within 1–500000")


@app.get("/")
def index():
    return jsonify(status="online", lab_id=LAB_ID, served_by_container_id=CONTAINER_ID)


@app.get("/health")
def health():
    return jsonify(status="healthy", lab_id=LAB_ID, served_by_container_id=CONTAINER_ID)


@app.get("/work")
def work():
    started = perf_counter()
    checksum = sum(sqrt(i) for i in range(1, WORK_ITERATIONS + 1))
    return jsonify(
        lab_id=LAB_ID,
        served_by_container_id=CONTAINER_ID,
        work_iterations=WORK_ITERATIONS,
        result_checksum=round(checksum, 2),
        execution_duration_ms=round((perf_counter() - started) * 1000, 2),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
