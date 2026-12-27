# Poster — solution

```
rectf26{l5b_15_n0t_4_5t3g05auru5}
```

## 1. The low bit

Each pixel channel is a byte. Overwrite its low bit and the colour changes by
1/255 — invisible. Read those low bits back in order and you get a byte stream:

```python
bits = "".join(str(r & 1) for r, g, b in img.convert("RGB").getdata())
raw  = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8))
```

## 2. Length prefix

The first four bytes are a big-endian length (33), then the message:

```
[*] 1 bit/pixel in R: length prefix 33, message b'rectf26{l5b_15_n0t_4_5t3g05auru5}'
```

Trying the three-bits-per-pixel reading (RGB) gives a nonsense length, which is
exactly how you tell which convention was used — check the prefix, do not
assume.

## 3. Why this survives at all

LSB hiding works because images are noisy: a real photo has natural variation
in the low bits, so a flipped bit is statistically invisible. A cleaner attack
that does not need the original is a chi-square or RS analysis of the low-bit
plane, which detects *pairs of values* becoming equally likely — the signature
of LSB replacement.

Countermeasures are the obvious ones: crop, re-encode at a different quality, or
add noise, all of which destroy the embedded bits. `zsteg` is the standard tool
for exactly this challenge class.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* `zsteg` — PNG/BMP LSB stego detector:
  <https://github.com/zed-0xff/zsteg>
* Westfeld & Pfitzmann, *Attacks on Steganographic Systems* (chi-square, 1999):
  <https://link.springer.com/chapter/10.1007/10719724_5>
* Fridrich et al., *Steganalysis of LSB matching*:
  <https://www.sciencedirect.com/science/article/abs/pii/S0923596504000342>
* NIST, *Steganography* overview:
  <https://csrc.nist.gov/projects/steganography>
