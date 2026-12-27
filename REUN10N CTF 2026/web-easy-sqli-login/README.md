# Staff Desk

**Category:** web · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A staff sign-in page. One technician account, one admin account, and an admin
> password nobody could guess.

```
http://<host>:8104/
```

## Objective

Sign in as the admin and read the flag.

## Notes

* No guessing: the admin password is random, and it is not the point.
* Think about how the username you type reaches the database. Does the
  application treat it as a *value* or as part of the *query*?
* If a payload works but lands you on the wrong account, you are close — the
  database decides which row comes back first.
