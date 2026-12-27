# Native Check

**Category:** mobile · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The same app, with the check compiled into C and loaded with
> `System.loadLibrary`. The developer says the licence is "not in the APK
> anymore".

## What you get

| file | notes |
|------|-------|
| `dist/paperdesk-native.apk` | the application package |

## Objective

Recover the licence, which is the flag.

## Notes

* No guessing: an APK that uses native code carries the compiled library with
  it, for every CPU it ships.
* It is an ordinary ELF file, and it has strings and data sections like any
  other.
* The constant is not plain text, but the marker in front of it tells you where
  to start, and the transformation is the simplest one there is.
