# Licence Desk — solution

```
rectf26{j4v4_cl4ss_f1l3s_k33p_th31r_5tr1ng5}
```

## 1. `strings` gets you the messages, not the key

```
licence key:
invalid licence key
```

No key — because the check compares one character at a time:

```java
return s.length() == 15
    && s.charAt(0) == 'n' && s.charAt(1) == '0' && ...
```

## 2. Read the bytecode

```bash
javap -c -p -cp dist Checker
```

```java
 4: bipush        15
 6: if_icmpne     172
14: bipush        110          // 'n'
16: if_icmpne     172
...
```

The letters are immediate operands. Read them in order and you have the key.

Two details that make the extraction exact rather than lucky: the length check
and the index operands (`iconst_0`, `bipush 10`) are all below 32, while
printable characters are not — filtering to 32..126 leaves exactly the
character codes, in order.

```
[*] 25 immediates in ok(), 15 printable -> 'n0t3b00k_acc3ss'
licence key: valid. flag: rectf26{j4v4_cl4ss_f1l3s_k33p_th31r_5tr1ng5}
```

## 3. Class files are documentation

A `.class` file preserves the constant pool (every literal), field and method
names, the bytecode, and debug line numbers unless you strip them
(`-g:none` removes some, not the literals). Anyone can turn it back into
readable Java with `javap`, CFR, Procyon or JADX.

That is why Android apps are expected to be reverse engineered: the DEX format
is the same idea. Obfuscation (ProGuard/R8 renaming) raises the cost but does
not hide constants that must exist at runtime — the value has to be somewhere,
and the code that compares it can be read.

## 4. Reproducing

```bash
./src/build.sh
python3 solution/solve.py
```

## References

* `javap` documentation:
  <https://docs.oracle.com/en/java/javase/21/docs/specs/man/javap.html>
* JVM specification, *The class File Format* (constant pool):
  <https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-4.html>
* CFR decompiler: <https://www.benf.org/other/cfr/>
* JADX (DEX/Java decompiler, same ideas on Android):
  <https://github.com/skylot/jadx>
