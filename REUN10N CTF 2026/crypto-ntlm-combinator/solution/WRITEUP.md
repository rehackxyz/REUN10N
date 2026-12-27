# Cached Credential — solution

```
rectf26{monkeydragon}
```

## 1. Read the hash

```
svc-field:1002:aad3b435b51404eeaad3b435b51404ee:e34f0031dacd2fffb522000d3955b748:::
```

That is the pwdump layout: `user:uid:LM:NT:::`. The LM half is the well-known
constant `aad3b...ee` (LM disabled), the NT half is what matters. NTLM is MD4
over the UTF-16LE password with **no salt**, so it is a pure offline target.

## 2. Pick the attack

The handout says "two words, run together". That is a combinator attack: pair
every word with every other word, in order.

```bash
hashcat -m 1000 -a 1 hashes.txt words.txt words.txt
john --format=nt --wordlist=words.txt --rules
```

`-a 1` is the part people get wrong; `-a 0` would only try single words and
`-a 3` would brute force a mask nobody asked for.

## 3. The solver

`solution/solve.py` does the same thing in Python: a nested loop over the 500
words, MD4 each candidate, compare. `monkey` (rank 14) and `dragon` (rank 85)
are early in the list, so the pair is found after about 7,000 candidates.

```
[*] svc-field: NTLM e34f0031dacd2fffb522000d3955b748
[*] combinator: 500 x 500 = 250,000 candidates
[+] password: monkeydragon
```

## 4. Why this is a lesson and not just a puzzle

A combinator attack is cheap because the *entropy* is tiny: 500 words squared is
250k, which any CPU chews through. Two common words is not a stronger password
than one - it is a different dictionary entry. The mitigation is not a longer
word, it is a password that is not in the dictionary at all, or a KDF that
makes each guess expensive (which is what the other four challenges in this set
are about).

## Reproducing

```bash
python3 solution/solve.py
```

## References

* RockYou, the 2009 breach the wordlist comes from:
  <https://en.wikipedia.org/wiki/RockYou#Data_breach>
* hashcat wiki, *Example hashes* (mode 1000, NTLM) and *Combinator attack*:
  <https://hashcat.net/wiki/doku.php?id=example_hashes> and
  <https://hashcat.net/wiki/doku.php?id=combinator_attack>
* John the Ripper jumbo docs, `--format=nt` and rules:
  <https://www.openwall.com/john/doc/>
* MS-NLMP, the NTLM specification (why there is no salt):
  <https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/b38c36ed-2804-4868-a9ff-8dd3182128e4>
* NIST SP 800-63B, *Digital Identity Guidelines* — memorized secrets and why
  dictionary-checking is required:
  <https://pages.nist.gov/800-63-3/sp800-63b.html>
