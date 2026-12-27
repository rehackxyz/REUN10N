# Portal

**Category:** web · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A small internal portal: sign in with any username, get a session, and there
> is an admin area you are not supposed to reach.

```
http://<host>:8102/
```

## What the service does

| route | notes |
|-------|-------|
| `GET /` | sign-in form, or who you are if you already have a session |
| `POST /login` | any username, no password |
| `GET /admin` | admin area, gated on something |

## Objective

Read the admin page and its flag.

## Notes

* No guessing: sign in, then look at what the browser is now sending back.
* The portal shows you your own role, which is a hint about where the role
  actually lives.
* Nothing here is a memory bug or a strange payload — it is a question about
  *who is allowed to decide who you are*.
