#!/usr/bin/env python3
"""flowbench 1.2 — a tiny stand-in for the node-graph tool of CVE-2025-3248.

The upstream product exposes POST /api/v1/validate/code so the editor can check
a component before saving it. It compiles and executes the submitted source in
process, and (before 1.3.0) the route was never behind the auth dependency, so
anyone who could reach the port could run Python on the server.

This build keeps both halves of that story: the endpoint is unauthenticated, and
the only defence is a substring blocklist.
"""
import http.server
import io
import json
import os
import contextlib
import socketserver
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyui import page

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
FLAG = "/opt/flowbench/flag"
BANNED = ["import", "open(", "exec(", "eval(", "subprocess", "socket", "os.system"]


def validate(code: str) -> dict:
    """Mirror upstream: compile, then exec so the editor sees the output."""
    hits = [b for b in BANNED if b in code]
    if hits:
        return {"valid": False, "error": f"disallowed token(s): {', '.join(hits)}"}
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<validate>", "exec"), {"__builtins__": __builtins__})
    except Exception as e:                      # traceback text is returned too
        return {"valid": False, "error": f"{type(e).__name__}: {e}"}
    out = buf.getvalue()
    return {"valid": True, "output": out} if out else {"valid": True}


def home() -> bytes:
    body = """
<div class="page-head"><h1>flowbench</h1>
<p>Validate a component before you drop it on the canvas.</p></div>
<div class="alert warn"><span>!</span><div>Running <b>1.2.0</b>. Code validation is
open to the internal network only — the auth dependency lands in 1.3.</div></div>
<div class="grid">
  <div class="card"><h2>Component source</h2>
    <form id="v" method="post" action="/api/v1/validate/code">
      <div class="field"><textarea name="code" rows="12" spellcheck="false">def build(topic: str):
    print(f"drafting: {topic}")
    return {"topic": topic}</textarea></div>
      <div class="actions"><button type="submit">Validate</button>
      <span class="hint" style="margin:0">POST /api/v1/validate/code</span></div>
    </form>
  </div>
  <div class="card"><h2>Docs</h2>
    <p class="small">Validation compiles the source and runs it so the editor can show
      captured output. The output of a successful run is returned in
      <code>output</code>.</p>
    <p class="hint">The pipeline config lives at <code>/opt/flowbench/flag</code>; the
      editor never needs it.</p>
  </div>
</div>
<script>
document.getElementById("v").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const r = await fetch("/api/v1/validate/code", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({code: ev.target.code.value})
  });
  const j = await r.json();
  ev.target.insertAdjacentHTML("afterend",
    '<div class="card" id="out"><h2>Result</h2><pre>' +
    (j.error || j.output || "ok (no output)").replace(/[&<>]/g, c =>
      ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c])) + "</pre></div>");
});
</script>
"""
    return page("Editor", body, brand="flowbench", sub="node editor", mark="fb",
                nav=[["Editor", "/"], ["Docs", "/docs"]], active="/",
                right='<span class="badge warn">unauthenticated</span>',
                foot="flowbench 1.2.0")


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "flowbench/1.2.0"

    def _send(self, code: int, body: bytes, ctype: str = "application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, home(), "text/html; charset=utf-8")
        if path == "/docs":
            body = ('<div class="page-head"><h1>Docs</h1><p>Component validation</p></div>'
                    '<div class="card"><h2>POST /api/v1/validate/code</h2>'
                    '<pre>{"code": "def build(x):\\n    return x"}</pre>'
                    '<p class="hint">Returns {"valid": true, "output": "..."} on success.</p>'
                    '</div>')
            return self._send(200, page("Docs", body, brand="flowbench", sub="node editor",
                                        mark="fb", nav=[["Editor", "/"], ["Docs", "/docs"]],
                                        active="/docs", foot="flowbench 1.2.0"),
                              "text/html; charset=utf-8")
        if path.startswith("/ui/"):
            f = os.path.join(UI, os.path.basename(path))
            if os.path.isfile(f):
                ctype = "text/css" if f.endswith(".css") else "application/javascript"
                with open(f, "rb") as fh:
                    return self._send(200, fh.read(), ctype)
        self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        if self.path.split("?")[0] != "/api/v1/validate/code":
            return self._send(404, b'{"error":"not found"}')
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n)
        try:
            code = json.loads(raw.decode() or "{}").get("code", "")
        except Exception:
            code = ""
        if not isinstance(code, str):
            return self._send(422, b'{"valid": false, "error": "code must be a string"}')
        self._send(200, json.dumps(validate(code)).encode())

    def log_message(self, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), a[0] % a[1:]))


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    port = int(os.environ.get("PORT", "8107"))
    with socketserver.ThreadingTCPServer(("0.0.0.0", port), Handler) as httpd:
        print(f"flowbench listening on {port}", flush=True)
        httpd.serve_forever()
