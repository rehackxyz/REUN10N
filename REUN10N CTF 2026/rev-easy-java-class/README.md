# Licence Desk

**Category:** rev · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A Java licence check. "The key is not a string in the file" — true, and not
> the same thing as "the key is not in the file".

## What you get

| file | notes |
|------|-------|
| `dist/Checker.class` | compiled, run with `java -cp dist Checker` |

## Objective

Recover a key the checker accepts. It prints the flag when you do.

## Notes

* No guessing: `strings` on a class file is a fair first move, and its failure
  is a hint about *how* the comparison is done.
* The JDK ships a disassembler. Use it.
* A class file keeps names, so you can start from the method that does the
  checking rather than from the entry point.
