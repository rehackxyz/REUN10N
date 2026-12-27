# paperdesk lua console

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The dashboard's expression console: one Lua line, evaluated in a sandbox, with
> `os`, `io`, `debug` and the rest removed from the sandbox table. A text filter
> rejects those names too.

```
nc <host> 8095
```

## Objective

`/flag` is on the host, readable by the user the console runs as.

## Notes

* No guessing: the console reports the word the filter matched, and errors from
  the sandbox come back verbatim.
* The removal is done on a table. Ask yourself what that table does when it does
  not have a key.
* Lua builds strings with `..`, and the filter is a substring match.
