# Coldstore Lathe — solution

```
rectf26{byt3c0d3_1s_just_d4t4_w1th_4n_1nt3rpr3t3r}
```

## 1. Two files decide everything

```bash
unzip -o dist/coldstore-lathe.apk -d out
# out/classes.dex        the machine
# out/assets/program.bin the program, 70 bytes, not readable
```

`assets/program.bin` starts with bytes that mean nothing as ASCII, and the DEX
tells you why: `com.coldstore.lathe.Vault` XORs the asset with a pad string
before interpreting it.

```java
private static final String PAD = "field-vm-3.0";
...
for (int i = 0; i < raw.length; i++)
    raw[i] = (byte) (raw[i] ^ PAD.charAt(i % PAD.length()));
byte[] out = Vm.run(raw);
```

The pad is a string literal, so it is in the DEX string table. XOR it back:

```python
blob = bytes(b ^ ord(PAD[i % len(PAD)]) for i, b in enumerate(enc))
```

## 2. Read the machine

`com.coldstore.lathe.Vm.run` is one `switch`. Stripped of the noise:

| opcode | meaning |
|--------|---------|
| `0x71` | `PUSH imm8` |
| `0x5c` | `LOADI imm8` — `r = imm8` |
| `0x7e` | `INCR` — `r = (r + 1) & 0xff` |
| `0x4a` | `LOADR` — push `r` |
| `0x33` | `LOADN` — push `pool[r]` |
| `0x22` / `0x3c` | `XOR` / `ADD`, 8-bit, pop two push one |
| `0x04` | `ROL1` — rotate the top byte left by one |
| `0x9d` | `EMIT` — pop and append to the output |
| `0x5e` | `JNZ addr8` — pop, jump when non-zero |
| `0x00` | `HALT` |

Blob layout is `[codeLen hi][codeLen lo][code...][pool...]`, and `pool` starts
at `2 + codeLen`. The single register `r` is both the loop counter and the
index into the pool — which is why one `INCR` moves the loop along.

## 3. Emulate it

Once the decode step is known, the program reads as a loop:

```
LOADI 0
loop: LOADN            ; pool[r]
      LOADR  ADD       ; + r
      PUSH 0x37  XOR
      ROL1             ; rotate left one
      EMIT
      INCR
      LOADR  PUSH len  XOR   ; r == len ?
      JNZ loop
      HALT
```

so `out[i] = rol1(((pool[i] + i) & 0xff) ^ 0x37)` for 50 bytes. Finish the
emulator (about 25 lines in `solution/solve.py`), run it, and the machine cuts:

```
$ python3 solution/solve.py
[*] assets/program.bin 70 bytes
[*] pad string: 'field-vm-3.0', 50 bytes cut
rectf26{byt3c0d3_1s_just_d4t4_w1th_4n_1nt3rpr3t3r}
```

The writeup deliberately shows the closed form as well as the emulator: a real
analyst does the emulator, because the closed form does not generalise to the
next program the vendor ships.

## 4. Why this is the insane one

Nothing here is a single trick. You have to (a) notice the asset is not
bytecode, (b) find the pad in a DEX string table, (c) recover an ISA from a
`switch`, (d) understand an unconventional addressing model (`r` doubles as
loop counter and pool index), and (e) write an interpreter that is faithful
enough to be believed. There is no oracle to lean on and no library to call.

## References

* Android platform docs, *DEX format* — the file that carries the machine and
  its string table: <https://source.android.com/docs/core/runtime/dex-format>
* OWASP MASTG, *Android app structure* and *Reverse engineering*:
  <https://mas.owasp.org/MASTG/0x05a-Platform-Overview/>
* Custom bytecode VMs as an Android protection scheme, and how they are
  attacked (DexProtector-style analysis):
  <https://www.usenix.org/conference/woot17/workshop-program/presentation/kim>
* Obfuscator-LLVM (Junod et al., 2015) — the family of protections this
  challenge is built on: <https://github.com/obfuscator-llvm/obfuscator>
* jadx, for the `switch` you have to read:
  <https://github.com/skylot/jadx>
