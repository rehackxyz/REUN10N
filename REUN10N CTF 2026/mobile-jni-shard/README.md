# Coldstore Shard

**Category:** mobile · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Coldstore Shard is a key check with a Java shim and an arm64 native core.
> The release notes say the check "never runs where you can read it".

## What you get

| file | notes |
|------|-------|
| `dist/coldstore-shard.apk` | the app; `lib/arm64-v8a/libshard.so` is stripped |

## Objective

Recover the shard key. The app's own checker tells you how far a guess got.

## Notes

* No physical device is required. Two routes that work: an API 21+ AVD with
  this APK installed, or `qemu-aarch64` straight on the `.so` from your
  laptop (the `qemu-user` package, plus the arm64 sysroot from your cross
  toolchain).
* You are allowed to link against, dlopen, or otherwise drive the library —
  the challenge is the code, not a sandbox escape.
* The library is position independent and has no dependencies, so it will load
  anywhere.
