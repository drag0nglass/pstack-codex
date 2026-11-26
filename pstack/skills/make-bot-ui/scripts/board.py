#!/usr/bin/env python3
"""Serve a loopback-only operator board and keep an allowlisted action inbox."""

import argparse
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
import sqlite3
import time

PAGE = Path(__file__).with_name("board.html")
KEY = re.compile(r"[a-z][a-z0-9-]{0,31}")


def open_db(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY, action TEXT NOT NULL, status TEXT NOT NULL,
        queued INTEGER NOT NULL, claim TEXT, lease INTEGER, detail TEXT, request TEXT UNIQUE)""")
    return db


def enqueue(db, action, request):
    with db:
        db.execute("INSERT OR IGNORE INTO jobs (action,status,queued,request) VALUES (?,'queued',?,?)",
                   (action, int(time.time()), request))
        row = db.execute("SELECT id,action,status FROM jobs WHERE request=?", (request,)).fetchone()
        if row["action"] != action:
            raise ValueError("request key is already used for another action")
        return dict(row)


def claim(db, allowed):
    now = int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT id,action FROM jobs WHERE status='queued' OR (status='running' AND lease<=?) ORDER BY id LIMIT 1",
            (now,),
        ).fetchone()
        if row is None:
            return None
        if row["action"] not in allowed:
            db.execute("UPDATE jobs SET status='blocked',detail='Action no longer configured' WHERE id=?", (row["id"],))
            return {"id": row["id"], "status": "blocked"}
        token = secrets.token_hex(24)
        db.execute("UPDATE jobs SET status='running',claim=?,lease=? WHERE id=?", (token, now + 3600, row["id"]))
        return {"id": row["id"], "action": row["action"], "receipt": token}


def finish(db, number, receipt, status, detail):
    with db:
        result = db.execute(
            "UPDATE jobs SET status=?,detail=?,claim=NULL WHERE id=? AND status='running' AND claim=? AND lease>?",
            (status, detail, number, receipt, int(time.time())),
        )
        if result.rowcount != 1:
            raise ValueError("no active job with this receipt")


def read_actions(path):
    actions = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(actions, dict) or not actions:
        raise ValueError("actions must be a JSON object of action IDs and labels")
    for name, label in actions.items():
        if not KEY.fullmatch(name) or not isinstance(label, str) or not label.strip() or len(label) > 80:
            raise ValueError("invalid action ID or label")
    return actions


def serve(state, actions, port):
    host = f"127.0.0.1:{port}"
    origin = f"http://{host}"
    nonce = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, value, content_type="application/json"):
            data = (json.dumps(value) if content_type == "application/json" else value).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host") != host:
                self.reply(403, {"error": "unexpected host"})
            elif self.path == "/":
                self.reply(200, PAGE.read_text(encoding="utf-8").replace("__BOARD_NONCE__", nonce), "text/html")
            elif self.path == "/state":
                with closing(open_db(state)) as db:
                    jobs = [dict(row) for row in db.execute(
                        "SELECT id,action,status,detail FROM jobs ORDER BY id DESC LIMIT 30")]
                self.reply(200, {"actions": actions, "jobs": jobs})
            else:
                self.reply(404, {"error": "unknown route"})

        def do_POST(self):
            if (self.headers.get("Host") != host or self.headers.get("Origin") != origin
                    or self.headers.get("X-Board-Token") != nonce):
                self.reply(403, {"error": "invalid origin or token"})
                return
            try:
                if self.path != "/jobs" or self.headers.get("Content-Type") != "application/json":
                    raise ValueError("invalid action request")
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1024:
                    raise ValueError("invalid request size")
                data = json.loads(self.rfile.read(size))
                action, request = data["action"], data["request"]
                if action not in actions or not isinstance(request, str) or not re.fullmatch(r"[a-f0-9-]{36}", request):
                    raise ValueError("unknown action or request key")
                with closing(open_db(state)) as db:
                    job = enqueue(db, action, request)
                self.reply(202, job)
            except (ValueError, KeyError, TypeError):
                self.reply(400, {"error": "invalid action request"})

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(origin, flush=True)
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actions", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    ui = commands.add_parser("serve")
    ui.add_argument("--port", type=int, default=8765)
    commands.add_parser("claim")
    complete = commands.add_parser("finish")
    complete.add_argument("id", type=int)
    complete.add_argument("receipt")
    complete.add_argument("status", choices=("done", "failed", "blocked"))
    complete.add_argument("--detail", default="")
    args = parser.parse_args()
    try:
        actions = read_actions(args.actions)
        if args.command == "serve":
            if not 1 <= args.port <= 65535:
                raise ValueError("invalid port")
            serve(args.state, actions, args.port)
        else:
            with closing(open_db(args.state)) as db:
                if args.command == "claim":
                    print(json.dumps(claim(db, actions)))
                else:
                    finish(db, args.id, args.receipt, args.status, args.detail[:500])
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"pstack board: {error}\n")
    except KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
