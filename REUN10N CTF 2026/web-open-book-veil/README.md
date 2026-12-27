# Open Book: Veil

**Category:** web · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> open-book 2.2 added the field-notes console: operators post a note with the
> release token and read it back through the router like any handbook page.
> Notes live outside the document root. The compliance filter from 2.1 is
> still in front of every response.

```
http://<host>:8082/
```

## The appliance

* PHP 8.3 on Apache, document root `/var/www/html`
* handbook pages are flat files there; field notes are written to
  `/var/www/notes` and loaded back with `include`
* the platform secret is `/var/www/private/flag` — a bare value, no extension,
  and the router appends `.php` to whatever it is asked for
* the release token ships inside the application; the ops channel rotates it

## What is in the box

Nothing to download; the site is the whole challenge. `dist/README.txt` holds
the same deployment notes your players get.

## Deploying it

```bash
docker compose up --build      # serves on 127.0.0.1:8082
```

Single container, no external dependencies. Notes accumulate in
`/var/www/notes` for the life of the container; restarting the service resets
them, and nothing else carries state between attempts.
