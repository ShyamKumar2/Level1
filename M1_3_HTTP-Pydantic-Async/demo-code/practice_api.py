"""A small practice web API for this pack: an online store's orders and support tickets.

It runs on your own laptop, so every example works without the internet and gives the same answers.
In a notebook:
    from practice_api import start_api
    BASE = start_api()          # "http://127.0.0.1:8765", started in the background
In a terminal (optional):
    python practice_api.py      # then open http://127.0.0.1:8765/orders/A1001 in a browser

Endpoints
    GET  /health                      {"status": "ok"}
    GET  /orders/{order_id}           one order, or 404
    GET  /orders?status=..&limit=..   a list of orders
    POST /tickets                     create a ticket; needs the header  Authorization: Bearer practice-key-123
    GET  /echo   POST /echo           shows what your request looked like when it arrived
    GET  /status/{code}               answers with that status code
    GET  /slow?seconds=2&id=..        waits, then answers (for timeouts and async)
    GET  /flaky?key=..                fails with 503 twice for each key, then works (for retries)
    GET  /limited?key=..              allows 3 calls per 2 seconds for each key, then 429 (rate limits)
    GET  /stats   POST /stats/reset   how many /slow requests were running at the same time
"""
import json
import re
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

API_KEY = "practice-key-123"
DATA = Path(__file__).parent / "data"
ORDERS = {o["order_id"]: o for o in json.loads((DATA / "orders.json").read_text())}

_lock = threading.Lock()
_flaky = {}
_limited = {}
_slow = {"in_flight": 0, "peak": 0, "served": 0}
_next_ticket = [5001]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"          # keep connections open, like real servers
    server_version = "PracticeAPI/1.0"
    wbufsize = 64 * 1024                   # send headers and body in one piece
    disable_nagle_algorithm = True

    def log_message(self, *args):          # keep the notebook output clean
        pass

    # ---------------------------------------------------------------- helpers
    def send(self, status, body, headers=None):
        data = json.dumps(body, indent=None).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def body_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if not raw:
            return None, None
        try:
            return json.loads(raw), None
        except json.JSONDecodeError as err:
            return None, str(err)

    # ---------------------------------------------------------------- GET
    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        path = url.path.rstrip("/") or "/"
        if path == "/health":
            return self.send(200, {"status": "ok"})
        if path == "/orders":
            rows = [o for o in ORDERS.values() if "status" not in q or o["status"] == q["status"]]
            limit = int(q.get("limit", 10))
            return self.send(200, {"count": len(rows), "orders": rows[:limit]})
        m = re.fullmatch(r"/orders/([^/]+)", path)
        if m:
            order = ORDERS.get(m.group(1))
            return self.send(200, order) if order else self.send(404, {"detail": f"order {m.group(1)} not found"})
        if path == "/echo":
            return self.send(200, self.echo(None))
        m = re.fullmatch(r"/status/(\d{3})", path)
        if m:
            code = int(m.group(1))
            return self.send(code, {"status": code, "detail": "you asked for this status code"})
        if path == "/slow":
            return self.slow(float(q.get("seconds", 2)), q.get("id"))
        if path == "/flaky":
            key = q.get("key", "default")
            with _lock:
                _flaky[key] = _flaky.get(key, 0) + 1
                n = _flaky[key]
            if n <= 2:
                return self.send(503, {"detail": "temporarily unavailable, try again", "attempt": n})
            return self.send(200, {"ok": True, "attempt": n})
        if path == "/limited":
            key = q.get("key", "default")
            now = time.monotonic()
            with _lock:
                calls = [t for t in _limited.get(key, []) if now - t < 2.0]
                allowed = len(calls) < 3
                if allowed:
                    calls.append(now)
                _limited[key] = calls
            if not allowed:
                return self.send(429, {"detail": "too many requests"}, {"Retry-After": "1"})
            return self.send(200, {"ok": True, "calls_in_window": len(calls)})
        if path == "/stats":
            with _lock:
                return self.send(200, dict(_slow))
        return self.send(404, {"detail": f"no endpoint {path}"})

    def slow(self, seconds, rid):
        with _lock:
            _slow["in_flight"] += 1
            _slow["peak"] = max(_slow["peak"], _slow["in_flight"])
        try:
            time.sleep(min(seconds, 30))
        finally:
            with _lock:
                _slow["in_flight"] -= 1
                _slow["served"] += 1
        return self.send(200, {"id": rid, "waited_seconds": seconds})

    def echo(self, body):
        url = urlparse(self.path)
        keep = ("host", "user-agent", "accept", "content-type", "content-length", "authorization", "x-request-id")
        return {"method": self.command, "path": url.path, "query": {k: v[0] for k, v in parse_qs(url.query).items()},
                "headers": {k.lower(): v for k, v in self.headers.items() if k.lower() in keep}, "json": body}

    # ---------------------------------------------------------------- POST
    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        data, err = self.body_json()
        if path == "/echo":
            return self.send(200, self.echo(data))
        if path == "/stats/reset":
            with _lock:
                _slow.update(in_flight=0, peak=0, served=0)
            return self.send(200, dict(_slow))
        if path == "/tickets":
            if self.headers.get("Authorization") != f"Bearer {API_KEY}":
                return self.send(401, {"detail": "missing or wrong API key"})
            if err:
                return self.send(400, {"detail": f"body is not valid JSON: {err}"})
            if not isinstance(data, dict):
                return self.send(400, {"detail": "send a JSON object"})
            problems = []
            for field in ("subject", "body", "email"):
                if not isinstance(data.get(field), str) or not data.get(field).strip():
                    problems.append({"field": field, "problem": "required text"})
            if isinstance(data.get("email"), str) and "@" not in data["email"]:
                problems.append({"field": "email", "problem": "must contain @"})
            if data.get("priority", "normal") not in ("low", "normal", "high"):
                problems.append({"field": "priority", "problem": "must be low, normal or high"})
            if problems:
                return self.send(422, {"detail": problems})
            with _lock:
                tid = f"T-{_next_ticket[0]}"
                _next_ticket[0] += 1
            return self.send(201, {"ticket_id": tid, "status": "open", "priority": data.get("priority", "normal"),
                                   "received_at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                             {"Location": f"/tickets/{tid}"})
        return self.send(404, {"detail": f"no endpoint {path}"})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128               # many async clients may connect at once


_server = {}


def start_api(port=8765):
    """Start the practice API in a background thread (once) and return its base URL."""
    base = f"http://127.0.0.1:{port}"
    if port in _server:
        return base
    try:
        srv = Server(("127.0.0.1", port), Handler)
    except OSError:                       # already running (another notebook or a terminal)
        return base
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _server[port] = srv
    return base


if __name__ == "__main__":
    print("Practice API on http://127.0.0.1:8765  (Ctrl+C to stop)")
    Server(("127.0.0.1", 8765), Handler).serve_forever()
