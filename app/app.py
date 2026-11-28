import json
import logging
import os
import sqlite3
import sys
import time
import uuid

from flask import Flask, g, jsonify, request, session

app = Flask(__name__)

# FLAW 3 (A02/A05): hardcoded secret in source (FAKE test value, used for the rotation demo)
app.secret_key = "REMOVED"
GITHUB_TOKEN = "REMOVED"  # FAKE, for gitleaks demo

DB = os.environ.get("DB_PATH", "/tmp/helpdesk.db")

# ---------- structured logging (JSON, correlation id, no secrets) ----------
logger = logging.getLogger("helpdesk")
logger.setLevel(logging.INFO)
_h = logging.StreamHandler(sys.stdout)
_h.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(_h)


def log(event, **kw):
    logger.info(json.dumps({"ts": time.time(), "event": event,
                            "request_id": getattr(g, "rid", None), **kw}))


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    c = db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT, body TEXT);
    """)
    if not c.execute("SELECT 1 FROM users").fetchone():
        c.executescript("""
        INSERT INTO users VALUES (1,'alice','alice123','user'),(2,'bob','bob123','user'),(3,'admin','admin123','admin');
        INSERT INTO tickets VALUES (1,1,'VPN down','alice: VPN broken, my phone 55-123-456'),
                                   (2,2,'Salary question','bob: payroll issue, IBAN FR76 3000 6000 0112 3456 7890 189'),
                                   (3,3,'Admin note','internal: root password rotation due');
        """)
    c.commit()
    c.close()


@app.before_request
def _before():
    g.rid = request.headers.get("X-Request-ID", str(uuid.uuid4()))


@app.after_request
def _after(resp):
    log("request", method=request.method, path=request.path,
        status=resp.status_code, ip=request.remote_addr, user=session.get("uid"))
    return resp


@app.get("/health")
def health():
    return "ok"


@app.post("/login")
def login():
    u = request.form.get("username", "")
    p = request.form.get("password", "")
    # FIX 1: parameterized query
    try:
        row = db().execute("SELECT * FROM users WHERE username=? AND password=?", (u, p)).fetchone()
    except sqlite3.Error as e:
        log("sql_error", detail=str(e))
        return jsonify(error="db error"), 500
    if not row:
        log("login_failed", username=u)
        return jsonify(error="invalid credentials"), 401
    session["uid"], session["role"] = row["id"], row["role"]
    log("login_ok", username=u)
    return jsonify(ok=True, role=row["role"])


@app.get("/tickets")
def my_tickets():
    if "uid" not in session:
        return jsonify(error="auth required"), 401
    rows = db().execute("SELECT id,title FROM tickets WHERE owner_id=?", (session["uid"],)).fetchall()
    return jsonify([dict(r) for r in rows])


@app.get("/tickets/<int:tid>")
def ticket(tid):
    if "uid" not in session:
        return jsonify(error="auth required"), 401
    # FIX 2: ownership check (admin may read all)
    row = db().execute("SELECT * FROM tickets WHERE id=? AND (owner_id=? OR ?='admin')",
                       (tid, session["uid"], session.get("role"))).fetchone()
    if not row:
        return jsonify(error="not found"), 404
    return jsonify(dict(row))


@app.get("/search")
def search():
    if "uid" not in session:
        return jsonify(error="auth required"), 401
    term = request.args.get("q", "")
    # FLAW 1b (A03): injection in search too
    rows = db().execute(
        "SELECT id,title FROM tickets WHERE owner_id=? AND title LIKE ?", (session["uid"], f"%{term}%")).fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
