# Coldstore Field

**Category:** mobile · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A support engineer could not reproduce a sync bug, so they took an
> `adb backup` of the customer's phone and attached it to the ticket together
> with the app itself. The ticket is still open.

## What you get

| file | notes |
|------|-------|
| `dist/field-notes.ab` | `adb backup` stream of the app's data |
| `dist/coldstore-field.apk` | the app that wrote it |

## Objective

The app keeps an encrypted "field note" in shared preferences. Recover it.

## Notes

* No device and no emulator are required: the backup is an ordinary container
  and the app is an ordinary APK.
* The backup was taken with default settings. Ask yourself what `adb backup`
  does with app data when nobody sets a password.
* The app's key derivation is not a secret in any meaningful sense — it is
  compiled into the APK, and the APK is right here.

## Taking your own backup (optional, needs a device or AVD)

```bash
adb backup -f mine.ab com.coldstore.field
```
