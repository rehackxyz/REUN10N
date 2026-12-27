#!/usr/bin/env python3
"""Solution for crypto-easy-manytime-pad ("Transit Log").

Every ciphertext was XORed with the same keystream, so XORing two ciphertexts
cancels the key and leaves the XOR of two plaintexts:

    c1 ^ c2 = (m1 ^ k) ^ (m2 ^ k) = m1 ^ m2

That alone is not enough to read a message. But the handout also gives one
plaintext in full (the vendor memo), so its ciphertext yields the key:

    k = c_memo ^ memo

and the key decrypts everything, including the flag.

This is the whole reason a one-time pad is only a one-time pad: reuse turns the
key from information-theoretically secret into something a known plaintext
recovers completely.

Usage:  python3 solution/solve.py [--log dist/messages.txt]
"""
import argparse, base64, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def load(path):
    cts, memo = {}, None
    for line in pathlib.Path(path).read_text().splitlines():
        m = re.match(r"^(\d+): (\S+)$", line)
        if m:
            cts[int(m.group(1))] = base64.b64decode(m.group(2))
        elif memo is None and line.startswith("for reference"):
            take = False
        elif line.startswith("We the People"):
            memo = line.encode()
    return cts, memo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(ROOT / "dist" / "messages.txt"))
    a = ap.parse_args()
    cts, memo = load(a.log)
    if memo is None:
        print("[-] memo not found"); return 1
    print(f"[*] {len(cts)} ciphertexts, known plaintext is {len(memo)} bytes")

    # try each ciphertext as "the one that is the memo": the result is a
    # candidate keystream, and the right one makes every other message read
    # as text. That is the check, not a guess.
    def printable(bs):
        return sum(32 <= b < 127 for b in bs) / max(len(bs), 1)

    key, best, best_i = None, 0.0, None
    for i, c in cts.items():
        cand = bytes(x ^ y for x, y in zip(c, memo))
        score = sum(printable(bytes(x ^ y for x, y in zip(cts[j], cand)))
                    for j in cts if j != i) / (len(cts) - 1)
        if score > best:
            key, best, best_i = cand, score, i
    if key is None or best < 0.9:
        print(f"[-] no keystream matches the memo (best score {best:.2f})"); return 1
    print(f"[*] message {best_i} was the memo; keystream recovered, {best:.0%} of the rest decodes as text")

    for i, c in cts.items():
        pt = bytes(x ^ y for x, y in zip(c, key))
        text = pt.decode("latin-1")
        if "rectf26{" in text:
            print(f"[*] message {i}: {text}")
            m = FLAG_RE.search(text)
            if m:
                print(m.group(0)); print(m.group(0)); return 0
    print("[-] no flag"); return 1


if __name__ == "__main__":
    sys.exit(main())
