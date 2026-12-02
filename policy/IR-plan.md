# Incident Response Plan: SQL injection on HelpDesk

**Trigger:** `ALERT sqli-attempt request_id=...` from `detect/detect.py`.

1. **Detect**: confirm in logs: `kubectl logs -n helpdesk deploy/helpdesk | grep <request_id>`. Identify source IP and the targeted endpoint.
2. **Contain**: block the source (add an ingress deny / tighten the NetworkPolicy), or scale down: `kubectl -n helpdesk scale deploy/helpdesk --replicas=0`. Revoke sessions by rotating `SECRET_KEY`.
3. **Eradicate**: fix the root cause (parameterized queries), merge via the pipeline (the dynamic checks must pass), and rotate any exposed credentials.
4. **Recover**: redeploy the fixed image, `kubectl rollout status`, verify `/health`, and monitor the logs for 24h.
5. **Learn**: record a timeline, root cause, and detection gap. Add or adjust the detection rule. Update the threat model.
