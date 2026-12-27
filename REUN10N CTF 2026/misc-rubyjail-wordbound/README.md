# paperdesk console (ruby)

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An internal Ruby console: one expression, evaluated, result printed. The
> blocklist names the call primitives it wants to forbid.

```
nc <host> 8094
```

## Objective

`/flag` is on the host, readable by the user the console runs as.

## Notes

* No guessing: the console tells you which word it matched, and it tells you
  whether it matched a word or a substring.
* The list is about method *calls*. Ruby has more than one name for the same
  method, and a method name is not a fixed piece of text.
* Backticks and backslashes are rejected separately, so no shell-literal or
  hex-escape shortcuts.
