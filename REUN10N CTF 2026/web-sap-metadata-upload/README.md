# Metadata Uploader

**Category:** web · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A development-server console for a large enterprise product. The design-time
> toolchain publishes model metadata through an uploader that has to work before
> anyone has logged in.

```
http://<host>:8109/
```

## What the console tells you

| detail | value |
|--------|-------|
| endpoint | `/developmentserver/metadatauploader` |
| fields | `CLIENT`, `OVERWRITE`, `FILENAME`, `uploadedFile` |
| upload root | `/var/www/data/uploads` |
| document root | `/var/www/html` |

## Objective

Get code running on the server, then read `/var/www/flag.txt`.

## Notes

* No guessing: the console documents the request shape. Send one and see what
  the server says about it.
* Three things are wrong with that endpoint. You need all three, and each one
  on its own is uninteresting.
* `FILENAME` is not just a name.
