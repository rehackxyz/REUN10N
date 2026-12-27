# Authoriser

**Category:** pwn · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A ticket authoriser. It reads a ticket, says "ticket recorded", and exits.
> The function that prints the flag wants a specific ticket number.

```
nc <host> 8106
```

## What you get

| file | notes |
|------|-------|
| `dist/poprdi` | the service binary, symbols intact |

## Objective

Get the flag printer to accept your ticket.

## Notes

* No guessing: the same 64-byte buffer as the first challenge, except the
  destination function now takes an argument.
* On x86-64, the first argument to a function is not on the stack. Find out
  where it is, and find a gadget that puts a value there.
* If it still dies after you land on the right function, check the stack
  alignment before calling into libc.
