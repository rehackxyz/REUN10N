# sso-gateway — solution

```
rectf26{p4rs3r_d1ff3r3nt14l_15_4n_4uth_byp4ss}
```

## 1. The service has two opinions

```
[acs] verify=True (ok) identity='intern@paperdesk.local' (1 NameID found)
```

Verification is namespace-aware: it reads `<Reference URI="#a1">`, finds the
element whose `ID` is `a1`, hashes exactly that element and checks the MAC.
Identity extraction is a lenient scan that takes the **last** `NameID` in the
document. Two parsers, two ideas of which assertion counts.

That is the ruby-saml bug class: CVE-2025-25291 and CVE-2025-25292 were both
"the library uses one parser to verify and another to read", which makes a
signature-wrapping attack work even though the signature is genuine.

## 2. Wrap the signature

Keep the signed assertion exactly as it is, and append a second one:

```xml
<Assertion ID="a1">…intern@paperdesk.local…</Assertion>   <!-- still signed -->
<Signature>…Reference URI="#a1"…</Signature>
<Assertion ID="a2"><NameID>admin@paperdesk.local</NameID></Assertion>
```

* the verifier resolves `#a1` and finds the untouched original: digest and MAC
  both pass;
* the identity scan finds two `NameID`s and takes the last: `admin`.

```
[*] as-is -> signed in, not admin
[*] wrapped response: 900 bytes (2 assertions, digest reference still #a1)
rectf26{p4rs3r_d1ff3r3nt14l_15_4n_4uth_byp4ss}
```

## 3. Why this is the interesting class of bug

A signature is only meaningful if *the thing you verify* is *the thing you use*.
Everything else follows:

| mistake | attack |
|---------|--------|
| verify one element, use another | signature wrapping (this challenge) |
| verify with parser A, read with parser B | parser differential (CVE-2025-25291/2) |
| trust the `ID` attribute to be unique | duplicate-id wrapping |
| check the signature, not the subject confirmation | replay, audience confusion |

The durable fix is to parse once: extract the assertion, verify *that object*,
and take the identity from the same object — never re-parse the raw document for
a second opinion. Libraries that hand you a DOM and a separate "get the name"
helper invite exactly this split.

## 4. Note on the primitive

The handout uses HMAC-SHA256 rather than XMLDSig so it stays self-contained: real
SAML needs canonicalisation (C14N), and the interesting part of this challenge is
the parser differential, not re-implementing enveloped signatures. The attack
shape is identical — in the real advisories the attacker also keeps the signed
node intact and adds one the verifier does not cover.

## 5. Reproducing

```bash
python3 src/gen.py dist/valid_response.b64    # sign a fresh handout
docker compose up -d --build                   # or: ./solution/run.sh
python3 solution/solve.py
```

## References

* GitHub Security Lab, GHSL-2024-329 / GHSL-2024-330, ruby-saml parser
  differential: <https://securitylab.github.com/advisories/GHSL-2024-329_GHSL-2024-330_ruby-saml>
* CVE-2025-25291 and CVE-2025-25292 records:
  <https://www.cve.org/CVERecord?id=CVE-2025-25291>,
  <https://www.cve.org/CVERecord?id=CVE-2025-25292>
* GitLab security release that shipped the fixes:
  <https://about.gitlab.com/releases/2025/03/12/patch-release-gitlab-17-9-2-released/>
* Somorovsky et al., *On Breaking SAML: Be Whoever You Want to Be* (USENIX
  Security 2012) — the signature-wrapping original:
  <https://www.usenix.org/system/files/conference/usenixsecurity12/sec12-final91.pdf>
* OASIS SAML 2.0 core specification:
  <https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf>
