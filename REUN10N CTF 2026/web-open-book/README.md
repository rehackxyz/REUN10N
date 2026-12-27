# Open Book

**Category:** web · **Difficulty:** medium · **Author:** RE:UN10N

Our on-call wiki got rewritten last sprint: the old YAML loader is gone and pages
are plain PHP includes rendered by a three-line router. It has been live for a
week and nobody has looked at it since.

The deploy-time secrets were moved out of the web root before launch, so the flag
is not sitting in a folder you can browse to.

## Connection

```
http://<host>:8080/
```

## Flag

`rectf26{...}`
