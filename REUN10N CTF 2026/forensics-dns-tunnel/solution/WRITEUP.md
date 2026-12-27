# Night Shift — solution

```
rectf26{dns_1s_4_f1l3_tr4nsf3r_pr0t0c0l_4ft3r_4ll}
```

## 1. What is in the capture

```
[*] 261 frames, 119 DNS queries
[*] 29 queries for the tunnel zone t.paperdesk-relay.invalid
```

The workstation talks to its resolver at `10.4.0.53` for the usual intranet
names, pulls three small HTTP objects from `10.4.8.20`, and pings its gateway.
None of that is interesting. What is interesting is the run of lookups whose
leaf domain is `t.paperdesk-relay.invalid`: a domain nobody resolves by
accident, asked for 27 times in a few minutes, with labels that look like this:

```
0a1f.QJZW4ZDFNRSXG5DJNZSXG43TOJSXGZLSMVTXG===.9c31.t.paperdesk-relay.invalid
^^^^  ^------------------------------------^^^^  ^^^^
seq   base32 slice                             crc16
```

DNS as a file transfer protocol. It works for the same reason it is popular:
the resolver forwards the name whether or not it understands it, the response
is thrown away, and the data is in the *question*.

## 2. Cleaning the stream

Four things are wrong with the stream, and each one has to be handled:

| what | how many | what you do |
|------|----------|-------------|
| slices that are not slices | 2 | `beacon.` and `done.` are markers, skip names that do not parse |
| damaged slices | 2 | recompute `crc32(slice) & 0xffff`, compare to the label, drop mismatches |
| duplicates | 2 | the client re-sent some lookups; key by sequence number |
| out of order | many | sort by the sequence number before joining |

```python
if zlib.crc32(chunk.encode()) & 0xFFFF != int(crc_hex, 16):
    damaged += 1
    continue
slices.setdefault(int(seq_hex, 16), chunk)
```

```
[*] 23 valid slices (2 damaged, 2 duplicates)
```

If you skip the checksum, one damaged slice survives and the final decompress
fails with `incorrect data check` — which is also how you know the checksum
matters.

## 3. Decode

Join by sequence, pad the base32, decode, inflate:

```python
b32 = "".join(slices[i] for i in range(len(slices)))
blob = base64.b32decode(b32 + "=" * (-len(b32) % 8))
doc  = json.loads(zlib.decompress(blob))
```

```json
{"site":"paperdesk / rack B4","operator":"night-shift","channel":"dns",
 "host":"10.4.22.9",
 "collected":["desk.sqlite","designs.tar.zst","operator-notes.md"],
 "sha256":"6b1d0f2f...","notes":"collected over three nights ...",
 "key":"rectf26{dns_1s_4_f1l3_tr4nsf3r_pr0t0c0l_4ft3r_4ll}"}
```

Base32 rather than base64 for the same reason real tunnels use it: it is
case-insensitive and DNS-safe, so it survives resolvers that fold or reject
characters.

## 4. Reproducing

```bash
python3 src/gen_pcap.py                      # rebuild the capture, byte for byte
python3 solution/solve.py --pcap dist/night-shift.pcap
```

## 5. What the challenge is teaching

* The detection signal is not a payload string; it is a *shape*: many unique
  subdomains under one parent, short-lived, from one host, at an odd hour.
  Entropy and label length are what a resolver-side detector keys on.
* Capture forensics means assuming the capture is incomplete and partly wrong,
  and designing the reconstruction so the damage is visible rather than
  silently absorbed.
* Exfiltration over DNS works because the protocol is allowed everywhere and
  the data is in the request, which most egress filters read much less
  carefully than a response body.

## References

* MITRE ATT&CK, *T1048.003 — Exfiltration Over Unencrypted Non-C2 Protocol:
  Exfiltration Over DNS*:
  <https://attack.mitre.org/techniques/T1048/003/>
* MITRE ATT&CK, *T1071.004 — Application Layer Protocol: DNS* (C2 over DNS):
  <https://attack.mitre.org/techniques/T1071/004/>
* RFC 1035, *Domain names — implementation and specification* (the wire format
  parsed by the solver): <https://www.rfc-editor.org/rfc/rfc1035>
* The pcap savefile format used here:
  <https://www.tcpdump.org/manpages/pcap-savefile.5.html>
* iodine, the reference DNS tunnel, and its encoding choices:
  <https://code.kryo.se/iodine/>
* *Detecting DNS Tunneling* (SANS reading room) — the traffic shape, label
  entropy and unique-subdomain counts used by real detections:
  <https://www.sans.org/reading-room/whitepapers/dns/detecting-dns-tunneling-34152>
* SolarWinds/SUNBURST used DNS for C2 in a real intrusion, which is why
  resolver telemetry is now a standard hunting source:
  <https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-008a>
