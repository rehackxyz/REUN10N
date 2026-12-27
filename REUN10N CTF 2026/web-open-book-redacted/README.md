# Open Book: Redacted

**Category:** web · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> open-book 2.1 shipped with the data-loss filter compliance asked for after
> the last incident. Anything shaped like a flag is rewritten before it
> reaches the client, and the router now rejects the obvious page names.

```
http://<host>:8081/
```

## The appliance

* PHP 8.3 on Apache, document root `/var/www/html`
* every handbook page is a flat file there and one router serves them all
* the platform secret is kept outside the document root — the runbook says
  where, and it says what shape the file has

## What is in the box

Nothing to download; the site is the whole challenge. `dist/README.txt` holds
the same deployment notes your players get.

## Deploying it

```bash
docker compose up --build      # serves on 127.0.0.1:8081
```

Single container, no external dependencies, no state to reset between attempts.
