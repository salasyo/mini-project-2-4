import os
import sys
import requests

BASE_URL = os.getenv("TARGET_URL", "http://localhost:8000").rstrip("/")


def run_smoke_tests() -> None:
    # 1. Liveness check
    r_health = requests.get(f"{BASE_URL}/health", timeout=5)
    assert r_health.status_code == 200, f"/health failed: {r_health.status_code}"
    assert r_health.json().get("status") == "alive"

    # 2. Readiness check
    r_ready = requests.get(f"{BASE_URL}/ready", timeout=5)
    assert r_ready.status_code == 200, f"/ready failed: {r_ready.status_code}"
    assert r_ready.json().get("status") == "ready"

    # 3. Functional + latency check
    r_work = requests.get(f"{BASE_URL}/work?delay_ms=20", timeout=5)
    assert r_work.status_code == 200, f"/work failed: {r_work.status_code}"

    # 4. Metrics endpoint exposed
    r_metrics = requests.get(f"{BASE_URL}/metrics", timeout=5)
    assert r_metrics.status_code == 200, f"/metrics failed: {r_metrics.status_code}"
    assert "http_requests_total" in r_metrics.text

    print(f"SMOKE TESTS PASSED against {BASE_URL}")


if __name__ == "__main__":
    try:
        run_smoke_tests()
    except AssertionError as exc:
        print(f"SMOKE TEST FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
