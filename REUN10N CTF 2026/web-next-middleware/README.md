# atlas

**Category:** web · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A workspace app. Authentication is a middleware check, and the export route
> believes it can tell internal callers from external ones.

```
http://<host>:8108/
```

## Routes

| route | notes |
|-------|-------|
| `GET /dashboard` | gated by middleware |
| `GET /api/internal/export` | the nightly export |

## Objective

Read the export.

## Notes

* No guessing: read the 307. Something decides whether middleware runs at all,
  and it is not just your cookie.
* The export has its own idea of who is calling. The 403 tells you what it is
  looking at.
* Two independent mistakes have to line up — either one alone leaves you locked
  out, which is the point of a chain.
