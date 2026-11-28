#!/usr/bin/env bash
# Authenticated dynamic checks against the LIVE app (own instance only). Fails if a flaw is still exploitable.
set -u
URL=${1:-http://localhost:8080}
rc=0
J=$(mktemp)
curl -s -c "$J" -d 'username=alice&password=alice123' "$URL/login" >/dev/null

# IDOR: alice (id 1) must NOT read bob's ticket (id 2)
code=$(curl -s -b "$J" -o /dev/null -w '%{http_code}' "$URL/tickets/2")
if [ "$code" = "200" ]; then echo "VULN IDOR: alice can read ticket 2"; rc=1; else echo "OK IDOR ($code)"; fi

# SQLi on login: must NOT authenticate
out=$(curl -s -d "username=admin'--&password=x" "$URL/login")
if echo "$out" | grep -q '"ok"'; then echo "VULN SQLi: login bypass"; rc=1; else echo "OK SQLi login"; fi

exit $rc
