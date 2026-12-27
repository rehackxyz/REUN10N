# PHP2Shell: The Replay

**Category:** forensics · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A file-sharing host on the `paperdesk` estate died on 12 November 2026. The
> box is gone; the incident response pack survived. Reconstruct what happened
> and recover what was taken.

## What you get

| file | notes |
|------|-------|
| `dist/access.log` | Apache combined log, ~900 lines |
| `dist/waf-capture.http` | the raw request body the WAF kept from the first 500 |
| `dist/worker-pid-4412.state` | state dump of the php-fpm child taken by IR |

## Objective

The operator took a secret off the host. Recover it.

## Notes

* No guessing and no live server: every step is derivable from the three files,
  and the files agree with each other (same client, same session, same paths).
* One of the three files is not plain text all the way through. Look at how the
  request was framed before you look at what is in it.
* The dump records how its own contents were protected. You need the implant to
  read the dump, and the dump to name the implant's owner.
* The log has scanner noise in it. Not every request that mentions the same
  parameter is worth an hour.
