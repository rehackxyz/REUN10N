# Gateway

**Category:** web · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A NetScaler-style gateway. Sign-in works, the admin console exists, and the
> appliance has three tenants configured.

```
http://<host>:8110/
```

## Objective

Read the configuration export for the tenant you are *not* scoped to.

## Notes

* No guessing: the login handler does something with your request body that a
  correct implementation would not. Compare a well-formed login with a
  malformed one and read both responses closely.
* What you get back is not the answer; it is somebody else's session. Treat it
  as a credential and see how far it gets you.
* Being an admin is not the same as being allowed to read every tenant. Check
  what the session is scoped to, and what the export route checks.
