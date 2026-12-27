#!/usr/bin/env python3
"""Build the handout: one genuinely signed assertion for a normal user.

Run inside the image (the signing key is derived from the same constant the
service uses, so nothing secret is shipped).
"""
import base64, hashlib, hmac, os, pathlib, sys

SECRET = b"sso-gateway-signing-key-2026"
ASSERTION = (
    '<saml:Assertion ID="a1" IssueInstant="2026-11-04T09:12:00Z" Version="2.0" '
    'xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion">'
    '<saml:Issuer>https://idp.paperdesk.local/</saml:Issuer>'
    '<saml:Subject><saml:NameID>intern@paperdesk.local</saml:NameID>'
    '<saml:SubjectConfirmation Method="urn:oasis:names:tc:SAML:2.0:cm:bearer"/>'
    '</saml:Subject></saml:Assertion>'
)
# the strict parser hashes ET.tostring() of the referenced element, so build the
# exact bytes it will produce (self-closing tags normalised the same way)
import xml.etree.ElementTree as ET
elem = ET.fromstring(ASSERTION)
body = ET.tostring(elem, encoding="utf-8")
digest = hashlib.sha256(body).hexdigest()
mac = hmac.new(SECRET, digest.encode(), hashlib.sha256).hexdigest()

doc = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol" '
    'xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="2.0">'
    + ASSERTION +
    '<Signature xmlns="http://www.w3.org/2000/09/xmldsig#">'
    '<Reference URI="#a1"/><DigestValue>' + digest + '</DigestValue>'
    '<SignatureValue>' + mac + '</SignatureValue></Signature>'
    '</samlp:Response>'
)
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "valid_response.b64")
out.write_text(base64.b64encode(doc.encode()).decode() + "\n")
print(f"wrote {out} ({len(doc)} bytes, user intern@paperdesk.local)")
