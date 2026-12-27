# paperdesk console (ruby) — solution

```
rectf26{rubyj41l_w0rd_b0und4r13s_h4v3_g4ps}
```

## 1. Read the filter as a regex

```ruby
BAN = /\b(system|exec|spawn|fork|eval|open|read|write|require|load|
         send|public_send|method|call|instance_eval|class_eval|
         Kernel|File|IO|Dir|flag|cat)\b/
```

The `\b` anchors are the whole story. A word boundary is a transition between
a word character (`[A-Za-z0-9_]`) and a non-word character. In `__send__` the
characters either side of `send` are underscores — word characters — so there is
no boundary, and `\bsend\b` does not match. Ruby's own alias, `__send__`,
walks straight through a list that clearly meant to ban `send`.

Try it:

```
> __send__(:system, "id")
blocked: system is not allowed
> __send__(("sys"+"tem").to_sym, "c"+"at /fl"+"ag")
rectf26{rubyj41l_w0rd_b0und4r13s_h4v3_g4ps}
```

The first is blocked on the *argument*, not the call: `:system` is still the
literal word. The second never writes it — the symbol is built at runtime.

## 2. Why each step works

* `__send__` is defined on `Object`, so it is available on `self` inside the
  `eval`'s binding, and it takes `(name, *args)` exactly like a normal call.
* `("sys"+"tem")` is a `String`; `.to_sym` (`to_sym` is not on the list) turns
  it into the symbol `:system`. The source text contains `sys` and `tem`, never
  `system`.
* the command string is assembled the same way, so `cat` and `flag` are never
  written either.

Other routes exist and are worth knowing: `115.chr + "y" + ...` builds the name
from integers, and `[115,121,115,116,101,109].pack("C*")` does the same in one
call. Percent literals (`%q(system)`) do **not** help here, because the text is
still there — this filter's weakness is the boundary, not the quoting.

## 3. Run it

```
$ python3 solution/solve.py
[*] payload: __send__(("sys"+"tem").to_sym, "c"+"at /fl"+"ag")
paperdesk console 1.1 (ruby 3.3.14)
One expression per line.
> rectf26{rubyj41l_w0rd_b0und4r13s_h4v3_g4ps}
```

## 4. The fix (and why a longer list is not one)

`__send__` cannot simply be added to the list: it is Ruby's escape hatch for
code that legitimately needs to call by name, and the next alias (`send` with
`__method__`, `Symbol#to_proc`, `method_missing`) would inherit the same gap.
A boundary-based blocklist is a guess about how a program will be spelled.

The structural answer is the same as for the other jails in this set: do not
`eval` untrusted input in the daemon's own process. Ruby gives you a real
boundary for this — `$SAFE` is gone, but a separate process with no filesystem
access, or running the expression under a permission set that cannot read the
secret, is not.

## References

* Ruby regexp documentation, *anchors and character classes* (`\b` word
  boundaries):
  <https://ruby-doc.org/core-3.3.0/Regexp.html>
* Ruby documentation, `Object#send` and `Object#__send__` — including the note
  that `__send__` exists precisely so user code cannot shadow it:
  <https://ruby-doc.org/core-3.3.0/Object.html#method-i-send>
* Ruby documentation, `String#to_sym`, `Integer#chr`, `Array#pack` — the other
  ways to build a name at runtime:
  <https://ruby-doc.org/core-3.3.0/String.html#method-i-to_sym>
* OWASP, *Code injection*:
  <https://owasp.org/www-community/attacks/Code_Injection>
* CWE-95, *Eval injection*: <https://cwe.mitre.org/data/definitions/95.html>
