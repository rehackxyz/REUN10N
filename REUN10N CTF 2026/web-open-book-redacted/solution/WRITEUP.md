# Open Book: Redacted — solution

```
rectf26{th3_f1lt3r_r3writ3s_wh4t_1t_s33s}
```

## 1. Reading the router

`/?page=changelog` and friends are served by:

```php
$page = $_GET['page'] ?? 'home';
if (!is_string($page) || preg_match('#\.\.|/etc|/proc|base64|string\.|dechunk|data:|expect://#i', $page)) {
    http_response_code(400); exit("rejected: page name not allowed\n");
}
ob_start();
include $page . '.php';
$body = preg_replace('/rectf26\{[^}]*\}/', 'rectf26{redacted}', ob_get_clean());
echo $body;
```

Three things to notice.

1. The blocklist only kills the previous generation of payloads: `..`, the
   common filters (`base64`, `string.*`, `dechunk`) and the odd wrapper. It does
   not stop stream wrappers as such, and it does not stop `convert.iconv.*`.
2. The suffix `.php` is still appended to whatever we pass, so any wrapper
   payload must let the suffix land *inside* `resource=` — exactly as in the
   easy version.
3. The response filter is a byte-level regex run on the finished output. It
   can only redact text it can *see*.

The runbook gives the target: the platform secret is `/var/www/flag.php`, a
bare value rather than a script, one directory up from the document root. An
absolute path needs no `..`, so the blocklist stays happy.

## 2. First attempt — and why the filter bites

```
/?page=php://filter/resource=/var/www/flag
```

`include` resolves that to `.../resource=/var/www/flag.php`, prints the bare
value — and the response comes back as

```
rectf26{redacted}
```

That is the whole puzzle: *the reading is already solved, the filter is not.*
Anything that keeps the secret as plain bytes in the response is rewritten.

## 3. Encoding past the filter

The filter matches bytes; a character-set conversion changes the bytes. Add
`convert.iconv.UTF-8.UTF-16` as a read filter and the same file comes back as
UTF-16, where `r\0e\0c\0t\0f\02\06\0{` never matches the pattern:

```
/?page=php://filter/convert.iconv.UTF-8.UTF-16/resource=/var/www/flag
```

Decode the body as UTF-16 and the secret is there. `base64` is on the
blocklist, which is what pushes players towards the iconv family — and, for
the curious, towards the `convert.iconv` chain technique that can build
arbitrary content from nothing.

## 4. Reproducing

```bash
docker compose up -d --build
python3 solution/solve.py --url http://127.0.0.1:8081
# [+] decoded as utf-16
# rectf26{th3_f1lt3r_r3writ3s_wh4t_1t_s33s}
```

`solution/run.sh` does up → solve → tear down in one step, which is what the
house verifier runs.

## References

* PHP manual, `php://` stream wrapper and `convert.iconv.*` filters:
  <https://www.php.net/manual/en/wrappers.php.php> and
  <https://www.php.net/manual/en/filters.convert.php>
* Local file inclusion, wrapper-based source disclosure (the technique used
  here): <https://github.com/swisskyrepo/PayloadsAllTheThings/tree/master/File%20Inclusion>
* OWASP WSTG, testing for local file inclusion:
  <https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/11.1-Testing_for_Local_File_Inclusion>
* CVE-2018-12613 — phpMyAdmin's router included a user-controlled page and the
  fix was bypassed with an encoding trick, the same "the filter sees something
  else than PHP does" failure mode:
  <https://nvd.nist.gov/vuln/detail/CVE-2018-12613>
* Synacktiv, *PHP filter chains: file read from error-based oracle* — what
  `convert.iconv` chains can be pushed to when plain encoding is not enough:
  <https://www.synacktiv.com/en/publications/php-filter-chains-file-read-from-error-based-oracle.html>
* CVE-2021-3129 (Laravel Ignition) — a real case where attacker-controlled
  content reaching a file that gets included produced RCE:
  <https://nvd.nist.gov/vuln/detail/CVE-2021-3129>
