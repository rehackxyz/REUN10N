# Status Desk

**Category:** web · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An internal status page. The homepage mentions where the old tooling lives
> "until the rewrite lands".

```
http://<host>:8103/
```

## Objective

Find the staff token and use it. The maintenance endpoint returns the flag
once the token checks out.

## Notes

* No guessing: the page tells you where to look.
* Web servers serve files, including files nobody meant to publish. Start by
  looking at what the old directory actually contains.
* Source code often carries the same secrets the running app does.
