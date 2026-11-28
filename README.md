# HelpDesk: DevSecOps project

Ticketing app (Flask + SQLite), secured across its lifecycle. See `docs/report.md`.

| Path | Content |
|---|---|
| `app/` | Application |
| `Dockerfile` | Multi-stage, non-root image |
| `.github/workflows/ci.yml` | Blocking security stage, then deploy to kind and DAST |
| `k8s/` | Hardened manifests (PSA restricted, NetworkPolicy), `demo/bad-pod.yaml` (intentionally non-compliant, excluded from the IaC scan) for the admission demo |
| `detect/` | Log detection and dynamic checks |
| `docs/` | Report, blocking policy, incident response plan |

Run locally: `SECRET_KEY=test-only python app/app.py`, then `bash detect/dast-checks.sh http://localhost:8080`.
Attack only your own instance.
