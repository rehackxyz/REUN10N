#!/usr/bin/env python3
"""netscaler-ish gateway 14.1 — the appliance side of CVE-2025-5777.

The login handler copies the request body into a fixed buffer and answers with
`Initialized=0` followed by the buffer *including whatever was already in it*.
In the appliance that "whatever" is recent heap: session cookies, AAA tickets,
configuration strings. Here it is a small pool we rotate on every request, so a
handful of malformed POSTs are enough to scrape a live admin cookie.

Two more bugs make the scraped cookie worth having: the gateway accepts a
session cookie from any source address, and /admin/export trusts the session's
tenant scope without checking which tenant was asked for.
"""
import http.server
import json
import os
import re
import secrets
import socketserver
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyui import page

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
FLAG = "/nsconfig/flag"
ADMIN_TOKEN = secrets.token_hex(16)
POOL = bytearray()
LOCK = threading.Lock()

TENANTS = {
    "1": {"name": "ops-internal", "tier": "gold"},
    "2": {"name": "field-services", "tier": "silver"},
    "3": {"name": "acquisition-due-diligence", "tier": "restricted"},
}


def rotate(chunk: bytes) -> None:
    """Keep the most recent ~512 bytes of 'heap', like a busy appliance."""
    global POOL
    with LOCK:
        POOL.extend(chunk)
        if len(POOL) > 512:
            del POOL[: len(POOL) - 512]


def login_page(note: str = "") -> bytes:
    body = f"""
<div class="page-head"><h1>NetScaler Gateway</h1>
<p>Version 14.1-43.56 · ns-adc-01</p></div>
{f'<div class="alert bad"><span>!</span><div>{note}</div></div>' if note else ''}
<div class="grid">
  <div class="card"><h2>Sign in</h2>
    <form method="post" action="/p/u/doAuthentication.do">
      <div class="field"><label for="login">User name</label>
        <input id="login" name="login" autocomplete="off"></div>
      <div class="field"><label for="passwd">Password</label>
        <input id="passwd" name="passwd" type="password"></div>
      <div class="actions"><button type="submit">Log On</button></div>
    </form>
    <p class="hint">POST /p/u/doAuthentication.do</p>
  </div>
  <div class="card"><h2>AAA</h2>
    <dl class="kv"><dt>Session</dt><dd class="mono">cookie NSC_AAA</dd>
    <dt>Policy</dt><dd>default-sso</dd><dt>Tenants</dt><dd>3 configured</dd></dl>
    <p class="hint">Admin console: <code>/admin/tenants</code>, <code>/admin/export?tenant=N</code></p>
  </div>
</div>
"""
    return page("Sign in", body, brand="NetScaler", sub="gateway", mark="NS",
                nav=[["Gateway", "/"]], right='<span class="badge warn">14.1</span>',
                foot="ns-adc-01 · build 43.56")


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "NSGW14.1"

    def _send(self, code, body: bytes, ctype="text/html; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _leak(self):
        """The overread: buffer contents past the copied body."""
        with LOCK:
            return bytes(POOL[-256:])

    def do_GET(self):
        path = self.path.split("?")[0]
        if path.startswith("/ui/"):
            f = os.path.join(UI, os.path.basename(path))
            if os.path.isfile(f):
                ctype = "text/css" if f.endswith(".css") else "application/javascript"
                with open(f, "rb") as fh:
                    return self._send(200, fh.read(), ctype)
            return self._send(404, b"not found", "text/plain")

        if path == "/":
            rotate(b"GET / HTTP/1.1; Accept: text/html; ")
            return self._send(200, login_page())

        cookie = self.headers.get("cookie", "")
        m = re.search(r"NSC_AAA=([0-9a-f]{32})", cookie)
        authed = bool(m and m.group(1) == ADMIN_TOKEN)

        if path == "/admin/tenants":
            if not authed:
                return self._send(302, b"", "text/plain", {"Location": "/"})
            rows = "".join(
                f"<tr><td class='mono'>{tid}</td><td>{t['name']}</td><td>{t['tier']}</td>"
                f"<td><a href='/admin/export?tenant={tid}'>export</a></td></tr>"
                for tid, t in TENANTS.items())
            body = f"""<div class="page-head"><h1>Tenants</h1>
<p>Session scope: tenant 1 (ops-internal)</p></div>
<div class="card"><table class="compact"><thead><tr><th>id</th><th>name</th>
<th>tier</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>"""
            return self._send(200, page("Tenants", body, brand="NetScaler", sub="gateway",
                                        mark="NS", nav=[["Gateway", "/"]],
                                        right='<span class="badge ok">admin</span>',
                                        foot="ns-adc-01"))

        if path == "/admin/export":
            if not authed:
                return self._send(302, b"", "text/plain", {"Location": "/"})
            tenant = (self.path.split("tenant=") + ["1"])[1].split("&")[0] if "tenant=" in self.path else "1"
            if tenant == "3":
                with open(FLAG) as fh:
                    cfg = fh.read().strip()
            else:
                cfg = f"tenant={tenant}; mode=active; aaa=default"
            return self._send(200, page("Export", f"<div class='page-head'><h1>Export</h1>"
                                        f"<p>tenant {tenant}</p></div><div class='card'>"
                                        f"<pre>{cfg}</pre></div>",
                                        brand="NetScaler", sub="gateway", mark="NS",
                                        foot="ns-adc-01"), "text/html; charset=utf-8")

        self._send(404, login_page("Unknown resource"))

    def do_POST(self):
        path = self.path.split("?")[0]
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        text = body.decode("latin-1")

        if path != "/p/u/doAuthentication.do":
            return self._send(404, login_page("Unknown resource"))

        # a pair with no '=' leaves the buffer half-filled: the appliance then
        # answers with everything after the copy, which is stale heap
        pairs = [p for p in text.split("&") if p]
        malformed = any("=" not in p for p in pairs) or text.strip() == "login"

        if malformed:
            leaked = self._leak()
            payload = b"Initialized=0\r\n" + leaked
            rotate(b"POST /p/u/doAuthentication.do; NSC_AAA=" + ADMIN_TOKEN.encode() + b"; ")
            return self._send(200, payload, "text/plain")

        # well-formed login: issue a guest cookie and put it in the pool too
        token = secrets.token_hex(16)
        rotate(f"POST login; NSC_AAA={token}; user=guest; ".encode())
        resp = ("Initialized=1\r\nNSC_AAA=" + token + "; path=/\r\n")
        return self._send(200, resp.encode(), "text/plain",
                          {"Set-Cookie": f"NSC_AAA={token}; Path=/"})

    def log_message(self, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), a[0] % a[1:]))


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    rotate(b"nsconfig: aaa=default sso=on; NSC_AAA=" + ADMIN_TOKEN.encode() + b"; ")
    port = int(os.environ.get("PORT", "8110"))
    with socketserver.ThreadingTCPServer(("0.0.0.0", port), Handler) as httpd:
        print(f"netscaler-ish listening on {port} (admin token seeded)", flush=True)
        httpd.serve_forever()
