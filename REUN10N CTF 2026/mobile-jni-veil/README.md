# Coldstore Veil

**Category:** mobile · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The shard check was too readable, so the next release hid it: the core is
> `static`, the table is encrypted with a runtime keystream, and the control
> flow is a flattened state machine. The APK exports one symbol.

## What you get

| file | notes |
|------|-------|
| `dist/coldstore-veil.apk` | the app; `lib/arm64-v8a/libveil.so`, stripped |

## Objective

Recover the veiled key.

## Notes

* No physical device is required; an emulator or `qemu-aarch64` on the `.so`
  will both work.
* You do not get a `vault_check` to call this time. Think about what the one
  remaining export actually is, and what it needs in order to run.
* The obfuscation hides the algorithm, not the behaviour.
