# Keystone Notes

**Category:** mobile · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Keystone Notes keeps a "vault key" inside the app and checks whatever you
> type against it. The vendor's release notes claim the key is never stored.

You have the shipped APK: `dist/keystone-notes.apk`.

## Objective

Recover the vault key — it is the flag.

## What you get

| file | notes |
|------|-------|
| `dist/keystone-notes.apk` | signed release build, `classes.dex` only (no native code) |

## Notes

* You do not need a physical device. An Android emulator (AVD) will run the
  app, and static analysis of the APK is enough on its own.
* The app is not obfuscated. It is compiled, which is not the same thing.
* Everything you need is inside the APK; the app makes no network calls.

## Running it (optional)

```bash
adb install dist/keystone-notes.apk     # any API 21+ AVD
```

or take it apart:

```bash
unzip -o dist/keystone-notes.apk -d out
jadx -d src out/classes.dex
```
