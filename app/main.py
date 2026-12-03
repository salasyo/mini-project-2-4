import os
import time
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="CI/CD Governance Demo API", version="1.0.0")

# Custom business + error metrics tied to alert thresholds
SMOKE_FAILURES = Counter(
    "app_smoke_check_failures_total",
    "Count of failed internal dependency checks",
)
WORK_LATENCY = Histogram(
    "app_work_duration_seconds",
    "Simulated processing latency for health/work endpoints",
    buckets=(0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)

Instrumentator().instrument(app).expose(app, endpoint="/metrics")


@app.get("/health")
def liveness():
    """Liveness probe: confirms the process is alive and responsive."""
    return {"status": "alive", "env": os.getenv("APP_ENV", "staging")}


@app.get("/ready")
def readiness():
    """Readiness probe: confirms app is ready to serve traffic."""
    if os.getenv("SIMULATE_NOT_READY", "false").lower() == "true":
        SMOKE_FAILURES.inc()
        raise HTTPException(status_code=503, detail="Not ready")
    return {"status": "ready", "env": os.getenv("APP_ENV", "staging")}


@app.get("/work")
def work(delay_ms: int = 50):
    start = time.perf_counter()
    time.sleep(max(0, min(delay_ms, 5000)) / 1000.0)
    elapsed = time.perf_counter() - start
    WORK_LATENCY.observe(elapsed)
    return {"status": "ok", "elapsed_seconds": round(elapsed, 4)}
