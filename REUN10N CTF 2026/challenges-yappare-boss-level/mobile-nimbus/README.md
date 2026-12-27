# Nimbus

**Category:** mobile · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Northwind's internal notes app keeps a recovery code in its private storage.
> A recovery gateway exchanges a valid code for the flag.

## What you get

| file | notes |
|------|-------|
| `dist/nimbus.apk` | the app — a signed debug build |

## Recovery gateway

```
http://<host>:8124/
```

## Objective

Recover the vault's recovery code from the app, then redeem it at the gateway.

## Notes

- The intended environment is an Android emulator or a device with `adb`
  (API 21+): `adb install nimbus.apk`.
- Static analysis of the APK is fair game too.
- No guessing: everything you need is in the APK and the gateway.
