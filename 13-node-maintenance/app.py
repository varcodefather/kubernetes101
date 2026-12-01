import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

POD = os.environ.get("HOSTNAME", "unknown")
NODE = os.environ.get("NODE_NAME", "unknown")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status = 200
        if self.path == "/ready":
            body, mime = "ready\n", "text/plain"
        elif self.path == "/identity":
            body, mime = json.dumps({"pod": POD, "node": NODE}), "application/json"
        elif self.path == "/":
            body = ("<!doctype html><meta charset=utf-8><title>Node maintenance</title>"
                    "<style>body{font:28px system-ui;background:#101923;color:#edf4f8;"
                    "margin:70px}h1{color:#31ceb2}code{color:#ffe577}</style>"
                    "<h1>Node maintenance lab</h1><p>Serving Pod: <code>"
                    + html.escape(POD) + "</code></p><p>Worker: <code>"
                    + html.escape(NODE) + "</code></p>")
            mime = "text/html"
        else:
            status, body, mime = 404, "not found\n", "text/plain"
        raw = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
