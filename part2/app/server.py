"""HTTP API for the lab queue.

Bodies are plain text, not JSON:
  GET  /health                  200  ok
  POST /join   {"name": "..."}  200  ticket number, or 400 if the name is rejected
  POST /next                    200  name, or 404 empty

Listen on PORT (default 8000). The queue file is DATA_DIR/queue.txt
(DATA_DIR defaults to /data). main() must bind 0.0.0.0 so the published
port is reachable. serve() must use the host it is given.
"""

import json
import os
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app.queue import join, take


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, queue_path: Path, **kwargs):
        self.queue_path = queue_path
        super().__init__(*args, **kwargs)

    def _reply(self, status: int, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._reply(200, "ok")
        else:
            self._reply(404, "not found")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)  # always read the body
        if self.path == "/join":
            try:
                data = json.loads(raw.decode("utf-8"))
                name = data["name"]
                if not isinstance(name, str):
                    raise TypeError("name must be a string")
                ticket = join(self.queue_path, name)
            except (ValueError, KeyError, TypeError):
                self._reply(400, "bad request")
                return
            self._reply(200, str(ticket))
        elif self.path == "/next":
            try:
                self._reply(200, take(self.queue_path))
            except LookupError:
                self._reply(404, "empty")
        else:
            self._reply(404, "not found")


def serve(host: str, port: int, data_dir: str) -> None:
    """Listen until the process is stopped. Use join and take from app.queue."""
    os.makedirs(data_dir, exist_ok=True)
    queue_path = Path(data_dir) / "queue.txt"
    handler = partial(Handler, queue_path=queue_path)
    ThreadingHTTPServer((host, port), handler).serve_forever()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    data_dir = os.environ.get("DATA_DIR", "/data")
    serve("0.0.0.0", port, data_dir)


if __name__ == "__main__":
    main()
