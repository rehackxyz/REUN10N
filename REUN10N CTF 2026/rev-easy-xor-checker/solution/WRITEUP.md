# Licence Checker — solution

```
rectf26{x0r_15_n0t_3ncrypt10n}
```

## 1. Start with the cheap tools

```bash
strings dist/checker | head
# paperdesk licence checker 1.0
# licence key:
# invalid licence key
# PDKEYv1
```

No licence key in the strings — but `PDKEYv1` marks a table, and the author
named it, which tells you the table is distinguishable on purpose.

```bash
nm dist/checker | grep ' [tT] '      # main, decode, ...
```

Not stripped, so `decode` is in the symbol table — a function called `decode`
next to a licence check is a fair summary of the program.

## 2. Read the check

```bash
objdump -d --disassemble=main dist/checker
```

The interesting part is a call to `decode(licence_enc, 0x5A, want, ...)` then
`strcmp(input, want)`:

* the table is XORed with **0x5A**;
* the decoded table *is* the licence key.

## 3. Undo it

```python
raw = open("checker", "rb").read()
enc = raw[raw.index(b"PDKEYv1") + 7:].split(b"\x00", 1)[0]
licence = "".join(chr(b ^ 0x5A) for b in enc)
# n0t3b00k_acc3ss
```

```bash
$ ./dist/checker
paperdesk licence checker 1.0
licence key: n0t3b00k_acc3ss
valid. this copy is registered to: rectf26{x0r_15_n0t_3ncrypt10n}
```

The flag itself is XORed with a *different* byte (0x37), which is why it never
shows up in `strings` either.

## 4. Why single-byte XOR is not protection

A single-byte XOR is a substitution cipher with a one-element alphabet: 255
possible keys, recoverable by frequency analysis on any structured text. Here
you do not even need that, because the decoder is in the binary and the key is
one immediate operand away.

The lesson generalises: **reversing is about what the program does, not what the
bytes look like.** Anything that runs locally can be undone locally; the only
protections that survive are ones where the secret is not in the binary at all.

## 5. Reproducing

```bash
./src/build.sh
python3 solution/solve.py
```

## References

* Ghidra and objdump — the two ways to read this binary:
  <https://ghidra-sre.org/> and <https://www.gnu.org/software/binutils/>
* crackmes.one — the community this challenge belongs to:
  <https://crackmes.one/>
* Practical Reverse Engineering (Dang, Gazet, Bachaalany) — chapter 1 covers
  exactly this kind of check.
* NIST SP 800-57, on the difference between encoding, obfuscation and
  encryption: <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>
