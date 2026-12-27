# Coldstore Lathe

**Category:** mobile · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Coldstore Lathe has no key to check and no secret to store. It has a program,
> and it runs it. The output is the key.

## What you get

| file | notes |
|------|-------|
| `dist/coldstore-lathe.apk` | the app; `classes.dex` plus `assets/program.bin` |

## Objective

Recover the key that the lathe cuts.

## Notes

* No device is required. Everything the machine does is decided by two files
  that ship inside the APK.
* `assets/program.bin` is not plaintext bytecode.
* A decompiler will show you the machine's instruction set, but not what any
  particular program means. That part is yours.
