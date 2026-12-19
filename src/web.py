"""Simple web server for the Policy Assistant UI."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from src.orchestrator import run

HTML_PATH = Path(__file__).with_name("index.html")
CSS_PATH = Path(__file__).with_name("styles.css")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/styles.css":
            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write(CSS_PATH.read_bytes())
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PATH.read_bytes())

    def do_POST(self):
        if self.path != "/ask":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        question = body.get("question", "").strip()
        result = run(question)
        payload = json.dumps(result).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Policy Assistant UI running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
