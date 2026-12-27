# paperdesk scratchpad

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An internal scratchpad that `eval`s one PHP statement per connection. After a
> review it rejects quote characters, backticks, and the names of the obvious
> dangerous functions.

```
nc <host> 8093
```

## Objective

`/flag` is on the host, readable by the user PHP runs as.

## Notes

* No guessing: the filter names what it rejected, so you can characterise it in
  a couple of requests.
* Removing the quote characters removes string *literals*. PHP has other ways
  to produce a string, and it does not care where a string came from.
* The statement still runs with full language features apart from that filter.
