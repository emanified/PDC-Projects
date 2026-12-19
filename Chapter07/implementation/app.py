"""
Chapter 7 Project: Food Delivery in the Cloud
---------------------------------------------
The HTTP front door of the app. It runs inside a Docker container and passes
each order to a serverless function.

  GET  /              web page (presentation tier)
  GET  /health        used by Docker to check the container
  GET  /orders/<id>   one order
  GET  /metrics       instances, cold starts and cost of every function
  POST /orders        {"customer": "Sara", "items": ["Pizza"]}

Run:  docker compose up --build      (or without Docker: python app.py)
"""
import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import database
import functions
from platform_sim import Platform

PAGE = Path(__file__).parent / "index.html"
MAX_BODY = 10_000
platform = Platform()
platform.deploy(functions.place_order, memory_mb=256)
platform.deploy(functions.notify_restaurant, trigger="order.created")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128              # many customers may connect at once


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, content_type="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/health":
            self.reply(200, {"status": "ok"})
        elif self.path == "/metrics":
            self.reply(200, platform.report())
        elif self.path.startswith("/orders/"):
            order = database.get_order(self.path.removeprefix("/orders/"))
            self.reply(200 if order else 404, order or {"error": "no such order"})
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/orders":
            return self.reply(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= MAX_BODY:
                raise ValueError("the request body is empty or too large")
            event = json.loads(self.rfile.read(size))
            if not isinstance(event, dict):
                raise ValueError("expected a JSON object")
            self.reply(201, platform.invoke("place_order", event))
        except ValueError as error:       # also covers invalid JSON
            self.reply(400, {"error": str(error)})
        except Exception as error:        # always answer the customer
            print(f"order failed: {error!r}", flush=True)
            self.reply(500, {"error": "the order could not be saved"})

    def log_message(self, *args):
        pass                              # keep the container log short


def main():
    database.create_tables()
    # "docker stop" sends SIGTERM: leave cleanly instead of being killed
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 8000))
    print(f"Food delivery app on http://localhost:{port}", flush=True)
    try:
        Server((host, port), Handler).serve_forever()
    except KeyboardInterrupt:
        print("Stopped")


if __name__ == "__main__":
    main()
