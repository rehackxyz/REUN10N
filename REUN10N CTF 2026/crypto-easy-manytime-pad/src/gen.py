#!/usr/bin/env python3
"""Generate the re-used one-time-pad handout (deterministic)."""
import base64, hashlib, pathlib, random

SEED = 1729
memo = (b"We the People of the United States, in order to form a more perfect "
        b"Union, establish Justice, insure domestic Tranquility, provide for the "
        b"common defence, promote the general Welfare, and secure the Blessings "
        b"of Liberty to ourselves and our Posterity, do ordain and establish "
        b"this Constitution for the United States of America.")
flag = b"rectf26{0n3_t1m3_p4d_tw1c3_15_4_tw0_t1m3_p4d}"
msgs = [
    b"status: shipment 4471 left the depot at 06:40, tracking is attached.",
    b"reminder: the quarterly access review is due before the 14th of march.",
    flag,
    b"vendor says the replacement router arrives tuesday, keep the old one.",
    memo,
    b"note to self: rotate the transit key after the migration completes.",
]
rng = random.Random(SEED)
n = max(len(m) for m in msgs)
key = bytes(rng.randrange(256) for _ in range(n))
cts = [bytes(a ^ b for a, b in zip(m, key)) for m in msgs]
out = ["paperdesk transit log — recovered ciphertexts",
       "each entry is base64 of one message, encrypted with the same pad",
       "the pad was never reused, we are told",
       ""]
for i, c in enumerate(cts):
    out.append(f"{i}: {base64.b64encode(c).decode()}")
out += ["", "for reference, the original vendor memo (message of record):", memo.decode()]
pathlib.Path(__file__).resolve().parent.parent.joinpath("dist/messages.txt").write_text("\n".join(out) + "\n")
print("memo len", len(memo), "flag len", len(flag))
