# atlas — solution

```
rectf26{m1ddl3w4r3_15_n0t_4_b0und4ry}
```

## 1. Middleware is the only door, and it can be told to step aside

```
[*] /dashboard as an anonymous visitor -> 307 (middleware says no)
[*] /dashboard with x-middleware-subrequest -> 200
```

Next.js skips middleware when a request carries `x-middleware-subrequest`
containing the middleware module name — an internal mechanism that exists so
middleware which fetches its own routes does not recurse forever. If the header
is not stripped at the edge, it becomes a bypass for every check that lives in
middleware (CVE-2025-29927, CVSS 9.1).

The lesson is structural: **middleware is a routing convenience, not an
authorisation boundary.** Every route handler must check the session itself; the
proxy layer is defence in depth, never the only check.

## 2. The export trusts a client header

```
[*] export with the bypass only -> 403 {"error": "internal only", "hint": "x-forwarded-for"}
[*] export with bypass + spoofed x-forwarded-for -> 200
```

`x-forwarded-for: 127.0.0.1` makes the route believe the load balancer called
it. This is the second half: even with middleware out of the way, you need the
route's own (broken) idea of internal.

## 3. Why the chain matters

| situation | result |
|-----------|--------|
| middleware fixed, XFF trusted | 307: never reach the route |
| middleware bypassed, XFF checked properly | 403: the route wants the LB's address from a trusted source |
| both present | flag |

Trusting `x-forwarded-for` is only correct if a trusted proxy overwrites it and
the app is unreachable except through that proxy. Here the app is exposed
directly, so the header is just another user input.

## 4. Reproducing

```bash
docker compose up -d --build      # or: ./solution/run.sh
python3 solution/solve.py
```

## References

* Next.js security advisory and postmortem for CVE-2025-29927:
  <https://nextjs.org/blog/cve-2025-29927>
* NVD entry, CVSS 9.1:
  <https://nvd.nist.gov/vuln/detail/CVE-2025-29927>
* Datadog Security Labs, analysis of the header handling:
  <https://securitylabs.datadoghq.com/articles/nextjs-middleware-auth-bypass/>
* ProjectDiscovery write-up and PoC header: <https://projectdiscovery.io/blog/nextjs-middleware-authorization-bypass>
* MDN, `X-Forwarded-For` and why it is spoofable:
  <https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Forwarded-For>
