import json
import os
import signal
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter(
    "http_requests_total",
    "Requests served, by method, route and status code.",
    ["method", "route", "code"],
)

DURATION = Histogram(
    "http_request_duration_seconds",
    "Time to answer a request, in seconds.",
    ["method", "route"],
)

ROUTES = {"/", "/healthz", "/notes", "/metrics"}


class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        start = time.perf_counter()
        path = self.path.split("?", 1)[0]

        if path == "/":
            greeting = os.environ.get("GREETING", "Hello, World!")
            code, body, ctype = 200, greeting.encode("utf-8"), "text/plain; charset=utf-8"
        elif path == "/healthz":
            code, body, ctype = 200, b"OK", "text/plain; charset=utf-8"
        elif path == "/notes":
            notes = ["купить молоко", "сделать домашку"]
            code = 200
            body = json.dumps(notes, ensure_ascii=False).encode("utf-8")
            ctype = "application/json; charset=utf-8"
        elif path == "/metrics":
            code, body, ctype = 200, generate_latest(), CONTENT_TYPE_LATEST
        else:
            code, body, ctype = 404, b"not found", "text/plain; charset=utf-8"

        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

        seconds = time.perf_counter() - start
        route = path if path in ROUTES else "unmatched"
        REQUESTS.labels("GET", route, str(code)).inc()
        DURATION.labels("GET", route).observe(seconds)
        print(
            json.dumps(
                {
                    "level": "info",
                    "msg": "request",
                    "method": "GET",
                    "route": route,
                    "status": code,
                    "duration_s": round(seconds, 4),
                }
            ),
            flush=True,
        )

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(0))
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), SimpleHandler)
    host, bound_port = server.server_address[:2]
    print(
        json.dumps(
            {"level": "info", "msg": f"notes service listening on {host}:{bound_port}"}
        ),
        flush=True,
    )
    server.serve_forever()
