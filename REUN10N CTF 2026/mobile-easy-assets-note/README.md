# Field Note

**Category:** mobile · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A tiny Android app that shows a bundled note. No network, no permissions, no
> database.

## What you get

| file | notes |
|------|-------|
| `dist/paperdesk-assets.apk` | the application package |

## Objective

Read the note and recover the flag from it.

## Notes

* No guessing: an `.apk` is a zip archive. You do not need a phone.
* Some parts of an APK are compiled (code, resources) and some are not. The
  part you want is the one that is not.
* `unzip -l` shows you the layout before you extract anything.
