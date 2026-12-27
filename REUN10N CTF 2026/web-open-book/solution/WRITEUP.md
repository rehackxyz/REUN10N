# Open Book — writeup

**Category:** web · **Difficulty:** medium · **Flag:** `rectf26{stream_wr4pp3rs_byp4ss_th3_suff1x}`

## Premise as the player sees it

The router is three lines:

```php
$page = $_GET['page'] ?? 'home';
include $page . '.php';
```

`?page=runbook` includes `runbook.php` from the Apache working directory
(`/var/www/html`). The changelog says configuration was "moved out of the web
root", i.e. `/var/www/flag.php` — one level up.

## The trap

The obvious move is `?page=../flag`. It resolves to `/var/www/flag.php` and the
flag looks like it should be right there, but the answer is `403 Access denied.`.

Nothing was sanitised — the file really was included. The reason is that
`include` **executes**. `flag.php` is code, and its code prints "Access denied."
The secret lives in the file's bytes, not in its output.

Traversal alone cannot recover bytes from a file that PHP is going to compile,
and the `.php` suffix glued onto the end rules out the usual follow-up of reading
a non-PHP file (there is no `/var/www/flag`).

## Getting the bytes

PHP stream wrappers are resolved *before* the include machinery sees the path, and
whatever the wrapper returns is what gets compiled. `php://filter` lets us read the
resource and transform it while reading:

```
?page=php://filter/convert.base64-encode/resource=../flag
```

which becomes

```
php://filter/convert.base64-encode/resource=../flag.php
```

Two details make this work:

1. The `resource=` target is resolved relative to the same working directory, so
   the traversal still lands on `/var/www/flag.php`.
2. The `.php` the router appends ends up *inside the resource path*, which is
   exactly where we want it — the suffix is not a filter on the wrapper itself.

The stream handed to the compiler is now a base64 string. Base64 contains no
`<?php` opening tag, so the compiler emits it as inline HTML instead of running
it, and the whole source of `flag.php` comes back in the response body:

```
$FLAG = 'rectf26{stream_wr4pp3rs_byp4ss_th3_suff1x}';
```

## Solve

```bash
docker compose up -d --build          # or use the challenge host
python3 solve.py --url http://127.0.0.1:8080
```

`solve.py` first confirms the honest include leaks nothing, then performs the
filter read, base64-decodes the disclosed source and extracts the flag.

## Why the difficulty is "medium", not "easy"

- The traversal works and looks successful, so the natural next step is to assume
  the flag is guarded rather than executed.
- The suffix the router appends has to be recognised as harmless in this specific
  wrapper position — players who assume it breaks `php://filter` stop early.
- The output appears as a wall of base64 with no HTML around it, which sometimes
  gets mistaken for an error page.

## References

- PHP Manual — the `php://` wrapper, and the note that filtered data is handed to
  the parser: <https://www.php.net/manual/en/wrappers.php.php>
- Horizon3.ai, "Ticket to Shell: Exploiting PHP Filters and Cnext in osTicket"
  (CVE-2026-22200) — real-world arbitrary file read through injected `php://filter`
  chains: <https://horizon3.ai/attack-research/attack-blogs/ticket-to-shell-exploiting-php-filters-and-cnext-in-osticket-cve-2026-22200/>
- CVE-2023-49544, Customer Support System 1.0 — LFI via the wrapper filter,
  source disclosure: <https://github.com/geraldoalcantara/CVE-2023-49544>
- Synacktiv, "PHP filter chains: file read from error-based oracle" (2024) — the
  technique class this challenge sits in:
  <https://www.synacktiv.com/publications/php-filter-chains-file-read-from-error-based-oracle>
- OWASP WSTG, "Testing for Local File Inclusion":
  <https://owasp.org/www-project-web-security-testing-guide/>
