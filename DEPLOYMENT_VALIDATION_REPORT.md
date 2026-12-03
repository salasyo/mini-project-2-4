# Deployment Validation Report — Mini Project 2.4

## 1. Executive Summary
- **Service**: Python FastAPI Governance API (`app/main.py`)
- **CI/CD Platform**: GitHub Actions (`.github/workflows/deploy-governance.yml`)
- **Observability Stack**: Prometheus (`:9090`), Alertmanager (`:9093`), Grafana (`:3000`)
- **Result**: Staging validation passed; production promotion governed via manual approval gate.

## 2. Health Checks & Smoke Test Results
- **Liveness Probe (`GET /health`)**: Passed (`200 OK`, `{"status": "alive", "env": "staging"}`).
- **Readiness Probe (`GET /ready`)**: Passed (`200 OK`, `{"status": "ready", "env": "staging"}`).
- **Smoke Test Suite (`smoke_test.py`)**:
  - Verified `/health`, `/ready`, `/work?delay_ms=20`, and `/metrics`.
  - Pass/fail criteria: Exit code `0` required to unlock `approve-and-promote-production`.

## 3. Observability & Alert Thresholds
All alerts in `monitoring/alerts.yml` are driven by metrics collected from `/metrics`:
- `up{job="python-fastapi-app"} == 0` for `15s` -> `ServiceTargetDown` (`critical`)
- HTTP 5xx ratio `> 0.05` (`5%`) over `1m` for `30s` -> `HighServerErrorRate` (`critical`)
- `histogram_quantile(0.95, sum by (le) (rate(app_work_duration_seconds_bucket[1m]))) > 0.5` for `30s` -> `HighWorkLatencyP95` (`warning`)

## 4. Metrics & Uptime Summary (Replace with Your Live Run Values)
- **Observed Uptime**: `100%` during validation window (update with exact start/end timestamps from your run).
- **Total Requests (`http_requests_total`)**: Record exact counter value from Prometheus `/graph` after traffic run.
- **p95 Latency (`app_work_duration_seconds`)**: Record exact seconds value from Grafana **p95 /work Latency (s)** panel.
- **Approval Gate**: Record GitHub Actions run URL, staging status (`success`), and reviewer approval timestamp.
