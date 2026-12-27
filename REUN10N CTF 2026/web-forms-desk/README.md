# Forms Desk

**Category:** web · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Forms Desk is the operator console for a forms product. It has two element
> consoles — an index and a search — that both take `criteria[...]` from the
> query string. After the March security release, only one of them changed.

```
http://<host>:8083/
```

Demo operator account: **desk / desk** (`POST /?r=login`, then the session
cookie carries you).

## The consoles

| route | notes |
|-------|-------|
| `/?r=index` | element index, takes `criteria[...]` |
| `/?r=search` | element search, takes `criteria[...]` |

## Objective

The secret is a row in the desk database (`secrets`), not a file. Extract it.

## Notes

* No guessing. Compare what the two consoles do with the same input, and read
  what the fix actually claimed to do.
* The response never contains the flag, so you will need a way to ask the
  database yes/no questions.
* One request per bit is fine; the console is fast.
