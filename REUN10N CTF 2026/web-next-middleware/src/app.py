#!/usr/bin/env python3
"""atlas — a small dashboard app that mirrors the Next.js middleware auth model
of CVE-2025-29927.

`middleware()` runs before the route and is the only thing standing between an
anonymous visitor and /dashboard. The framework lets a request skip middleware
when it claims to be a sub-request of itself (the `x-middleware-subrequest`
header), because middleware that fetches its own routes would otherwise recurse.

After the bypass you still need the second bug: the export route decides who is
"internal" from `x-forwarded-for`, which the client controls.
"""
import http.server
import json
import os
import socketserver
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyui import page

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
FLAG = "/srv/atlas/flag"
MIDDLEWARE_ID = "middleware"          # src/middleware.ts


def middleware(path: str, headers) -> bool:
    """Return True to allow. Auth check lives here, like the real advisory."""
    sub = headers.get("x-middleware-subrequest", "")
    if MIDDLEWARE_ID in sub:              # <- the framework's recursion guard
        return True
    return headers.get("cookie", "").find("atlas_session=") >= 0


def is_internal(headers) -> bool:
    # "only our own load balancer calls this" — the client sets the header
    return headers.get("x-forwarded-for", "").split(",")[0].strip() == "127.0.0.1"


def dashboard() -> bytes:
    body = """
<div class="page-head"><h1>Workspace overview</h1>
<p>Signed in as <b>ops@atlas.local</b> · plan: team</p></div>
<div class="grid">
  <div class="card"><h2>Projects</h2>
    <table class="compact"><tbody>
      <tr><td>website</td><td><span class="badge ok">healthy</span></td></tr>
      <tr><td>billing</td><td><span class="badge ok">healthy</span></td></tr>
    </tbody></table></div>
  <div class="card"><h2>Data export</h2>
    <p class="small">Nightly exports are served by the internal route, callable only
      from the load balancer.</p>
    <pre>GET /api/internal/export</pre>
    <p class="hint">It checks the request came from 127.0.0.1.</p></div>
</div>
"""
    return page("Dashboard", body, brand="atlas", sub="workspace", mark="at",
                nav=[["Dashboard", "/dashboard"], ["Docs", "/docs"]], active="/dashboard",
                right='<span class="badge ok">ops</span>', foot="atlas · internal beta")


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "atlas"

    def _send(self, code: int, body: bytes, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/ui/" + os.path.basename(path) or path.startswith("/ui/"):
            f = os.path.join(UI, os.path.basename(path))
            if os.path.isfile(f):
                ctype = "text/css" if f.endswith(".css") else "application/javascript"
                with open(f, "rb") as fh:
                    return self._send(200, fh.read(), ctype)
            return self._send(404, b"not found", "text/plain")

        if path == "/":
            body = ('<div class="page-head"><h1>atlas</h1><p>Team workspace</p></div>'
                    '<div class="card"><h2>Sign in</h2>'
                    '<p class="small">SSO is required for the workspace. The dashboard is '
                    'reachable at <code>/dashboard</code> once you have a session.</p>'
                    '<div class="actions"><a class="btn" href="/dashboard">Open dashboard</a></div>'
                    '<p class="hint">Middleware checks the session before the route runs.</p>'
                    '</div>')
            return self._send(200, page("atlas", body, brand="atlas", sub="workspace",
                                        mark="at", nav=[["Dashboard", "/dashboard"]],
                                        foot="atlas · internal beta"), "text/html; charset=utf-8")

        if path == "/dashboard":
            if not middleware(path, self.headers):
                return self._send(307, b"", "text/plain")
            return self._send(200, dashboard(), "text/html; charset=utf-8")

        if path.startswith("/api/internal/"):
            if not middleware(path, self.headers):
                return self._send(401, json.dumps({"error": "unauthorized"}).encode())
            if not is_internal(self.headers):
                return self._send(403, json.dumps(
                    {"error": "internal only", "hint": "x-forwarded-for"}).encode())
            if path == "/api/internal/export":
                with open(FLAG) as fh:
                    return self._send(200, json.dumps({"export": fh.read().strip()}).encode())
            return self._send(404, json.dumps({"error": "no such export"}).encode())

        if path == "/api/me":
            return self._send(401, json.dumps({"error": "unauthorized"}).encode())

        return self._send(404, b'{"error":"not found"}')

    def log_message(self, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), a[0] % a[1:]))


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    port = int(os.environ.get("PORT", "8108"))
    with socketserver.ThreadingTCPServer(("0.0.0.0", port), Handler) as httpd:
        print(f"atlas listening on {port}", flush=True)
        httpd.serve_forever()
