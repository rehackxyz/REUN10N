# Loose Threads — solution

```
rectf26{0n3_byt3_p3r_s1gn4tur3_1s_3n0ugh}
```

## 1. What `health` is

The transcript says it plainly:

```json
"note": "health = high byte of the nonce, as reported by the appliance"
```

so for every signature we are handed the top 8 bits of the ECDSA nonce `k`:

```
k = health * 2^248 + e,      0 <= e < 2^248
```

Eight bits is enough. What is left of the nonce is *small*, and ECDSA is linear
in `k`:

```
s = k^-1 (h + r d)  (mod n)   ⇒   k = s^-1 h + s^-1 r d  (mod n)
```

Write `w = s^-1 mod n`, `A = w r mod n`, `C = (w h - health·2^248) mod n`. Then

```
A·d + C ≡ e  (mod n),        |e| < B := 2^248
```

One unknown key, 48 equations, each with a small error. That is a Hidden Number
Problem (Boneh–Venkatesan), and repeated 48 times it is very much solvable.

## 2. The lattice

Take the `m + 2` dimensional lattice spanned by the rows of

```
[ n²      0    …  0      0       0   ]   (m rows, one per signature)
[  …                                    ]
[ nA₁   nA₂   …  nA_m    B       0   ]
[ nC₁   nC₂   …  nC_m    0      nB   ]
```

A short vector is produced by `d · (second-to-last row) + (last row)`, with the
`n²` rows used to cancel `n·(A d + C)` down to `n·e`:

```
n·e₁, …, n·e_m,  B·d,  n·B
```

Its coordinates are all on the order of `2^256`, while a generic lattice vector
is on the order of `2^264`. LLL finds it, and the key sits in the
`B`-coordinate: any reduced row with `row[m] ≡ 0 (mod B)` gives
`d = row[m] / B`, which you confirm against the public key.

```python
for i in range(m):   M[i, i] = N * N
for i in range(m):   M[m, i] = N * A[i]; M[m+1, i] = N * C[i]
M[m, m] = B;         M[m+1, m+1] = N * B
LLL.reduction(M)
```

`solution/solve.py` does exactly this with `fpylll`, in well under a second.
Two practical notes:

* work in the integers throughout — the natural scaling `B/n` is fractional,
  and multiplying the last two coordinates by `n` is what makes the basis
  integral without changing which vector is short;
* validate every candidate `d` with a scalar multiplication against the
  published key, otherwise you will "recover" a lattice artefact.

## 3. Unsealing

With `d` in hand the vault key is a hash of it:

```python
key  = sha256(b"coldstore-vault/v1|" + d.to_bytes(32, "big")).digest()
ks   = concat(sha256(key + ctr.to_bytes(4, "big")) for ctr = 0, 1, 2, …)
plain = vault.enc XOR ks
```

```
$ python3 solution/solve.py
[*] 48 signatures, 8 leaked nonce bits
[*] lattice m=48: recovered
[+] d = 1f875322b8e4d3f300dab1274cc0c95bdc9097453258ba5b728752977e912728
[+] vault: rectf26{0n3_byt3_p3r_s1gn4tur3_1s_3n0ugh}
```

## 4. Why the parameters are fair

* The attack needs no message control, no chosen nonces and no oracle — the
  transcript alone is enough, which is how the real-world version of this bug
  plays out.
* 8 leaked bits with 48 signatures sits comfortably inside the regime where LLL
  succeeds; the solution was checked against 20 freshly generated keys in a row
  with no failures, so a solver that fails has a bug rather than bad luck.
* Nothing is guessable: the flag lives in `vault.enc`, which is a hash-based
  keystream over a 256-bit key.

## References

* D. Boneh, R. Venkatesan, *Hardness of computing the most significant bits of
  secret keys in Diffie-Hellman and related schemes* (CRYPTO '96) — the HNP:
  <https://link.springer.com/chapter/10.1007/3-540-68697-5_11>
* P. Nguyen, I. Shparlinski, *The Insecurity of the Digital Signature Algorithm
  with Partially Known Nonces* — lattice parameters and bounds:
  <https://link.springer.com/article/10.1007/s00145-002-0021-3>
* J. Breitner, N. Heninger, *Biased Nonce Sense: Lattice Attacks against Weak
  ECDSA Signatures in Cryptocurrencies* — HNP at scale in the wild:
  <https://eprint.iacr.org/2019/023>
* CVE-2024-31497 — PuTTY's P-521 nonces leaked 9 bits of `k` through a biased
  RNG, and every affected key was recoverable from signatures alone:
  <https://nvd.nist.gov/vuln/detail/CVE-2024-31497>
* CVE-2008-0166 — the Debian OpenSSL entropy failure, the canonical example of
  why "the nonce is not random enough" is fatal:
  <https://www.debian.org/security/2008/dsa-1571>
* fpylll, the LLL implementation used by the solver:
  <https://github.com/fplll/fpylll>
