# Rogue Share — solution

```
rectf26{sunshine1987}
```

## 1. What is actually in the capture

```
svc-backup::COLDSTORE:1122334455667788:32d47eef...:01010000...
```

`user::domain:server_challenge:response:blob`. This is not a hash of the
password, it is a *response* to a challenge, which is why it is worth capturing
off the wire: the client computes

```
NT      = MD4(UTF-16LE(password))
key     = HMAC-MD5(NT, UTF-16LE(UPPER(user) + domain))
resp    = HMAC-MD5(key, server_challenge || blob)
```

so a cracker recomputes the whole chain per candidate. There is no table to
look it up in and no salt reuse to exploit.

## 2. Pick the attack

The handout gives the shape: `word + birth year (1970-2005)`. That is a hybrid
wordlist + mask attack:

```bash
hashcat -m 5600 -a 6 capture.txt words.txt ?d?d?d?d
john --format=netntlmv2 --wordlist=words.txt --mask=?w?d?d?d?d capture.txt
```

`-a 6` is wordlist-then-mask (the reverse, `-a 7`, is mask-then-wordlist — a
common mix-up that searches the wrong space entirely).

## 3. The solver

```python
for word in words:
    for year in range(1970, 2006):
        pw = f"{word}{year}"
        key = hmac.new(md4(pw.encode("utf-16-le")), base, md5).digest()
        if hmac.new(key, challenge + blob, md5).digest() == response: ...
```

`sunshine` is rank 26 in rockyou, so the hit lands early: about 900 candidates.

```
[*] svc-backup @ COLDSTORE, challenge 1122334455667788
[*] hybrid: 5000 words x 36 years = 180,000 candidates
[+] password: sunshine1987
```

## 4. Why the year does not save it

A four-digit year adds about 5 bits of entropy on top of a word that already
has none. 180,000 candidates is nothing. The lesson is the same as the other
challenges here: once the *shape* is known, the search space is arithmetic, not
cryptography.

## Reproducing

```bash
python3 solution/solve.py
```

## References

* hashcat wiki, *Example hashes* (mode 5600) and *Hybrid attacks*:
  <https://hashcat.net/wiki/doku.php?id=example_hashes> and
  <https://hashcat.net/wiki/doku.php?id=hybrid_attack>
* MS-NLMP, the challenge/response construction implemented here:
  <https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/5e550938-91d4-459f-b67d-75d70009e3f3>
* Responder, the tool that captures these exchanges on a LAN:
  <https://github.com/lgandx/Responder>
* RockYou and the culture of wordlist attacks:
  <https://en.wikipedia.org/wiki/RockYou#Data_breach>
* NIST SP 800-63B on dictionary and composition checks:
  <https://pages.nist.gov/800-63-3/sp800-63b.html>
