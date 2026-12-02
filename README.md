# HelpDesk: DevSecOps project

HelpDesk is a ticketing API (Flask + SQLite) with two roles (`user`, `admin`) and tickets that hold personal data. It started with five intentional flaws. Each one is fixed in its own commit, and a blocking CI pipeline, a hardened Kubernetes deployment and log-based detection check the fixes. The security report is delivered separately as a PDF.

> The app is intentionally vulnerable at commit `fc049d8`. Run attacks only against your own instance.

## Layout

| Path | Content |
|---|---|
| `app/` | Flask application and pinned dependencies |
| `Dockerfile` | Multi-stage build, `python:3.11-slim`, runs as uid 10001 |
| `.github/workflows/ci.yml` | `security` job (Gitleaks, Semgrep, Trivy fs/IaC/image), then `deploy-and-dast` (kind, admission test, ZAP, targeted checks) |
| `k8s/` | Namespace with Pod Security `restricted`, Deployment + Secret + Service, default-deny NetworkPolicy |
| `demo/bad-pod.yaml` | Non-compliant pod used to show the admission rejection (excluded from the IaC scan) |
| `detect/` | `detect.py` (alerts and metrics from the JSON logs), `dast-checks.sh` (authenticated checks) |
| `policy/` | Pipeline blocking policy, incident response plan |

## Run locally

```bash
pip install -r app/requirements.txt
SECRET_KEY=test-only python app/app.py          # listens on :8080
bash detect/dast-checks.sh http://localhost:8080 # expects "OK IDOR" and "OK SQLi login"
```

Test accounts: `alice/alice123`, `bob/bob123`, `admin/admin123`.

## Deploy on kind

```bash
kind create cluster
docker build -t helpdesk:local . && kind load docker-image helpdesk:local
kubectl apply -f k8s/namespace.yaml -f k8s/app.yaml -f k8s/networkpolicy.yaml
kubectl apply -f demo/bad-pod.yaml               # rejected by Pod Security "restricted"
kubectl -n helpdesk port-forward svc/helpdesk 8080:8080
```

## Detection demo

```bash
curl -d "username=admin'--&password=x" localhost:8080/login
kubectl logs -n helpdesk deploy/helpdesk | python3 detect/detect.py
# ALERT sqli-attempt request_id=... -> run policy/IR-plan.md
# METRICS requests=... denied=... login_failed=... alert_sqli=1 alert_search=0
```

## Demo branches

- Secret leak: pushing a commit that contains a fake token makes Gitleaks fail the `security` job.
- `demo/vulnerable`: the v0 code makes the dynamic checks fail.
