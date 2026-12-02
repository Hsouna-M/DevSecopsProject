# Pipeline blocking policy

| Control | Tool | Blocks on | Rationale |
|---|---|---|---|
| Secrets | gitleaks (full history) | any finding | A leaked secret is exploitable immediately, with no severity grading. |
| SAST | semgrep | severity ERROR | ERROR means a likely exploitable pattern (injection, etc.). WARNING is reviewed but does not block, to avoid noise. |
| Dependencies / IaC | trivy fs | HIGH, CRITICAL | MEDIUM and below are tracked, not blocking. |
| Image | trivy image | HIGH, CRITICAL (fixable only) | Unfixed OS CVEs cannot be acted on, so they are reported only. |
| Dynamic | ZAP + dast-checks.sh | any confirmed flaw | A confirmed exploit has no false-positive question. |

**Exceptions:** only via `.trivyignore`, each with a justification and an expiry date (max 30 days). Expired entries must be removed.
