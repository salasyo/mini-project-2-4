# Deployment Validation Report — Mini Project 2.4

## 1. Executive Summary
- **Service**: Python FastAPI Governance API (`app/main.py`)
- **Repository & Commit**: `https://github.com/salasyo/mini-project-2-4.git` (`main` @ `5482311`)
- **CI/CD Platform**: GitHub Actions (`.github/workflows/deploy-governance.yml`)
- **Observability Stack**: Prometheus (`http://localhost:9090`), Alertmanager (`http://localhost:9093`), Grafana (`http://localhost:3000`)
- **Result**: Local smoke test, Docker Compose stack startup, metrics scraping, and Git push to `main` succeeded; all three alert rules in Prometheus are loaded and `inactive` (0 firing), and Grafana reports `Target Up Status = 1`.

## 2. Health Checks & Smoke Test Results
- **Local Smoke Test (`smoke_test.py`)**: Executed against `http://127.0.0.1:8000` and passed (`SMOKE TESTS PASSED against http://127.0.0.1:8000`).
  - `GET /health` -> `200 OK`
  - `GET /ready` -> `200 OK`
  - `GET /work?delay_ms=20` -> `200 OK`
  - `GET /metrics` -> `200 OK`
- **Containerized Stack (`docker compose up -d --build`)**: Built `cicd-miniproject-2-4-app:latest` and started `fastapi-demo-app` (`Healthy`), `prometheus-monitor`, `alertmanager-service`, and `grafana-dashboard`.

## 3. Observability & Alert Thresholds
All alert rules in `monitoring/alerts.yml` are loaded in Prometheus (`Inactive (3), Pending (0), Firing (0)` per `screenshots/01-prometheus-targets-alerts.png`):
- `ServiceTargetDown` (`severity: critical`): `up{job="python-fastapi-app"} == 0` for `15s` — currently **inactive**.
- `HighServerErrorRate` (`severity: critical`): HTTP 5xx ratio `> 0.05` (`5%`) over `1m` for `30s` — currently **inactive**.
- `HighWorkLatencyP95` (`severity: warning`): `histogram_quantile(0.95, sum by (le) (rate(app_work_duration_seconds_bucket[1m]))) > 0.5` for `30s` — currently **inactive**.

## 4. Metrics, Uptime & Evidence Summary
- **Observed Uptime & Target Status**: `100%` (`Target Up Status = 1` in Grafana `FastAPI CI/CD Health & Latency` dashboard; `fastapi-demo-app` reported `Healthy` in Docker Compose).
- **Request Counts (`http_requests_total` after 30-iteration traffic loop)**:
  - `/health`: `33.0` (`2xx`)
  - `/work`: `30.0` (`2xx`)
  - `/ready`: `30.0` (`2xx`)
  - `/metrics`: `2.0` (`2xx`)
- **Latency Summary (`app_work_duration_seconds`)**:
  - Total observations (`_count`): `30.0`
  - Total duration sum (`_sum`): `1.462150539999584` seconds (average ~`0.0487s` per request; `30/30` requests completed in `<= 0.1s` buckets).
- **Screenshots & Evidence**:
  - `screenshots/01-prometheus-targets-alerts.png` — Prometheus Alerts page showing `ServiceTargetDown`, `HighServerErrorRate`, and `HighWorkLatencyP95` loaded and inactive.
  - `screenshots/02-grafana-dashboard.jpg` — Grafana `FastAPI CI/CD Health & Latency` dashboard showing `Target Up Status` = `1`, `Request Rate (req/s)`, and `p95 /work Latency (s)`.
  - `03-github-actions-approval-gate.png` — Add this screenshot to `screenshots/` once you run the GitHub Actions workflow and approve the `production` environment gate, and update the run URL/approval timestamp below.
- **Release Governance & Approval Gate**: Pushed initial commit `5482311` (`Add CI/CD monitoring, smoke tests, alerts, and release governance`) to `origin/main` at `https://github.com/salasyo/mini-project-2-4.git`. Complete the `production` environment reviewer approval in GitHub Actions and record the workflow run URL and approval timestamp here before final zipping.