# Paperdesk

**Category:** web · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Paperdesk turns operator-written "display markup" into the screen an e-ink
> device shows. It uses the same templating engine as the upstream product, and
> renders whatever markup you give it.

```
http://<host>:8084/
```

## The service

| endpoint | what it does |
|----------|--------------|
| `POST /api/register` | `{email, password}` → `{api_token}` (self-service) |
| `POST /api/devices` | `{name}` → `{device_id}` |
| `POST /api/display/update` | `{device_id, markup}` → renders and stores the screen |
| `GET /api/display/latest` | your last rendered screen |

Authenticate with `Authorization: Bearer <api_token>`.

## Objective

The platform secret is in the application's environment file, on the server,
outside anything the API returns on purpose. Read it.

## Notes

* No guessing: the render endpoint is documented, the templating engine is a
  public library, and its syntax is public too.
* Rendering is the product feature, not a bug in the request handling. Think
  about what a template engine does with the template.
