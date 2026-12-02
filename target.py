"""
target.py - SIS 4 load-test target (modified from the Week 12 practice server).

Run it:   python target.py
It listens on http://127.0.0.1:8000  (localhost only - never expose it)

Changes from the practice version (see README "What I changed"):
  1. WORKERS raised from 5 to 10 (a bigger "connection pool").
  2. Service time now depends on the endpoint:
       /items, /items/<id>   -> 0.05 s   (same as the practice server)
       /search               -> 0.20 s   (deliberately 4x slower, like an
                                          un-indexed DB query)
  3. Unknown paths return 404 so a typo in the locustfile shows as errors
     instead of silently being counted as successes.
All endpoints share the same pool of WORKERS, so the slow endpoint
steals capacity from the fast ones - exactly like a real shared DB pool.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 10                 # requests processed at once (the "pool size")
FAST_SECONDS = 0.05          # /items and /items/<id>
SLOW_SECONDS = 0.20          # /search - deliberately slow

gate = threading.Semaphore(WORKERS)


def service_time(path: str):
    """Return how long a request for `path` takes, or None for 404."""
    route = path.split("?", 1)[0]
    if route == "/items" or route.startswith("/items/"):
        return FAST_SECONDS
    if route == "/search":
        return SLOW_SECONDS
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        seconds = service_time(self.path)
        if seconds is None:
            self._send(404, {"ok": False, "error": "not found"})
            return
        with gate:                      # only WORKERS get through at a time
            time.sleep(seconds)
            self._send(200, {"ok": True, "path": self.path})

    def log_message(self, *args):
        pass                            # quiet - watch Locust instead


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8000")
    print(f"workers: {WORKERS}, fast endpoints {FAST_SECONDS} s, "
          f"/search {SLOW_SECONDS} s")
    print("capacity depends on the request mix - see PREDICTION.md")
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    server.daemon_threads = True
    server.serve_forever()
