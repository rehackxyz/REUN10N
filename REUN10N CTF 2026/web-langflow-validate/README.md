# flowbench

**Category:** web · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A node-editor service with a "validate component" endpoint. It compiles and
> runs what you send, and it only trusts the network.

```
http://<host>:8107/
```

## What it is

| route | notes |
|-------|-------|
| `GET /` | the editor |
| `GET /docs` | the API contract |
| `POST /api/v1/validate/code` | `{"code": "..."}`, runs it, returns captured output |

## Objective

Read `/opt/flowbench/flag` from the server.

## Notes

* No guessing: the docs describe the endpoint precisely. Start by asking what
  it does with your code, and who is allowed to ask.
* There is a filter. It is a list of strings, and strings can be built at
  runtime — the interesting question is what *else* the filter misses.
* This challenge needs two separate weaknesses to line up; fixing either one
  breaks it.
