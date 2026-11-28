#!/usr/bin/env python3
"""Runtime detection over JSON logs. Usage: kubectl logs -n helpdesk deploy/helpdesk | python3 detect/detect.py"""
import json
import re
import sys
from collections import Counter

SQLI = re.compile(r"('|%27)\s*(or|and|union|--)|union\s+select|--|;\s*drop", re.I)
fails = Counter()
for line in sys.stdin:
    try:
        e = json.loads(line)
    except ValueError:
        continue
    blob = json.dumps(e)
    if e.get("event") == "sql_error" or (e.get("event") in ("login_failed", "login_ok") and SQLI.search(e.get("username", ""))):
        print(f"ALERT sqli-attempt request_id={e.get('request_id')} -> run docs/IR-plan.md")
    if e.get("event") == "login_failed":
        fails[e.get("request_id")] += 1
    if e.get("event") == "request" and "/search" in e.get("path", "") and e.get("status") == 500:
        print(f"ALERT suspicious-search request_id={e.get('request_id')}")
