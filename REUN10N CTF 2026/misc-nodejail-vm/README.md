# paperdesk expressions

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An internal dashboard evaluates one JavaScript expression per connection
> inside a `vm` context. The blocklist names the escape vocabulary: `process`,
> `constructor`, `require`, `globalThis`, `eval`, `Function`, `module`.

```
nc <host> 8092
```

## Objective

`/flag` is on the host, readable by the user the evaluator runs as.

## Notes

* No guessing: the evaluator tells you which word it rejected, and Node's
  documentation is candid about what `vm` is and is not.
* A blocklist matches characters. A language has more than one way to spell a
  name.
* After you are out of the context, the usual Node objects are all there.
