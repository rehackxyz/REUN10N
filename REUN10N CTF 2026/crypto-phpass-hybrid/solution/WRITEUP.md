# WordPress Editor — solution

```
rectf26{falcon!}
```

## 1. Read the hash

```
editor:$P$8b89m.LK8j0xs7NhutehC.wvAC0hSN0
```

`$P$` is phpass, the hasher WordPress has used for two decades. The character
after the prefix encodes the iteration count: it is an index into the
`./0-9A-Za-z` alphabet, so `8` is index 10, i.e. 2^10 = 1024 rounds. Low — the
default is 2^13 — which is the only reason this is crackable on a CPU.

The chain is: `md5(salt || password)`, then 1024 times `md5(hash || password)`.

## 2. Pick the attack

The handout says "word plus one of `! @ # $`". That is a hybrid attack with a
one-character mask at the end:

```bash
hashcat -m 400 -a 6 wp_users.txt words.txt ?s
john --format=phpass wp_users.txt        # with a rule appending punctuation
```

`?s` is the "special" charset, which is bigger than the four characters here —
worth restricting with `-1 '!@#$' -a 6 ... ?1` if you care about finishing
quickly.

## 3. The solver

`solution/solve.py` implements phpass directly (the MD5 chain plus the
bcrypt-style base64 encoding phpass uses) and tries four suffixes per word:

```
[*] editor: $P$8b89m.LK8j0xs7NhutehC.wvAC0hSN0  (2^10 iterations)
[*] hybrid: 5000 words x 4 suffixes = 20,000 candidates
[+] password: falcon!
```

Eight seconds on one core, because 1024 MD5s per candidate is about a
millisecond.

## 4. The two knobs that decided this challenge

1. **The iteration count.** At 2^10 this is 20,000 candidates in 8 seconds. At
   WordPress's default 2^13 it would be about a minute. At a modern 2^15 it
   would be several minutes on this CPU — still crackable, because the wordlist
   is small, which is the uncomfortable truth about phpass: it is cheap enough
   that a *small* dictionary always fits.
2. **The suffix set.** One punctuation character is 2 bits of entropy. It
   multiplies the dictionary by four and changes nothing about whether the
   password is guessable.

`falcon` is rank 2129 in rockyou, so this is a word that would never survive a
real crack — the only reason the hash is interesting is that the cost factor
makes you think about budget instead of brute force.

## 5. What to use instead

WordPress still ships phpass for compatibility but supports bcrypt and Argon2
through plugins; the recommendation is bcrypt with a calibrated cost.

## Reproducing

```bash
python3 solution/solve.py
```

## References

* Openwall's phpass (the library WordPress uses) — the algorithm and the
  portable hash format: <https://www.openwall.com/phpass/>
* hashcat wiki, *Example hashes* (mode 400, phpass):
  <https://hashcat.net/wiki/doku.php?id=example_hashes>
* WordPress developer handbook, *Password hashing*:
  <https://developer.wordpress.org/reference/functions/wp_hash_password/>
* OWASP Password Storage Cheat Sheet (bcrypt/Argon2 guidance):
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
* RockYou wordlist provenance:
  <https://en.wikipedia.org/wiki/RockYou#Data_breach>
