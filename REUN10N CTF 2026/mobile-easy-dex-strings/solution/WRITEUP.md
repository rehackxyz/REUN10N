# Three Pieces — solution

```
rectf26{thr33_p13c3s}
```

## 1. The DEX string table

`classes.dex` starts with `dex\n035\0`, then a header. At offset `0x38` is
`string_ids_size` and at `0x3C` `string_ids_off`; that table holds a file
offset per string. Each string is a uleb128 length, the UTF-8 bytes, and a NUL.

```python
count, table = struct.unpack_from("<II", data, 0x38)
```

You do not strictly need that: `strings classes.dex` usually works, because the
table is plain text. Writing the 15 lines of parser is just tidier, and it gives
you the strings in table order.

## 2. The fragments are labelled

```
[*] numbered fragments found: {1: 'rectf26{', 2: 'thr33', 3: '_p13c3s}'}
rectf26{thr33_p13c3s}
```

The app sorts by the `PDn:` prefix and appends the remainder. That is the
obfuscation: splitting the constant, so a naive `grep rectf26` misses it. It
does not survive an actual look at the string table, because every fragment has
to be *somewhere* to be concatenated at runtime.

## 3. What actually hides data in an APK

| approach | survives static analysis? |
|----------|---------------------------|
| split constants | no — the table has every piece |
| build at runtime from arithmetic | mostly — but the inputs are still constants |
| encrypt with a key from the server | yes, until you also capture the key |
| native library + obfuscation | raises cost, no more |
| string encryption (e.g. DexGuard) | raises cost; runtime dumping or `frida` recovers it |

The robust answer is not to ship the secret at all.

## 4. Reproducing

```bash
./src/build.sh
python3 solution/solve.py
```

## References

* Android DEX format, `string_ids` and *string data item*:
  <https://source.android.com/docs/core/runtime/dex-format>
* OWASP MASTG, *MASTG-TECH-0006* (static analysis of DEX):
  <https://mas.owasp.org/MASTG/techniques/android/MASTG-TECH-0006/>
* `dexdump` / `baksmali` from the Android tools:
  <https://source.android.com/docs/core/runtime/dalvik-bytecode>
* jadx, for the readable version: <https://github.com/skylot/jadx>
