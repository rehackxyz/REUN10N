# Bundle — solution

```
rectf26{z1p_crypt0_15_n0t_3ncrypt10n}
```

## 1. Twelve guesses

```
[*] archive entries: ['manifest.txt', 'flag.txt']
[*] traditional encryption: True
[*] candidate 2: 'sunflower7' opens the archive
```

## 2. Why it was that cheap

"Traditional PKWARE encryption" (ZipCrypto) is a stream cipher built from CRC32
and three 32-bit state words. Three consequences:

* **no key stretching.** One password guess costs a handful of instructions, so
  a GPU tries billions per second. Formats designed later (7z, RAR5, and the
  AES-256 zip extension) use PBKDF2/Argon-like stretching precisely because of
  this.
* **a weak check.** There is a 1-byte header check and a CRC32 at the end, so a
  wrong password is rejected almost immediately rather than after decrypting
  the file.
* **a known-plaintext problem.** ZipCrypto's keystream can be recovered from 12
  known plaintext bytes of any file in the archive (the "bkcrack" attack), which
  breaks the encryption outright regardless of password strength.

## 3. What to take from it

Password strength is not the only variable: the *KDF* and the *format* decide
how expensive a guess is. A 12-character password on ZipCrypto is weaker than a
6-character password on a format with real stretching.

Practical advice: use 7z with AES-256, or `age`, or a GPG-encrypted file, and
assume a stolen archive will be attacked offline at high speed.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* PKWARE APPNOTE, *Traditional PKWARE Encryption* (section 6.1):
  <https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT>
* Biham & Kocher, *A Known Plaintext Attack on the PKZIP Stream Cipher* (1994):
  <https://link.springer.com/chapter/10.1007/3-540-60590-8_12>
* `bkcrack` — practical ZipCrypto known-plaintext attack:
  <https://github.com/kimci86/bkcrack>
* 7-Zip AES-256 encryption documentation:
  <https://7-zip.org/7z.html>
