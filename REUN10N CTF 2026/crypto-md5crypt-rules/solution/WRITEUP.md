# Shadow Entry — solution

```
rectf26{pr1nc3ss}
```

## 1. Read the entry

```
j.harper:$1$hZ3kPq7m$X6c6TM0PyJKVju8sxHgGi0:1001:1001::/home/j.harper:/bin/sh
```

`$1$` is md5crypt: a salt (`hZ3kPq7m`) and 1000 rounds of MD5. It is a real KDF,
not a bare hash, so a mask attack is hopeless — but 1000 rounds is small enough
that a few hundred thousand *structured* candidates is fine.

## 2. Pick the attack: rules, not masks

The handout says the password is a word with leetspeak applied. That is what
rule files are for:

```bash
john --wordlist=words.txt --rules shadow.txt
hashcat -m 500 -r best64.rule passwd.txt words.txt
```

`best64.rule` (hashcat) and `john.conf`'s `[List.Rules:Wordlist]` both contain
the substitutions a person actually uses: `a->4`, `e->3`, `i->1`, `o->0`,
`s->5`, plus case and suffix tricks. The art is picking a rule set that is big
enough to hit this password and small enough to finish.

## 3. The solver

`solution/solve.py` writes the rule inline: for each word, try the word itself
and every combination of *up to two* leet substitutions, then verify with
libcrypt's `crypt(3)` (the same function the system uses to check logins, so no
risk of a subtly wrong reimplementation).

```
[*] j.harper: $1$hZ3kPq7m$X6c6TM0PyJKVju8sxHgGi0
[*] rule attack over 20000 words, up to two leet substitutions
[+] password: pr1nc3ss  (24 candidates)
```

`princess` is rank 6 in rockyou, so it falls out almost immediately once the
rule is right — the difficulty was knowing to apply a rule at all.

## 4. What the rule buys an attacker

An attacker who guesses `princess` gets nothing. An attacker who guesses
`princess` *and the 40 variants a rule file generates from it* gets
`pr1nc3ss`, `Princess`, `princess1`, `princess!` and so on. Rules are cheap to
apply and multiply the effective dictionary by 10-100x, which is why password
guidance moved away from "add a symbol" — everyone adds the same symbol.

## Reproducing

```bash
python3 solution/solve.py
```

## References

* hashcat wiki, *Rule-based attack*:
  <https://hashcat.net/wiki/doku.php?id=rule_based_attack>
* John the Ripper jumbo, *Rules* documentation:
  <https://www.openwall.com/john/doc/RULES.shtml>
* Morris, Thompson, *Password Security: A Case History* (1979) — the original
  argument that users pick from a small, predictable space:
  <https://dl.acm.org/doi/10.1145/359168.359172>
* Weir et al., *Password Cracking Using Probabilistic Context-Free Grammars*
  (2009) — the formal version of "the shape is guessable":
  <https://ieeexplore.ieee.org/document/5207632>
* Drepper's md5crypt description in the glibc manual:
  <https://www.gnu.org/software/libc/manual/html_node/crypt.html>
