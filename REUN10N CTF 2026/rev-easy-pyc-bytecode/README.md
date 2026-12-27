# Compiled Checker

**Category:** rev · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The licence desk again — but this time only the compiled bytecode ships. No
> source, and nothing readable in the file.

## What you get

| file | notes |
|------|-------|
| `dist/checker.pyc` | compiled, Python 3.14 |

```bash
python3 dist/checker.pyc        # needs a 3.14 interpreter
```

## Objective

Recover a key the checker accepts. It prints the flag when you supply it.

## Notes

* No guessing: the file is a `.pyc`, and the format is documented. The first
  bytes are a header, the rest is a marshalled code object.
* Python's standard library can read its own bytecode — you do not need a
  decompiler, though one will also work.
* Look at the *constants* of the code objects, not just the messages printed
  on screen. The key is stored in a form that is only decoded at runtime.
