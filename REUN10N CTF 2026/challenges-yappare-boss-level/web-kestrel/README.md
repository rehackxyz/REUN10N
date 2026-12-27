# Kestrel

**Category:** web · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Kestrel Rescue publishes its wildlife intake log on an internal reporting
> view. Staff can sort the log by any column and in either direction.

```
http://<host>:8099/
```

## Endpoints

| route | notes |
|-------|-------|
| `GET /` | the intake log |
| `GET /report` | sortable report — `order` (column) and `sort` (direction) |

## Objective

The platform flag sits outside the web root. Get there.

## Notes

- No guessing: every step is derivable from what the service returns.
- The reporting view is read-only.
