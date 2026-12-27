#!/usr/bin/env python3
"""sso-gateway — the relying party from CVE-2025-25291 / CVE-2025-25292.

The library uses two XML parsers for two jobs:

  * signature checking goes through a namespace-aware parser that resolves the
    `<Reference URI="#id">` and hashes exactly that element;
  * identity extraction goes through a lenient scan that takes the last NameID
    in the document, because "the assertion" is whatever the regex finds.

A document where those two disagree about which Assertion is "the" assertion is
a signature-wrapping attack. The signature is genuine, the bytes it covers are
untouched, and the identity comes from somewhere else.

The signature primitive here is HMAC-SHA256 over the element digest rather than
XMLDSig, so the handout stays self-contained; the bug is the differential, not
the primitive.
"""
import base64
import hashlib
import hmac
import http.server
import os
import re
import socketserver
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyui import page

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
FLAG = "/srv/sso/flag"
SECRET = b"sso-gateway-signing-key-2026"     # the SP's own key, not shipped

NS = {"saml": "urn:oasis:names:tc:SAML:2.0:assertion",
      "ds": "urn:oasis:names:tc:SAML:2.0:protocol"}


def verify(xml: bytes) -> tuple[bool, str]:
    """Strict path: resolve the Reference URI, hash that element, check the MAC."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as e:
        return False, f"malformed XML: {e}"

    sig = None
    for el in root.iter():
        if el.tag.endswith("Signature"):
            sig = el
            break
    if sig is None:
        return False, "no Signature element"

    uri = digest = value = None
    for el in sig.iter():
        if el.tag.endswith("Reference"):
            uri = el.get("URI", "")
        elif el.tag.endswith("DigestValue"):
            digest = (el.text or "").strip()
        elif el.tag.endswith("SignatureValue"):
            value = (el.text or "").strip()
    if not (uri and digest and value):
        return False, "incomplete Signature"

    target_id = uri.lstrip("#")
    signed = None
    for el in root.iter():
        if el.get("ID") == target_id or el.get("Id") == target_id:
            signed = el
            break
    if signed is None:
        return False, f"Reference {uri} does not resolve"

    body = ET.tostring(signed, encoding="utf-8")
    if hashlib.sha256(body).hexdigest() != digest:
        return False, "digest mismatch"
    want = hmac.new(SECRET, digest.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, value):
        return False, "bad signature"
    return True, "ok"


def identity(xml: bytes) -> tuple[str, str]:
    """Lenient path: the last NameID anywhere in the document wins."""
    ids = re.findall(rb"<(?:\w+:)?NameID[^>]*>([^<]+)</(?:\w+:)?NameID>", xml)
    if not ids:
        return "", "no NameID"
    return ids[-1].decode("utf-8", "replace").strip(), f"{len(ids)} NameID(s) found"


def home() -> bytes:
    body = """
<div class="page-head"><h1>Single sign-on</h1>
<p>sso-gateway · relying party for the paperdesk tenant</p></div>
<div class="card">
  <h2>Sign in with SAML</h2>
  <p class="small">The identity provider signs an assertion; this service verifies it and
    then reads the subject from the assertion.</p>
  <form method="post" action="/saml/acs">
    <div class="field"><label for="r">SAMLResponse (base64)</label>
      <textarea id="r" name="SAMLResponse" rows="10" placeholder="PHNhbWxwOlJlc3BvbnNl..."></textarea></div>
    <div class="actions"><button type="submit">Continue</button></div>
  </form>
  <p class="hint">Metadata: <a href="/saml/metadata">/saml/metadata</a></p>
</div>
"""
    return page("Sign in", body, brand="sso-gateway", sub="relying party", mark="sso",
                nav=[["Sign in", "/"], ["Metadata", "/saml/metadata"]], active="/",
                foot="sso-gateway · paperdesk tenant")


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "sso-gateway"

    def _send(self, code, body: bytes, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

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
            return self._send(200, home())
        if path == "/saml/metadata":
            meta = ('<?xml version="1.0"?><EntityDescriptor xmlns="urn:oasis:names:tc:SAML:2.0:metadata"'
                    ' entityID="https://sso-gateway.local/metadata">'
                    '<SPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol">'
                    '<AssertionConsumerService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"'
                    ' Location="https://sso-gateway.local/saml/acs" index="0"/>'
                    '</SPSSODescriptor></EntityDescriptor>')
            return self._send(200, meta.encode(), "application/xml")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path.split("?")[0] != "/saml/acs":
            return self._send(404, b"not found", "text/plain")
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode("latin-1")
        m = re.search(r"SAMLResponse=([^&]+)", raw)
        try:
            xml = base64.b64decode(m.group(1).replace("%2B", "+").replace("%3D", "=")
                                   .replace("%2F", "/") if m else "")
        except Exception:
            xml = b""
        if not xml:
            return self._send(400, page("Sign in", "<div class='alert bad'><span>!</span>"
                                        "<div>No SAMLResponse.</div></div>",
                                        brand="sso-gateway", sub="relying party", mark="sso"))

        ok, why = verify(xml)
        who, how = identity(xml)
        print(f"[acs] verify={ok} ({why}) identity={who!r} ({how})", flush=True)

        if not ok:
            body = (f"<div class='page-head'><h1>Assertion rejected</h1></div>"
                    f"<div class='alert bad'><span>!</span><div>{why}</div></div>")
            return self._send(403, page("Rejected", body, brand="sso-gateway",
                                        sub="relying party", mark="sso"))

        if who == "admin@paperdesk.local":
            with open(FLAG) as fh:
                flag = fh.read().strip()
            body = (f"<div class='page-head'><h1>Signed in as admin</h1>"
                    f"<p>administrator · paperdesk tenant</p></div>"
                    f"<div class='alert ok'><span>✔</span><div>Assertion verified.</div></div>"
                    f"<div class='card'><h2>Tenant secret</h2><pre>{flag}</pre></div>")
            return self._send(200, page("Welcome", body, brand="sso-gateway",
                                        sub="relying party", mark="sso",
                                        right='<span class="badge ok">admin</span>'))

        body = (f"<div class='page-head'><h1>Signed in</h1><p>{who}</p></div>"
                f"<div class='alert warn'><span>!</span><div>This account is not an "
                f"administrator.</div></div>")
        return self._send(200, page("Welcome", body, brand="sso-gateway",
                                    sub="relying party", mark="sso"))

    def log_message(self, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), a[0] % a[1:]))


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    port = int(os.environ.get("PORT", "8111"))
    with socketserver.ThreadingTCPServer(("0.0.0.0", port), Handler) as httpd:
        print(f"sso-gateway listening on {port}", flush=True)
        httpd.serve_forever()
