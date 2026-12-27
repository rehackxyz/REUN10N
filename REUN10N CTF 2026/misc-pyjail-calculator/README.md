# paperdesk calculator

**Category:** misc · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A shared calculator for a small ops team: connect, send one Python
> expression, get the result. Someone added a filter after an incident, and the
> filter works on the text of your expression.

```
nc <host> 8091
```

## Objective

`/flag` is on the host the calculator runs as. Read it.

## Notes

* No guessing: the filter prints exactly which word it objected to, so you can
  map its edges before you try anything clever.
* The evaluator is real Python with real builtins. It is the *source text*
  that is being checked, and source text and runtime values are not the same
  thing.
* One line, 600 characters.
