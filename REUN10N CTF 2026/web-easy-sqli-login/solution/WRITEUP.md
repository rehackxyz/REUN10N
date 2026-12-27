# Staff Desk — solution

```
rectf26{qu3ry_bu1ld1ng_15_not_4_f0rm4tt1ng}
```

## 1. Find the injection

The form posts `user` and `pass`. A single quote in `user` breaks the query, and
the error is swallowed — but `' OR 1=1-- -` signs you in. The password field is
never checked, because the rest of the query is commented out.

## 2. Notice you landed on the wrong row

`' OR 1=1-- -` returns the *first* row the database has, which is the
technician:

```
signed in as tech — staff only area requires an admin desk
```

The injection worked, but `role` is not `admin`. This is worth internalising:
a tautology removes the password check, it does not choose your row. So aim at
the admin row explicitly:

```
user = ' OR role='admin'-- -
```

which becomes

```sql
SELECT user, role FROM users WHERE user = '' OR role='admin'-- -' AND pass = ''
```

and returns the admin. A `UNION SELECT 'x','admin'-- -` works too, and is the
more general form once the query shape is unknown.

## 3. Why the random password did not help

The password was 16 random bytes and it is irrelevant: the injection never
compares it. The lesson is that *secrecy of data* is not a control against a
*query-construction* bug. This is CWE-89.

The fix is a prepared statement with bound parameters:

```php
$st = $db->prepare('SELECT user, role FROM users WHERE user = ? AND pass = ?');
$st->execute([$u, $p]);
```

The value is sent to the database separately from the query text, so it can
never become syntax. Add rate limiting and a password hash (password_hash) and
you have a login form.

## 4. Going further

The medium and hard descendants of this challenge are: injection in an `ORDER
BY` (no placeholders allowed there — see *Forms Desk*), blind extraction when
output is not reflected, and second-order injection where the payload is stored
and later concatenated somewhere else.

## 5. Reproducing

```bash
docker compose up -d --build      # or: ./solution/run.sh
python3 solution/solve.py --url http://127.0.0.1:8104
```

## References

* OWASP, *SQL Injection*:
  <https://owasp.org/www-community/attacks/SQL_Injection>
* OWASP WSTG, *Testing for SQL Injection*:
  <https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/05-Testing_for_SQL_Injection>
* PortSwigger, *SQL injection* labs (including the tautology and UNION variants):
  <https://portswigger.net/web-security/sql-injection>
* CWE-89:
  <https://cwe.mitre.org/data/definitions/89.html>
* Bobby Tables, the canonical explainer: <https://bobby-tables.com/>
