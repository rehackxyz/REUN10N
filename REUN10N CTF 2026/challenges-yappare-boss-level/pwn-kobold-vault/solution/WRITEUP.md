# Kobold's Vault — solution

```
rectf26{k0b0ld_0v3rfl0w_0p3n5_th3_v4ult}
```

A two-link chain that "pwning the game" is all about. Both links are modelled on
real, documented game-exploitation research (save-file overflows that lead to
arbitrary code execution, and item/counter integer overflows).

---

## Link 1 — integer overflow in the shop (CWE-190)

The vault key is priced at `0x80000000` (2³¹):

```
> shop
  3  vault key  2147483648 gold
```

`buy` computes the total with **no overflow check**:

```c
uint32_t total = item_prices[idx] * qty;   /* CWE-190 */
if (gold >= total) { gold -= total; inv[idx] += qty; }
```

Buying **2** keys wraps the product in 32-bit arithmetic:

```
0x80000000 * 2 == 0x100000000 == 0 (mod 2^32)
```

so `total` is `0` and the keys are free:

```
> buy 3 2
bought 2 x vault key (spent 0 gold).
```

This is the exact class of bug behind the classic item-underflow / quantity
glitches that historically let players rewrite game memory.

## Link 2 — stack buffer overflow in the save loader (CWE-121)

Owning a key unlocks `save` / `load` (the vault's "backup ledger"). The loader
reads a **length-prefixed name** and copies it into a fixed 32-byte stack buffer
without checking the length:

```c
char name[32];
uint32_t name_len;
fread(&name_len, 4, 1, f);
fread(name, 1, name_len, f);          /* no bounds check */
```

The binary is `-no-pie` and `-fno-stack-protector`, and `open_vault()` is a
named, unreachable-in-normal-play function that XOR-decrypts and prints the
flag. The frame layout puts the saved return address at offset **40** past
`name`, so a save file of

```
name_len = 48
payload  = 40 bytes padding + address of open_vault()
```

overwrites the return address and `ret`s straight into `open_vault()`:

```
*** THE GRAND VAULT OPENS ***

rectf26{k0b0ld_0v3rfl0w_0p3n5_th3_v4ult}
```

The flag is stored XOR-obfuscated in the binary, so `strings` reveals nothing —
the game must genuinely be pwned.

The full working exploit is `solve.py`.

---

## References

- Okage: Shadow King — stack buffer overflow in the **player-name field of a
  save file**, leading to arbitrary code execution (the "okrager" save
  generator): https://github.com/McCaulay/okrager
- mast1c0re / UltraC0re — a crafted **player name in a Jak X save** takes
  control of `$pc` for arbitrary code execution on the emulated target:
  https://github.com/matem6/UltraC0re
- CVE-2023-35856 — buffer overflow in **Mario Kart Wii** triggered by a crafted
  packet, achieving arbitrary code execution on the client:
  https://nvd.nist.gov/vuln/detail/CVE-2023-35856
- CVE-2026-111152 — **Game Music Emu** integer underflow in a game-file loader's
  bounds check, exploitable via a malicious game file:
  https://sentinelone.com/vulnerability-database/cve-2026-111152
- CWE-190 (Integer Overflow or Wraparound): https://cwe.mitre.org/data/definitions/190.html
- CWE-121 (Stack-based Buffer Overflow): https://cwe.mitre.org/data/definitions/121.html
