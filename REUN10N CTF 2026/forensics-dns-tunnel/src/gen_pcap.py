#!/usr/bin/env python3
"""Builds dist/night-shift.pcap for forensics-dns-tunnel.

Pure standard library: the libpcap container, Ethernet/IPv4/UDP/TCP/ICMP frames
and the DNS messages are all written by hand, so the capture is byte-for-byte
reproducible from this file.

The story the capture tells: a workstation keeps working normally, then starts
asking its resolver for names under `t.paperdesk-relay.invalid`. Every label
carries a sequence number, a slice of base32 text and a checksum. Some slices
were captured twice, two arrived corrupted, and the slices are out of order -
exactly what a real capture on a busy port looks like.

Run from the challenge root:  python3 src/gen_pcap.py
"""
import base64
import json
import pathlib
import random
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SEED = 20261119

FLAG = "rectf26{dns_1s_4_f1l3_tr4nsf3r_pr0t0c0l_4ft3r_4ll}"
ZONE = "t.paperdesk-relay.invalid"
RESOLVER = "10.4.0.53"
WORKSTATION = "10.4.22.9"
GATEWAY = "10.4.0.1"
CORP = "10.4.8.20"

MAC_WS = bytes.fromhex("3c5a1f20a9b4")
MAC_GW = bytes.fromhex("00d8c1a4e210")
MAC_DNS = bytes.fromhex("00d8c1a4e2f3")

T0 = 1795000000  # 2026-11-23 ~ 02:26 UTC


# ------------------------------------------------------------------ framing
def csum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) | data[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def mac(a: bytes, b: bytes) -> bytes:
    return a + b


def ip_packet(src: str, dst: str, proto: int, payload: bytes, ident: int) -> bytes:
    def addr(s):
        return bytes(int(x) for x in s.split("."))
    hdr = struct.pack("!BBHHHBBH", 0x45, 0, 20 + len(payload), ident, 0x4000, 64, proto, 0)
    hdr += addr(src) + addr(dst)
    check = csum(hdr)
    hdr = hdr[:10] + struct.pack("!H", check) + hdr[12:]
    return hdr + payload


def ipv4_udp(src: str, dst: str, sport: int, dport: int, payload: bytes, ident: int) -> bytes:
    def addr(s):
        return bytes(int(x) for x in s.split("."))
    length = 8 + len(payload)
    udp = struct.pack("!HHHH", sport, dport, length, 0)
    pseudo = addr(src) + addr(dst) + struct.pack("!BBH", 0, 17, length)
    check = csum(pseudo + udp + payload) or 0xFFFF
    udp = struct.pack("!HHHH", sport, dport, length, check)
    return ip_packet(src, dst, 17, udp + payload, ident)


def ipv4_tcp(src: str, dst: str, sport: int, dport: int, seq: int, ack: int,
             flags: int, payload: bytes, ident: int) -> bytes:
    def addr(s):
        return bytes(int(x) for x in s.split("."))
    offset_flags = (5 << 12) | flags
    tcp = struct.pack("!HHIIHHHH", sport, dport, seq & 0xFFFFFFFF, ack & 0xFFFFFFFF,
                      offset_flags, 65535, 0, 0)
    length = len(tcp) + len(payload)
    pseudo = addr(src) + addr(dst) + struct.pack("!BBH", 0, 6, length)
    check = csum(pseudo + tcp + payload) or 0xFFFF
    tcp = tcp[:16] + struct.pack("!H", check) + tcp[18:]
    return ip_packet(src, dst, 6, tcp + payload, ident)


def ether(dst: bytes, src: bytes, payload: bytes) -> bytes:
    return mac(dst, src) + b"\x08\x00" + payload


# ---------------------------------------------------------------------- dns
def qname(name: str) -> bytes:
    out = b""
    for label in name.split("."):
        out += bytes([len(label)]) + label.encode()
    return out + b"\x00"


def dns_query(txid: int, name: str) -> bytes:
    return (struct.pack("!HHHHHH", txid, 0x0100, 1, 0, 0, 0)
            + qname(name) + struct.pack("!HH", 1, 1))


def dns_response(txid: int, name: str, answer: str | None) -> bytes:
    header = struct.pack("!HHHHHH", txid, 0x8180, 1, 1 if answer else 0, 0, 0)
    body = qname(name) + struct.pack("!HH", 1, 1)
    if answer:
        body += (b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, 30, 4)
                 + bytes(int(x) for x in answer.split(".")))
    return header + body


