# sso-gateway

**Category:** web · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A SAML relying party. It verifies the signature on the assertion and then
> reads the subject out of the assertion — two separate operations.

```
http://<host>:8111/
```

## What you get

| file | notes |
|------|-------|
| `dist/valid_response.b64` | a genuine, correctly signed response for `intern@paperdesk.local` |

## Objective

Arrive as `admin@paperdesk.local`.

## Notes

* No guessing: you cannot forge the signature, and you do not need to. The
  handout is valid as it stands — it just is not an admin.
* Verification and identity extraction are not the same step. Ask what each one
  actually looks at, and whether they can be made to disagree.
* The signature covers a *reference*. Nothing stops a document from containing
  more than one of the thing it references.
