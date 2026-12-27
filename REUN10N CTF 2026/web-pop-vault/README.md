# Notebox

**Category:** web · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Notebox takes note bundles from operators: base64 of a serialised note, or of
> a draft that carries the note it was made from. After CVE-2026-144942 the
> import path was changed to accept only the two note classes, which is what
> the advisory recommended.

```
http://<host>:8085/
```

## Endpoints

| route | notes |
|-------|-------|
| `GET /` | import form |
| `POST /?r=import` | `bundle=<base64 serialised object>` |
| `GET /?r=notes` | show what you imported |

## Objective

`/var/lib/notebox/flag` is readable by the web user and by nothing else. Get
code execution and read it.

## Notes

* No guessing: the classes that make up the application are ordinary PHP, and
  the import contract is exactly what the form says it is.
* The allow-list is not wrong. It is just not the only unserialize in the
  request.
* Writes land under the document root, in `cache/`.
