#!/usr/bin/env python3
"""Solution for forensics-dns-tunnel ("Night Shift").

One capture, one exfil channel, three layers of noise:

  * 261 packets on a workstation's port: normal resolver lookups, a little
    HTTP, a few pings, and then a run of names under `t.paperdesk-relay.invalid`.
  * every tunnelled name is `<seq>.<base32 slice>.<crc16>.t.paperdesk-relay.invalid`.
    Two slices arrived damaged (the checksum no longer matches) and were
    re-sent, several were captured twice, and the slices do not arrive in
    order - so the reconstruction is: validate, de-duplicate, sort by seq.
  * the reassembled text is base32 of a zlib stream, which is a JSON document
    describing what the operator took.

Pure standard library: the pcap container is parsed by hand here, which also
means the solve needs nothing installed.

Usage:  python3 solution/solve.py [--pcap dist/night-shift.pcap]
"""
import argparse
import base64
import json
import pathlib
import re
import struct
import sys
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONE = "t.paperdesk-relay.invalid"
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


# ------------------------------------------------------------------ pcap
def read_pcap(path: pathlib.Path) -> list[bytes]:
    """Frames from a classic (little-endian) libpcap file, Ethernet link type."""
    data = path.read_bytes()
    magic, vmaj, vmin, _tz, _sig, _snap, linktype = struct.unpack("<IHHiIII", data[:24])
    if magic not in (0xA1B2C3D4, 0xA1B23C4D):
        raise SystemExit(f"unexpected pcap magic {magic:#x}")
    if linktype != 1:
        raise SystemExit(f"link type {linktype} is not Ethernet")
    frames = []
    off = 24
    while off + 16 <= len(data):
        _sec, _usec, incl, _orig = struct.unpack("<IIII", data[off:off + 16])
        off += 16
        frames.append(data[off:off + incl])
        off += incl
    return frames


def dns_names(frames: list[bytes]) -> list[str]:
    """Question names of every DNS query in the capture."""
    names = []
    for frame in frames:
        if len(frame) < 14 + 20 or frame[12:14] != b"\x08\x00":
            continue
        ip = frame[14:]
        ihl = (ip[0] & 0x0F) * 4
        if ip[9] != 17:                                     # UDP only
            continue
        udp = ip[ihl:]
        sport, dport = struct.unpack("!HH", udp[:4])
        if dport != 53:
            continue
        msg = udp[8:]
        if len(msg) < 12:
            continue
        flags = struct.unpack("!H", msg[2:4])[0]
        if flags & 0x8000:                                  # a response, not a query
            continue
        qdcount = struct.unpack("!H", msg[4:6])[0]
        if qdcount < 1:
            continue
        p = 12
        labels = []
        while p < len(msg) and msg[p]:
            n = msg[p]
            labels.append(msg[p + 1:p + 1 + n].decode("latin-1"))
            p += 1 + n
        names.append(".".join(labels))
    return names


# ------------------------------------------------------------------ solve
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcap", default=str(ROOT / "dist" / "night-shift.pcap"))
    args = ap.parse_args()

    frames = read_pcap(pathlib.Path(args.pcap))
    names = dns_names(frames)
    print(f"[*] {len(frames)} frames, {len(names)} DNS queries")

    tunnel = [n for n in names if n.endswith("." + ZONE)]
    print(f"[*] {len(tunnel)} queries for the tunnel zone {ZONE}")

    slices: dict[int, str] = {}
    damaged = dupes = 0
    for name in tunnel:
        parts = name.split(".")
        if len(parts) != 6:
            print(f"[*] non-slice lookup: {name}")
            continue
        seq_hex, chunk, crc_hex, *_ = parts
        if zlib.crc32(chunk.encode()) & 0xFFFF != int(crc_hex, 16):
            damaged += 1
            continue
        seq = int(seq_hex, 16)
        if seq in slices:
            dupes += 1
            continue
        slices[seq] = chunk

    print(f"[*] {len(slices)} valid slices ({damaged} damaged, {dupes} duplicates)")
    if sorted(slices) != list(range(len(slices))):
        missing = sorted(set(range(max(slices) + 1)) - set(slices))
        print(f"[-] missing slices: {missing}")
        return 1

    b32 = "".join(slices[i] for i in range(len(slices)))
    b32 += "=" * (-len(b32) % 8)
    blob = base64.b32decode(b32)
    doc = zlib.decompress(blob)
    print(f"[*] reassembled {len(b32)} base32 chars -> {len(doc)} bytes of JSON")

    parsed = json.loads(doc)
    for key in ("site", "operator", "channel", "collected"):
        print(f"    {key}: {parsed.get(key)}")
    m = FLAG_RE.search(doc.decode())
    if not m:
        print("[-] no flag in the reassembled document")
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
