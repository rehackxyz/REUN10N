#!/usr/bin/env python3
"""Solution for forensics-php2shell-replay ("PHP2Shell: the replay").

Three artifacts, three layers, one story:

 1. access.log      triage it. The only requests that ask for
                    `PHP_SESSION_UPLOAD_PROGRESS` are the exploit attempts; the
                    same client comes back later for a handler under
                    /files/cache/ that nobody deployed. That path is the implant.
 2. waf-capture.http the WAF kept the body of the first 500. It is chunked
                    (which is why post_max_size never stopped it), and inside the
                    multipart there is one part carrying ~3000 junk headers plus
                    an `X-Client-Trace` value that is base64 + gzip. Decompress
                    it and you have the implanted PHP.
 3. worker*.state   the IR dump of the child that served the next request: the
                    session buffer was freed during the rfc1867 END cleanup, so
                    `mod_data` dangles, and the dumper grabbed 512 bytes of it.
                    The dump says its key is sha256(IMPLANT_REVISION), and the
                    revision is in the implant you just recovered.

Usage:  python3 solution/solve.py [--incident dist]
"""
import argparse
import base64
import gzip
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


# --------------------------------------------------------------- log triage
def triage(path: pathlib.Path) -> dict:
    lines = path.read_text(errors="replace").splitlines()
    hits = [ln for ln in lines if "PHP_SESSION_UPLOAD_PROGRESS" in ln]
    if not hits:
        raise SystemExit("no session-upload-progress requests in the log")

    real = [ln for ln in hits if "sess=" in ln]
    noise = [ln for ln in hits if "sess=" not in ln]
    ips = {ln.split()[0] for ln in real}
    sessions = {m.group(1) for ln in real
                for m in [re.search(r"sess=([0-9a-f]+)", ln)] if m}
    print(f"[*] {len(hits)} requests carry PHP_SESSION_UPLOAD_PROGRESS")
    print(f"[*]   {len(real)} from {', '.join(sorted(ips))} also carry a session id -> the exploit")
    print(f"[*]   {len(noise)} from {', '.join(sorted({ln.split()[0] for ln in noise}))} "
          f"do not (scanner noise, all non-200)")
    print(f"[*] session ids: {', '.join(sorted(sessions))}")

    # what did that client touch afterwards?
    follow = [ln for ln in lines
              if any(ip in ln for ip in ips) and "cache/" in ln]
    paths = []
    for ln in follow:
        m = re.search(r'"\w+ (/\S+) ', ln)
        if m:
            paths.append(m.group(1))
    implant = max(set(paths), key=paths.count) if paths else None
    if implant:
        print(f"[*] the same client later used {implant} ({len(paths)} requests)")
    return {"ips": ips, "sessions": sessions, "implant": implant}


# ----------------------------------------------------------------- capture
def split_message(raw: bytes) -> tuple[bytes, bytes]:
    head, _, body = raw.partition(b"\r\n\r\n")
    return head, body


def dechunk(body: bytes) -> bytes:
    out = bytearray()
    while True:
        line, _, rest = body.partition(b"\r\n")
        size = int(line.split(b";")[0] or b"0", 16)
        if size == 0:
            break
        out += rest[:size]
        body = rest[size + 2:]
    return bytes(out)


def parse_multipart(body: bytes, boundary: str) -> list[dict]:
    sep = ("--" + boundary).encode()
    parts = []
    for chunk in body.split(sep)[1:]:
        if chunk.startswith(b"--"):
            break
        chunk = chunk[2:] if chunk.startswith(b"\r\n") else chunk
        head, _, data = chunk.partition(b"\r\n\r\n")
        headers = {}
        for line in head.split(b"\r\n"):
            if b":" in line:
                k, _, v = line.partition(b":")
                headers[k.decode().strip().lower()] = v.decode("latin-1").strip()
        disp = headers.get("content-disposition", "")
        name = (re.search(r'name="([^"]*)"', disp) or [None, ""])[1]
        parts.append({"name": name, "headers": headers,
                      "data": data[:-2] if data.endswith(b"\r\n") else data})
    return parts


def recover_payload(path: pathlib.Path) -> tuple[str, dict]:
    raw = path.read_bytes()
    head, body = split_message(raw)
    headers = {}
    for line in head.split(b"\r\n")[1:]:
        if b":" in line:
            k, _, v = line.partition(b":")
            headers[k.decode().lower()] = v.decode("latin-1").strip()
    print(f"[*] captured request: {head.split(bytes([13, 10]))[0].decode()}")
    print(f"[*] transfer-encoding={headers.get('transfer-encoding')} "
          f"(no content-length, so post_max_size never saw it)")

    if headers.get("transfer-encoding", "").lower() == "chunked":
        body = dechunk(body)
        print(f"[*] dechunked body: {len(body)} bytes")

    boundary = re.search(r"boundary=([^;]+)", headers.get("content-type", "")).group(1)
    parts = parse_multipart(body, boundary)
    print(f"[*] multipart: {len(parts)} parts, "
          f"largest has {max(len(p['headers']) for p in parts)} headers")

    for part in parts:
        trace = part["headers"].get("x-client-trace")
        if trace:
            blob = base64.b64decode(trace)
            source = gzip.decompress(blob).decode()
            print(f"[*] X-Client-Trace decoded: {len(source)} bytes of PHP")
            return source, headers
    raise SystemExit("no X-Client-Trace header in the capture")


# --------------------------------------------------------------- worker dump
def read_dump(path: pathlib.Path) -> tuple[dict, bytes]:
    text = path.read_text()
    meta = {}
    for line in text.splitlines():
        if "=" in line and not line.startswith(("  ", "#")):
            k, _, v = line.partition("=")
            meta[k.strip()] = v.split("#")[0].strip()
    hexblob = "".join(line.strip() for line in text.splitlines()
                      if re.fullmatch(r"\s+[0-9a-f]{2,}", line))
    return meta, bytes.fromhex(hexblob)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--incident", default=str(ROOT / "dist"))
    args = ap.parse_args()
    inc = pathlib.Path(args.incident)

    print("== 1. triage the access log")
    triage(inc / "access.log")

    print("\n== 2. recover the implant from the WAF capture")
    source, _ = recover_payload(inc / "waf-capture.http")
    rev = re.search(r"IMPLANT_REVISION',\s*'([^']+)'", source)
    if not rev:
        raise SystemExit("implant has no IMPLANT_REVISION marker")
    print(f"[*] IMPLANT_REVISION = {rev.group(1)}")

    print("\n== 3. decrypt the dangling session buffer")
    dump = next(inc.glob("worker*.state"))
    meta, blob = read_dump(dump)
    print(f"[*] dump says key_source = {meta.get('dump.key_source')}")
    assert meta.get("dump.key_source") == "sha256(IMPLANT_REVISION)"
    key = hashlib.sha256(rev.group(1).encode()).digest()

    plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(blob))
    plain = plain.split(b"\x00", 1)[0]
    try:
        secret = json.loads(plain.decode())
    except Exception:
        print("[-] decrypted bytes are not JSON:", plain[:120])
        return 1

    print(f"[*] recovered operator config: implant={secret.get('implant_path')} "
          f"host={secret.get('host')}")
    m = FLAG_RE.search(json.dumps(secret))
    if not m:
        print("[-] no flag in the recovered config")
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
