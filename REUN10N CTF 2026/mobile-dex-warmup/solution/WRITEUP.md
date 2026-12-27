# Keystone Notes — solution

```
rectf26{unp4ck_th3_d3x_b3f0r3_y0u_run_1t}
```

## 1. Open the APK like the zip it is

An APK is a ZIP with a `classes.dex` inside. That file is the compiled Java, and
its **string table** is plain UTF-8: `jadx` shows you the decompiled class, and
`strings classes.dex` already shows the interesting material.

```bash
unzip -o dist/keystone-notes.apk -d out
jadx -d src out/classes.dex       # or: unzip + your own dex parser
```

`com.keystone.notes.Vault` is the whole challenge:

```java
private static final String TAPE   = "XXEXML74rGxiQkwo89mNOzdXW7B7AnXltNr8njN9G8+6q+bRVrWLQ0o=";
private static final String SCHED  = "2f137a51c4e9b026";

static String open() {
    byte[] tape = Base64.decode(TAPE, Base64.NO_WRAP);
    int[] s = sched();                       // the 8 bytes of SCHED, as ints
    byte[] out = new byte[tape.length];
    for (int i = 0; i < tape.length; i++) {
        int k = (s[i % s.length] ^ (i * 7)) & 0xff;
        out[i] = (byte) (tape[i] ^ k);
    }
    return new String(out);
}
```

So the flag is `base64(TAPE)` XORed with a rolling key built from an eight byte
schedule. Nothing is hidden: both constants are string literals.

## 2. Unwrap the tape

```python
tape  = base64.b64decode(TAPE)
sched = bytes.fromhex(SCHED)
plain = bytes(t ^ ((sched[i % 8] ^ (i * 7)) & 0xff) for i, t in enumerate(tape))
```

`solution/solve.py` does that without trusting a hardcoded schedule: it pulls
every string out of the DEX string table, picks the long base64 blob and the
16-hex-character schedule, and tries the XOR.

```
$ python3 solution/solve.py
[*] 85 strings in classes.dex
[*] 1 base64 blob(s), 1 schedule(s)
[+] XOR with sched ^ (i*7) unwrapped the tape
rectf26{unp4ck_th3_d3x_b3f0r3_y0u_run_1t}
```

The `DEX` string table layout used by the solver (magic, `string_ids_size` at
0x38, `string_ids_off` at 0x3c, then a uleb128 length + NUL-terminated MUTF-8
string per entry) is in the DEX format reference below — a dozen lines of
`struct.unpack` and you never need a decompiler at all.

## References

* Android platform docs, *DEX format* — the header, string_ids and string_data
  layout the solver reads directly:
  <https://source.android.com/docs/core/runtime/dex-format>
* OWASP MASTG, *Android app structure* — what actually ships inside an APK:
  <https://mas.owasp.org/MASTG/0x05a-Platform-Overview/>
* jadx, the decompiler used by almost everyone for this kind of APK:
  <https://github.com/skylot/jadx>
* OWASP MASTG, *Testing for hardcoded secrets* — the class of bug this is
  modelled on (MASTG-TEST-0001 / MASTG-TEST-0012 in the current numbering):
  <https://mas.owasp.org/MASTG/tests/android/MASVS-STORAGE/MASTG-TEST-0001/>
* Android developer docs, `android.util.Base64` and `FLAG_NO_WRAP`:
  <https://developer.android.com/reference/android/util/Base64>
