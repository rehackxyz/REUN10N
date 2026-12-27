# Key Exchange — solution

```
rectf26{4_40_b1t_gr0up_15_n0t_4_gr0up}
```

## 1. The group is 40 bits

```
[*] p is 40 bits -> ~2^20 steps of BSGS
```

Diffie-Hellman's hardness assumption is discrete log in the chosen group. With
a 40-bit prime, the generic attack costs about `sqrt(p) ≈ 2^20` operations.

## 2. Baby-step giant-step

Write the unknown exponent as `x = i*m + j` with `m = ceil(sqrt(p))`:

```
g^(i*m + j) = A   =>   g^j = A * (g^-m)^i
```

Store `g^j` for `j < m` in a table, then walk `i` multiplying by `g^-m` until
you hit the table. Recovering Alice's `a` gives `S = B^a`, the shared secret.

```python
secret = bsgs(g, A, p)        # 4441140566
```

## 3. Decrypt

The handout describes the keystream: `sha256(S_as_8_bytes || counter_4_bytes)`
blocks, XORed with the message.

```
[*] recovered Alice's exponent a = 4441140566
rectf26{4_40_b1t_gr0up_15_n0t_4_gr0up}
```

## 4. The real-world version of this bug

This is not a toy failure mode. Real incidents:

* **Logjam (2015)** — a large fraction of TLS servers used 512-bit export-grade
  DH groups; the discrete log for a 512-bit group was precomputed once and
  reused, so any connection could be decrypted.
* **Weak DH papers** — 1024-bit groups with a shared prime allow precomputation
  benefiting every connection using that prime.

Practical guidance: use a standard 2048-bit (or larger) MODP group from RFC
7919, or X25519, and never invent the group. Also note the subgroup-order
check: sending `g^x` in a small subgroup can leak the secret one bit at a time.

## 5. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* Adrian et al., *Imperfect Forward Secrecy: How Diffie-Hellman Fails in
  Practice* (Logjam, CCS 2015): <https://weakdh.org/imperfect-forward-secrecy.pdf>
* RFC 7919, *Negotiated Finite Field Diffie-Hellman Ephemeral Parameters*:
  <https://www.rfc-editor.org/rfc/rfc7919>
* RFC 7748, X25519: <https://www.rfc-editor.org/rfc/rfc7748>
* Shanks' baby-step giant-step (survey):
  <https://en.wikipedia.org/wiki/Baby-step_giant-step>
