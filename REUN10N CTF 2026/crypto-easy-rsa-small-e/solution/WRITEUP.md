# Transit Keys — solution

```
rectf26{sm4ll_m3ss4g3_n0_p4dd1ng_n0_pr0bl3m}
```

## 1. `e = 3` and a short message

```python
c = m ** 3 mod n
```

If `m ** 3 < n`, the modulus never wraps, so `c` is the exact cube of `m`:

```
[*] n is 2047 bits, e = 3
[*] c is an exact cube, so m = c^(1/3) with no factoring
```

Integer cube root (Newton's method, then verify `m**3 == c`) and you are done.
No private key, no factoring, no lattice.

## 2. Why floating point does not work here

`c ** (1/3)` loses precision long before 2047 bits. Newton's iteration on
integers is exact:

```python
x = 1 << ((n.bit_length() + 2) // 3)
while True:
    y = (2 * x + n // (x * x)) // 3
    if y >= x: break
    x = y
```

then nudge `x` until `x**3 <= n < (x+1)**3`. Always verify the result by
re-cubing — that is what turns "probably right" into "certain".

## 3. The general lesson

Textbook RSA (no padding) is broken in several ways depending on `e`:

| situation | attack |
|-----------|--------|
| `m^e < n` | exact e-th root (this challenge) |
| same `m`, `e` coprime moduli | Håstad's broadcast attack (CRT + root) |
| `m` small, `e` large | Coppersmith for small roots |
| padding oracle / no padding | Bleichenbacher, or direct equality tests |

The fix is OAEP (or RSA-KEM): randomised padding makes `m` large and
unstructured, and `c` no longer relates to the message by a simple function.
Note that a 2048-bit key with `e=3` and no padding is *less* secure than a
1024-bit key with OAEP.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* Boneh, *Twenty Years of Attacks on the RSA Cryptosystem*:
  <https://www.ams.org/notices/199902/boneh.pdf>
* RFC 8017 (PKCS #1 v2.2), RSAES-OAEP:
  <https://www.rfc-editor.org/rfc/rfc8017>
* Cryptopals, Set 5 Challenge 39-40 (RSA and Håstad):
  <https://cryptopals.com/sets/5/challenges/40>
* Wiener / small-exponent survey, Boneh-Durfee:
  <https://crypto.stanford.edu/~dabo/papers/RSA-survey.pdf>
