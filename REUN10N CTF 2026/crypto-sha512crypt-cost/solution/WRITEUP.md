# Five Thousand Rounds — solution

```
rectf26{phoenix}
```

## 1. Read the entry

```
ops:$6$rounds=5000$Qm7vT2xL$VzTpN.IWLmYt6OR9K61OX...
```

`$6$` is sha512crypt. `rounds=5000` is stated explicitly, which matters: the
round count is part of the cost, and a cracker has to include it in the attack
(`-m 1800` in hashcat handles it, but tools that assume the default 5000 will
still be right here — try changing it to 100000 and re-run if you want to see
the difference).

## 2. Time one guess first

```
[*] straight wordlist, 5000 words, against 5000 rounds of SHA-512
[+] password: phoenix  (558 candidates at 391/s)
```

391 guesses per second on one core. That is the whole challenge: 5000 rounds of
SHA-512 per candidate means the *dictionary size* is the budget, not the
hardware.

## 3. Pick the attack: straight wordlist

```bash
hashcat -m 1800 passwd.txt words.txt
john --wordlist=words.txt passwd.txt
```

No rules, no masks — the handout says so, and with this cost factor you would
not have the budget anyway. `phoenix` is rank 557, so the hit lands in about
1.4 seconds.

## 4. What this teaches

A KDF with a real cost factor changes the economics completely. The same
5000-word list against an unsalted MD5 would take 5 milliseconds; here it takes
14 seconds, and the full 14M-line rockyou would take about ten hours on one
core — versus about 15 seconds for MD5. That is what "password hashing" is for:
it does not stop the attack, it sets the exchange rate.

Note the practical lesson for the attacker too: when the KDF is expensive, you
stop generating candidates and start *prioritising* them — which is why the
modern approach is a probabilistic model over real password corpora rather than
a flat wordlist.

## 5. Cost factors in the wild

5000 rounds is the sha512crypt default and is considered weak today. Modern
guidance (OWASP, NIST) is to calibrate the cost so a single verification takes
~100 ms on the defender's hardware, which is 20x this challenge — at which
point the same CPU drops to ~15 guesses per second and the wordlist attack
stops being viable for anything longer than a few thousand candidates.

## Reproducing

```bash
python3 solution/solve.py
```

## References

* hashcat wiki, *Example hashes* (mode 1800, sha512crypt):
  <https://hashcat.net/wiki/doku.php?id=example_hashes>
* Drepper, *Unix crypt using SHA-256 and SHA-512* (the algorithm, including the
  rounds parameter): <https://www.akkadia.org/drepper/SHA-crypt.txt>
* OWASP Password Storage Cheat Sheet, on work factors:
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
* NIST SP 800-63B, *Digital Identity Guidelines*:
  <https://pages.nist.gov/800-63-3/sp800-63b.html>
* Kelley et al., *Guess Again (and Again and Again): Measuring Password
  Strength by Simulating Password-Cracking Algorithms* (2012):
  <https://ieeexplore.ieee.org/document/6234437>
