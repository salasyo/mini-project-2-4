# Release Approval & Governance Workflow

## 1. Environment Progression
Code merges to `main` follow a strict two-stage path:
1. **Staging (`environment: staging`)**: Automated build, service startup, `/health` liveness check, `/ready` readiness check, and `smoke_test.py` validation.
2. **Production (`environment: production`)**: Protected by a GitHub Actions environment approval gate. Promotion is blocked until staging checks pass and a required reviewer approves.

## 2. Roles & Responsibilities
- **Developer / Release Author**: Pushes changes to `main`, verifies CI logs, and resolves any smoke-test or metric regressions in staging.
- **Release Approver / Reviewer**: Reviews staging validation results, active Prometheus alerts, and Grafana latency/error trends before approving production promotion.
- **On-Call / SRE**: Monitors Prometheus, Alertmanager, and Grafana post-release; triggers rollback if critical alerts fire.

## 3. Mandatory Gate Criteria (Staging -> Production)
Promotion to `production` is **blocked** unless all of the following are true:
- **Smoke Tests**: `python smoke_test.py` exits `0` (`/health` returns `200` with `{"status": "alive"}`, `/ready` returns `200` with `{"status": "ready"}`, `/work` returns `200`, and `/metrics` exposes Prometheus metrics).
- **Error Rate**: Non-metrics HTTP 5xx rate is **less than or equal to 5%** (`HighServerErrorRate` not firing).
- **Latency**: `app_work_duration_seconds` p95 latency is **less than or equal to 0.5s** (`500ms`) (`HighWorkLatencyP95` not firing).
- **Target Health**: Prometheus target `python-fastapi-app` reports `up == 1` (`ServiceTargetDown` not firing).
- **Manual Approval**: At least one required reviewer approves the `production` deployment in GitHub Actions.

## 4. Rollback & Incident Response
If a critical alert (`ServiceTargetDown` or `HighServerErrorRate`) triggers after deployment:
1. Acknowledge the alert in Alertmanager (`http://localhost:9093`) and check Grafana (`http://localhost:3000`).
2. Revert the offending commit on `main` or restart the previous known-good container image.
3. Re-run `smoke_test.py` against the restored service and confirm alerts return to `resolved`.
