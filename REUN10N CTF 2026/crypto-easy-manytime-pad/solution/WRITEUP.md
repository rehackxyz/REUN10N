# Transit Log — solution

```
rectf26{0n3_t1m3_p4d_tw1c3_15_4_tw0_t1m3_p4d}
```

## 1. What reuse does

With a one-time pad, `c_i = p_i XOR k`. XOR two ciphertexts and the key
cancels:

```
c_i XOR c_j = p_i XOR p_j
```

That alone gives you two plaintexts mixed together — not directly readable, but
a known plaintext pulls it apart. The handout quotes one message in full:

```python
key = c_memo XOR memo        # the whole keystream, for len(memo) bytes
flag = c_i XOR key
```

## 2. Finding which ciphertext is the memo

Try each ciphertext as the memo, derive a candidate keystream, and check
whether the *other* messages decrypt to printable text. The right candidate
scores ~100%; the wrong ones are noise.

```
[*] message 4 was the memo; keystream recovered, 100% of the rest decodes as text
[*] message 2: rectf26{0n3_t1m3_p4d_tw1c3_15_4_tw0_t1m3_p4d}
```

Even without the quoted memo, reuse is fatal: XOR the two longest messages,
guess a word at one offset, and it decrypts the other message at that offset.
That is "crib dragging" — the technique behind the Venona project's break of
Soviet traffic, where a reused pad across thousands of cables eventually exposed
key material and names.

## 3. Why "one-time" is the whole security argument

Shannon's proof of perfect secrecy requires the key to be as long as the
message, uniformly random, and **used once**. Reuse breaks the third condition
and the proof collapses: the key becomes a repeating structure across
messages, recoverable from any known plaintext.

Real systems avoid this by never using a raw pad:

* a stream cipher derives a fresh keystream from a nonce/counter (AES-CTR,
  ChaCha20), and reusing a nonce is a catastrophic bug in exactly this way;
* `rand()`-generated keys with a fixed seed are the same failure with extra
  steps.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* Shannon, *Communication Theory of Secrecy Systems* (1949):
  <https://en.wikipedia.org/wiki/Communication_Theory_of_Secrecy_Systems>
* Cryptopals, Set 1 Challenge 6 — breaking repeating-key XOR, the same idea:
  <https://cryptopals.com/sets/1/challenges/6>
* NSA, *Venona* — the historical pad-reuse break:
  <https://www.nsa.gov/Helpful-Links/NSA-FOIA/Declassification-Transparency-Initiatives/Historical-Releases/Venona/>
* NIST SP 800-38A, note on nonce reuse in counter mode:
  <https://csrc.nist.gov/pubs/sp/800/38/a/final>
