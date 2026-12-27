#!/usr/bin/env python3
"""nimbus-gateway — hands out the vault flag when a valid recovery code is
presented. Tiny stdlib server."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/":
            self._send(200, {
                "service": "nimbus-gateway",
                "usage": "POST /unseal  {\"recovery\": \"<code>\"}",
            })
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/unseal":
            self._send(404, {"error": "not found"})
            return
        n = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(n) if n else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            self._send(400, {"error": "bad json"})
            return
        rec = str(body.get("recovery", "")).strip()
        if rec == CFG["code"]:
            self._send(200, {"flag": CFG["flag"]})
        else:
            self._send(403, {"error": "unknown recovery code"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8124"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
