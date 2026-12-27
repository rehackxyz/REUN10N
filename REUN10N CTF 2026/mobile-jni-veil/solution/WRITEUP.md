# Coldstore Veil — solution

```
rectf26{fl4tt3n3d_4nd_t4bl3_dr1v3n}
```

## 1. What changed since the shard

```
$ aarch64-linux-gnu-readelf --dyn-syms libveil.so
     1: 0000000000000280   396 FUNC    GLOBAL DEFAULT    5 Java_com_coldstor[...]
```

One export, and it is the JNI entry point. The C core is `static`, so a
`dlsym("vault_check")` gets you nothing. On top of that:

* the comparison table in `.rodata` is **encrypted**; the keystream that
  unlocks it is generated at runtime from a six-byte seed,
* the body is a flattened dispatcher — `for (;;) switch (pc)` — with states
  carrying the loop, the compare and the return, so decompiled output is a
  state machine rather than a loop you can read.

## 2. The way in: a JNI function is just a function

A JNI entry point only ever touches the **JNIEnv function table**:

```c
jint Java_com_coldstore_veil_Vault_nativeCheck(void *env, void *cls, void *jstr) {
    void **tbl = *(void ***) env;
    const char *(*get)(void *, void *, unsigned char *) = (void *) tbl[169];  /* GetStringUTFChars */
    void (*rel)(void *, void *, const char *)           = (void *) tbl[170];  /* Release... */
    const char *s = get(env, jstr, 0);
    jint r = core(s);
    rel(env, jstr, s);
    return r;
}
```

So build that table yourself: slot 169 returns the pointer it was handed, slot
170 does nothing, and the `jstring` argument is just a `char *` you own. That
is `solution/tools/jniharness.c`, and it runs under `qemu-aarch64` on an
ordinary laptop.

```c
void **env = &fn_table[0];                 /* JNIEnv is a pointer to the table */
printf("%d\n", call((void *) &env, 0, (void *) line));
```

Getting this wrong is instructive: passing `&fn_table[0]` *as* the table
dereferences the first slot (NULL) and segfaults. `env` has to point at a slot
that holds the table pointer.

## 3. The same oracle, one layer down

The flattened core still returns the index of the first mismatching byte, so
the walk from Coldstore Shard works unchanged — the harness just has a
different signature:

```
$ python3 solution/solve.py
[*] driving Java_com_coldstore_veil_Vault_nativeCheck under /usr/bin/qemu-aarch64
[+] 35-byte veiled key recovered
rectf26{fl4tt3n3d_4nd_t4bl3_dr1v3n}
```

If you prefer static reversing, the keystream is
`x = seed[i % 6] ^ (i*37 + 11); x ^= x >> 3` and the compare is
`rotl8(key[i] ^ x, i % 5 + 1) ^ (0x5a + i)` against `ENC[i]`, which inverts
cleanly. Both paths are legitimate; the oracle is the shorter one.

## References

* Obfuscator-LLVM (Junod, Rinaldini, Weidner, Michielin, 2015) — control-flow
  flattening as implemented here, and why it is only a speed bump:
  <https://github.com/obfuscator-llvm/obfuscator/wiki/Control-Flow-Flattening>
* OWASP MASTG, *Reverse engineering native libraries*:
  <https://mas.owasp.org/MASTG/techniques/android/MASTG-TECH-0006/>
* Oracle JNI specification, *Interface function table* (the 169/170 slots):
  <https://docs.oracle.com/en/java/javase/17/docs/specs/jni/functions.html>
* qemu-user documentation: <https://www.qemu.org/docs/master/user/main.html>
* OWASP MASTG, *Resilience against reverse engineering* (what obfuscation is
  supposed to buy, and its limits):
  <https://mas.owasp.org/MASTG/tests/android/MASVS-RESILIENCE/MASTG-TEST-0031/>
