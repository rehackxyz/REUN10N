# Coldstore Shard — solution

```
rectf26{4ndr01d_n4t1v3_1s_st1ll_n4t1v3}
```

## 1. The library, and its return value

`lib/arm64-v8a/libshard.so` is stripped, but it keeps the two exports that
matter, because a JNI library has to:

```
$ aarch64-linux-gnu-readelf --dyn-syms libshard.so
     1: 00000000000002e0   136 FUNC    GLOBAL DEFAULT    7 vault_check
```

`vault_check(const char *s)` is the interesting one. Its shape is worth a
second look: it walks the candidate and returns **the index of the first byte
that does not match**, `-1` when the whole key scans clean. That is not a
boolean — it is an oracle that tells you which prefix is still correct.

## 2. Running arm64 without a phone

No device, no AVD: `qemu-user` executes the shared object directly. A
twenty-line harness stands in for the JVM (`solution/tools/harness.c`):

```c
void *h = dlopen(argv[1], RTLD_NOW);
int (*check)(const char *) = dlsym(h, "vault_check");
while (fgets(line, sizeof line, stdin)) printf("%d\n", check(line));
```

Numbers are double-checked against the APK in the challenge, but it is worth
noting *why* this works: JNI entry points are ordinary exported C functions
once you look at them from outside an ART runtime.

## 3. Walk the oracle

For position `i`, send every printable candidate `prefix + c`. Exactly one of
them advances past `i`:

```python
results = ask(so, [known + c for c in alphabet])
hit = [c for c, r in zip(alphabet, results) if r != i]
```

39 positions, ~95 candidates each, one qemu process per position because the
harness takes a whole batch on stdin:

```
$ python3 solution/solve.py
[*] libshard.so 66664 bytes, driving it with /usr/bin/qemu-aarch64
[+] 39-byte shard key recovered
rectf26{4ndr01d_n4t1v3_1s_st1ll_n4t1v3}
```

## 4. What the check actually does

For the record, the transform is `rotl8(data[i] ^ K[i & 7], (i % 5) + 1)`
against a table in `.rodata`. Reversing that by hand is also a valid route —
the oracle is just faster, and it is the route a real analyst takes when the
binary is big enough that reading it is the slow part.

## References

* OWASP MASTG, *Reverse engineering and auditing native libraries*:
  <https://mas.owasp.org/MASTG/techniques/android/MASTG-TECH-0006/>
* Oracle JNI specification, *Interface function table* — why JNI exports are
  plain C symbols and why they can be driven from outside a JVM:
  <https://docs.oracle.com/en/java/javase/17/docs/specs/jni/design.html>
* qemu-user documentation (running foreign-architecture binaries):
  <https://www.qemu.org/docs/master/user/main.html>
* Android NDK docs, *ABI management* / arm64-v8a:
  <https://developer.android.com/ndk/guides/abis>
* Google security blog, abuse of JNI/native code in Android apps:
  <https://android-developers.googleblog.com/2016/03/native-code-in-android-apps.html>
