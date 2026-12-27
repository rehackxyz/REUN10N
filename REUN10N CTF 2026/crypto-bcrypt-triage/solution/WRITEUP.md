# Cost Centre — solution

```
rectf26{pepper}
```

## 1. Read the cost factors first

```
legacy:$2b$06$...:1001:...
editor:$2b$10$...:1002:...
admin :$2b$12$...:1003:...
```

bcrypt's hash string carries everything needed to attack it: the `$2b$` prefix,
then the cost, then the 22-character salt, then the digest. The cost is a power
of two, so these three accounts are 64, 1024 and 4096 rounds apart — a 64x
spread between the cheapest and the dearest.

On this machine that is roughly:

| cost | rounds | guesses/s | 500-word list |
|------|--------|-----------|---------------|
| 6    | 64     | ~160      | 3 s           |
| 10   | 1024   | ~12       | 43 s          |
| 12   | 4096   | ~3        | 172 s         |

Triage, in other words: same dump, same wordlist, wildly different costs per
account.

## 2. Attack cheapest-first

```bash
hashcat -m 3200 shadow.txt words.txt
john --format=bcrypt --wordlist=words.txt shadow.txt
```

Both tools will take the entries you give them, so giving them all three at
once is a mistake — you want the cost-6 account first because it either falls
immediately or tells you the list is wrong for a third of the price.

```
[*] legacy (cost 6): 500 words, no hit (3.1s)
[+] editor (cost 10) cracked at 177 candidates (12/s, 18.4s total)
[+] password: pepper
```

`pepper` is rank 177 in rockyou. The cost-12 admin account was never touched:
with a generated password it would have cost 1024 candidates' worth of entropy
for nothing.

## 3. What bcrypt is actually doing

bcrypt is Blowfish with an expensive key schedule: it runs the setup 2^cost
times, so the *hash function itself* is the throttle. That is deliberate — the
paper's design goal was that a hardware speed-up buys an attacker a linear
factor, not an exponential one, and the cost field lets a defender buy time
later without changing the algorithm.

Two consequences worth knowing:

* **The cost is per hash, not per system.** A dump with mixed costs is normal,
  because sites rarely re-hash on upgrade (they can only do it when the user
  next logs in). Sorting by cost is the first move on any real dump.
* **bcrypt truncates at 72 bytes.** A 100-character passphrase is only as strong
  as its first 72 bytes as far as bcrypt is concerned. It is a famous gotcha and
  it is why some sites pre-hash with SHA-512 before bcrypt.

## 4. Why the flag is a dictionary word

Because that is the failure being demonstrated: the account with the *modern*
cost factor (10) is the one that falls, and it falls in 15 seconds, because the
password is a dictionary word and the list is short. A cost factor raises the
price per guess; it does not make a guessable password unguessable. The account
that survives is the one whose password was machine-generated — cost 12 was the
belt, the random password was the braces.

## 5. Reproducing

```bash
python3 src/gen_shadow.py       # deterministic salts, three cost factors
python3 solution/solve.py       # needs the `bcrypt` package
```

## References

* Provos, Mazières, *A Future-Adaptable Password Scheme* (USENIX 1999) — the
  bcrypt paper, including the cost-parameter argument:
  <https://www.usenix.org/legacy/events/usenix99/provos/provos.pdf>
* hashcat wiki, *Example hashes* (mode 3200, bcrypt):
  <https://hashcat.net/wiki/doku.php?id=example_hashes>
* OWASP Password Storage Cheat Sheet — bcrypt work factors and the 72-byte
  truncation: <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
* NIST SP 800-63B, *Digital Identity Guidelines*:
  <https://pages.nist.gov/800-63-3/sp800-63b.html>
* RockYou wordlist provenance:
  <https://en.wikipedia.org/wiki/RockYou#Data_breach>