# ------------------------------------------------------------------- pcap
class Pcap:
    def __init__(self):
        self.frames: list[tuple[float, bytes]] = []

    def add(self, ts: float, frame: bytes) -> None:
        self.frames.append((ts, frame))

    def write(self, path: pathlib.Path) -> None:
        self.frames.sort(key=lambda f: f[0])
        with path.open("wb") as fh:
            fh.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
            for ts, frame in self.frames:
                sec = int(ts)
                usec = int(round((ts - sec) * 1_000_000))
                fh.write(struct.pack("<IIII", sec, usec, len(frame), len(frame)))
                fh.write(frame)


# ------------------------------------------------------------ the exfil set
def build_secret() -> bytes:
    doc = {
        "site": "paperdesk / rack B4",
        "operator": "night-shift",
        "channel": "dns",
        "host": WORKSTATION,
        "collected": ["desk.sqlite", "designs.tar.zst", "operator-notes.md"],
        "sha256": "6b1d0f2f0b8f2f5d4d1c7a3e9b6a0c88a4e0d9b2f7c1a8e3d5b0c9f4a2e6d8b1",
        "notes": (
            "collected over three nights from the design share; the archive is "
            "split in 64MB parts because the link kept dropping around 02:40. "
            "left the staging copy under ./cache so the morning shift would not "
            "notice a new top-level directory. everything is in the tarball, "
            "including the operator handbook and the export of the desk "
            "database, which is the part they actually asked for."
        ),
        "key": "rectf26{dns_1s_4_f1l3_tr4nsf3r_pr0t0c0l_4ft3r_4ll}",
    }
    return json.dumps(doc, separators=(",", ":")).encode()


