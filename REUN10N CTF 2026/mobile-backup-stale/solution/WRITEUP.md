# Coldstore Field — solution

```
rectf26{b4ckups_4r3_pl41nt3xt_1f_y0u_l3t_th3m_b3}
```

## 1. Unpack the backup

`adb backup` output is four ASCII header lines and then a body:

```
ANDROID BACKUP
5
1
none
<zlib stream>
```

* `5` — backup format version
* `1` — compressed (0 would be a raw tar)
* `none` — not encrypted, because no backup password was set

So the body is `zlib.decompress` away from a tar:

```python
raw  = open("field-notes.ab","rb").read()
rest = raw.split(b"\n", 4)[4]
tarfile.open(fileobj=io.BytesIO(zlib.decompress(rest)))
```

Inside, one file: `apps/com.coldstore.field/sp/field.xml`.

```xml
<map>
    <string name="vault_salt">9233a643651102f2768e0d326e95f42c</string>
    <string name="vault_blob">SyeGKyOIKK7XSlecU+OQAlNAvw+30JDVRtOIQlhEIypBB0XZX0I80+a90HfbVQyCH2qK5Mj4zaKiaiz8zCU5NVxaNMnQc6dD3qoju1tMgqg=</string>
    <string name="last_sync">2026-03-02T04:11:09Z</string>
</map>
```

## 2. Read the app's key derivation

`com.coldstore.field.VaultStore` (jadx) is short:

```java
static final String PHRASE = "field-notes-2026-coldstore";

MessageDigest md = MessageDigest.getInstance("SHA-256");
md.update(salt);                                     // the 16 bytes from prefs
byte[] key = md.digest(PHRASE.getBytes(UTF_8));       // 32 bytes -> AES-256

Cipher c = Cipher.getInstance("AES/CBC/PKCS5Padding");
c.init(DECRYPT_MODE, new SecretKeySpec(key, "AES"),
       new IvParameterSpec(iv));                      // iv = blob[0:16]
byte[] note = c.doFinal(blob[16:]);                   // the rest is ciphertext
```

The blob is `iv || ciphertext`, the salt is in the clear next to it, and the
phrase is a constant in `classes.dex`. That is the whole scheme: the "encryption"
protects nothing once the APK is in hand.

## 3. Decrypt

```python
key  = sha256(salt + PHRASE).digest()
note = aes_256_cbc_decrypt(key, blob[:16], blob[16:])
```

`solution/solve.py` carries a small dependency-free AES-256-CBC decryptor
(checked against the FIPS-197 AES-256 vector) and does not hardcode the phrase:
it walks the DEX string table and tries every plausible constant until the
plaintext starts with `rectf26{`.

```
$ python3 solution/solve.py
[*] backup v5 compressed=1 encryption=none
[*] apps/com.coldstore.field/sp/field.xml (398 bytes)
[*] salt 9233a643651102f2768e0d326e95f42c  blob 80 bytes (iv||ciphertext)
[+] phrase: 'field-notes-2026-coldstore'
rectf26{b4ckups_4r3_pl41nt3xt_1f_y0u_l3t_th3m_b3}
```

## References

* Android docs, *Back up user data with adb* — what `adb backup` collects and
  what the header means:
  <https://developer.android.com/tools/adb#backup>
* OWASP MASTG, *Testing backups* (MASVS-STORAGE): exactly this failure mode —
  app data leaving the device in a readable container:
  <https://mas.owasp.org/MASTG/tests/android/MASVS-STORAGE/MASTG-TEST-0003/>
* AOSP, `BackupManagerService` / the `ANDROID BACKUP` header and version history:
  <https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/backup/java/com/android/server/backup/fullbackup/FullBackupEngine.java>
* FIPS-197, *Advanced Encryption Standard* — the AES-256 test vector the solver
  checks itself against: <https://csrc.nist.gov/pubs/fips/197/final>
* Android developer docs, `SharedPreferences` (the file that leaked):
  <https://developer.android.com/reference/android/content/SharedPreferences>
