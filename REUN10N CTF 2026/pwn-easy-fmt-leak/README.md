# Greeting Service

**Category:** pwn · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> "Hello, <your name>" — the entire service. A flag sits in the process's
> memory from startup, and the service never prints it on purpose.

```
nc <host> 8105
```

## What you get

| file | notes |
|------|-------|
| `dist/fmt` | the service binary, symbols intact |

## Objective

Read the flag out of the process.

## Notes

* No guessing: the bug is in how the service prints your input, not in what it
  prints.
* Try sending format specifiers instead of a name and watch what comes back.
  `%p` is your friend; it shows you the stack.
* Once you know where your own buffer sits on the stack, you need something
  that prints a *string* at an address you choose.
* Watch out for NUL bytes: they end the format string, so where you put your
  address matters.