def tunnel_names() -> list[str]:
    """Every tunnel lookup in send order, including damaged copies and retries."""
    blob = zlib.compress(build_secret(), 9)
    b32 = base64.b32encode(blob).decode().rstrip("=")
    chunks = [b32[i:i + 32] for i in range(0, len(b32), 32)]

    def label(idx: int, chunk: str) -> str:
        return f"{idx:04x}.{chunk}.{zlib.crc32(chunk.encode()) & 0xFFFF:04x}.{ZONE}"

    wire = []
    for idx, chunk in enumerate(chunks):
        if idx in (7, 17):
            # wire damage: the label arrived altered, so the checksum no longer
            # matches and the slice has to be sent again
            bad = chunk[:-1] + ("A" if chunk[-1] != "A" else "B")
            # the checksum on the wire is the *original* one, which is how the
            # receiver notices the slice is unusable
            wire.append(f"{idx:04x}.{bad}.{zlib.crc32(chunk.encode()) & 0xFFFF:04x}.{ZONE}")
        wire.append(label(idx, chunk))
        if idx % 17 == 5:
            wire.append(label(idx, chunk))          # retried later in the capture
    return wire


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    cap = Pcap()
    ident = 1000
    ts = float(T0)

    def tick(lo=0.002, hi=0.400) -> float:
        nonlocal ts
        ts += rng.uniform(lo, hi)
        return ts

    # ---- a normal workstation and a normal web session, as background
    for _ in range(90):
        name = rng.choice(["intranet.paperdesk.example", "updates.paperdesk.example",
                           "mail.paperdesk.example", "cdn.paperdesk.example",
                           "time.paperdesk.example"])
        txid = rng.randint(0, 0xFFFF)
        t = tick()
        cap.add(t, ether(MAC_DNS, MAC_WS, ipv4_udp(WORKSTATION, RESOLVER, rng.randint(40000, 60999), 53,
                                                   dns_query(txid, name), ident)))
        ident += 1
        cap.add(t + 0.011, ether(MAC_WS, MAC_DNS, ipv4_udp(RESOLVER, WORKSTATION, 53, rng.randint(40000, 60999),
                                                           dns_response(txid, name, CORP), ident)))
        ident += 1

    base_seq = 0x1C2A0000
    for _ in range(3):
        t = tick(0.05, 0.6)
        cap.add(t, ether(MAC_GW, MAC_WS, ipv4_tcp(WORKSTATION, CORP, 50000 + rng.randint(1, 400), 80,
                                                  base_seq, 0, 0x02, b"", ident)))
        ident += 1
        cap.add(t + 0.020, ether(MAC_WS, MAC_GW, ipv4_tcp(CORP, WORKSTATION, 80, 50000,
                                                         base_seq + 1, base_seq + 1, 0x12, b"", ident)))
        ident += 1
        body = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 44\r\n\r\n" \
               b"<html><body>paperdesk intranet</body></html>"
        cap.add(t + 0.060, ether(MAC_WS, MAC_GW, ipv4_tcp(CORP, WORKSTATION, 80, 50000,
                                                         base_seq + 1, base_seq + 1, 0x18, body, ident)))
        ident += 1
        cap.add(t + 0.064, ether(MAC_GW, MAC_WS, ipv4_tcp(WORKSTATION, CORP, 50000, 80,
                                                         base_seq + 1, base_seq + 1 + len(body), 0x10, b"", ident)))
        ident += 1
        base_seq += 4096

    for _ in range(12):
        t = tick(0.2, 1.5)
        cap.add(t, ether(MAC_GW, MAC_WS, ip_packet(WORKSTATION, GATEWAY, 1,
                                                   b"\x08\x00\x5a1\x00\x01pillow-noise", ident)))
        ident += 1

    # ---- the beacon, then the exfil slices
    t = tick(0.5, 1.0)
    txid = rng.randint(0, 0xFFFF)
    cap.add(t, ether(MAC_DNS, MAC_WS, ipv4_udp(WORKSTATION, RESOLVER, 53535, 53,
                                               dns_query(txid, f"beacon.{ZONE}"), ident)))
    ident += 1
    cap.add(t + 0.010, ether(MAC_WS, MAC_DNS, ipv4_udp(RESOLVER, WORKSTATION, 53, 53535,
                                                       dns_response(txid, f"beacon.{ZONE}", None), ident)))
    ident += 1

    names = tunnel_names()
    for name in names:
        t = tick(0.030, 0.140)
        txid = rng.randint(0, 0xFFFF)
        port = rng.randint(53530, 53590)
        cap.add(t, ether(MAC_DNS, MAC_WS, ipv4_udp(WORKSTATION, RESOLVER, port, 53,
                                                   dns_query(txid, name), ident)))
        ident += 1
        cap.add(t + 0.009, ether(MAC_WS, MAC_DNS, ipv4_udp(RESOLVER, WORKSTATION, 53, port,
                                                           dns_response(txid, name, None), ident)))
        ident += 1

    t = tick(0.4, 0.9)
    rxid = rng.randint(0, 0xFFFF)
    cap.add(t, ether(MAC_DNS, MAC_WS, ipv4_udp(WORKSTATION, RESOLVER, 53535, 53,
                                               dns_query(rxid, f"done.{ZONE}"), ident)))

    out = DIST / "night-shift.pcap"
    cap.write(out)
    print(f"[+] {len(cap.frames)} packets -> {out} ({out.stat().st_size} bytes)")
    print(f"[+] {len(names)} tunnel lookups on the wire")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
