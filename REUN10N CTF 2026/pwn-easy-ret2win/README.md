# Note Taker

**Category:** pwn · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A tiny note service. It reads a note, prints it back, exits. There is a
> function in the binary that prints the flag and is never called from
> anywhere.

```
nc <host> 8101
```

## What you get

| file | notes |
|------|-------|
| `dist/ret2win` | the service binary, symbols intact |

## Objective

Get the flag (`/flag` on the service host).

## Notes

* No guessing: this is the classic first stack overflow, with nothing added
  except the framing.
* The binary tells you a lot about itself — check what kind of executable it is
  and what functions it has before you reach for a debugger.
* The buffer is 64 bytes. Work out what sits directly after it on the stack.
* If your exploit lands on the right address but the service just dies, you are
  probably one gadget away from correct — think about alignment.
