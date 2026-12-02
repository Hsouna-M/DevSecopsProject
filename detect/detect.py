#!/usr/bin/env python3
"""Runtime detection over JSON logs. Usage: kubectl logs -n helpdesk deploy/helpdesk | python3 detect/detect.py"""
import json
import re
import sys
from collections import Counter

SQLI = re.compile(r"('|%27)\s*(or|and|union|--)|union\s+select|--|;\s*drop", re.I)
m = Counter()
for line in sys.stdin:
    try:
        e = json.loads(line)
    except ValueError:
        continue
    ev = e.get("event")
    if ev == "request":
        m["requests"] += 1
        if e.get("status") in (401, 403, 404):
            m["denied"] += 1
    if ev == "login_failed":
        m["login_failed"] += 1
    if ev == "sql_error" or (ev in ("login_failed", "login_ok") and SQLI.search(e.get("username", ""))):
        m["alert_sqli"] += 1
        print(f"ALERT sqli-attempt request_id={e.get('request_id')} -> run policy/IR-plan.md")
    if ev == "request" and "/search" in e.get("path", "") and e.get("status") == 500:
        m["alert_search"] += 1
        print(f"ALERT suspicious-search request_id={e.get('request_id')}")

print("METRICS " + " ".join(f"{k}={m[k]}" for k in ("requests", "denied", "login_failed", "alert_sqli", "alert_search")))
