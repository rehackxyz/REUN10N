# Countdown

**Category:** forensics · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A ministry employee received a "Happy New Year 2025" email. The mail gateway
> quarantined the attachment before anyone opened it. Now it is yours.

## Handout

`New_Year_2025.zip` — the quarantined attachment, exactly as delivered.

## Objective

Investigate the attachment and work out what the dropper does. Along the way
you will recover five hex identifiers left at five stages of the chain.

They make up the flag in the order the dropper reveals them:

```
rectf26{<id1>_<id2>_<id3>_<id4>_<id5>}
```

## Notes

- Everything you need is inside the file. No network access is required.
- Follow the chain: there is no guessing — each step is a standard decoding or
  analysis task once you see what the previous step points at.
- Static analysis only; the sample is Windows-oriented.
