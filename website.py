
"""Serve the single-page simulator on localhost. Run with python website.py."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from simulation import DEMO, OPCODES, simulate

WEB = Path(__file__).with_name("web")

ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript")
}


class Handler(BaseHTTPRequestHandler):

    def send(self, status, content, mime):

        self.send_response(status)

        self.send_header(
            "Content-Type",
            f"{mime}; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(content))
        )

        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, obj):

        self.send(
            status,
            json.dumps(obj).encode(),
            "application/json"
        )

    def do_GET(self):

        if self.path == "/api/config":

            self.send_json(200, {
                "demo": DEMO,
                "opcodes": list(OPCODES)
            })

        elif self.path in ASSETS:

            name, mime = ASSETS[self.path]

            self.send(
                200,
                (WEB / name).read_bytes(),
                mime
            )

        else:

            self.send_error(404)

    def do_POST(self):

        if self.path != "/api/simulate":

            self.send_error(404)
            return

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 65536:
                raise ValueError(
                    "Request must contain at most 64 KiB."
                )

            payload = json.loads(
                self.rfile.read(length)
            )

            if not isinstance(payload, dict):
                raise ValueError(
                    "Expected a simulation request."
                )

            self.send_json(200, {
                "frames": simulate(payload)
            })

        except ValueError as error:

            self.send_json(400, {
                "error": str(error)
            })


if __name__ == "__main__":

    with ThreadingHTTPServer(
        ("127.0.0.1", 8000),
        Handler
    ) as server:

        print(
            "CPU Simulator · http://127.0.0.1:8000",
            flush=True
        )

        try:
            server.serve_forever()

        except KeyboardInterrupt:
            pass
