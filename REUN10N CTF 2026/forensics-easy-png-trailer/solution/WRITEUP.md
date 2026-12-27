# Scan — solution

```
rectf26{chunk5_4r3_th3_m3t4d4t4}
```

## 1. The container, not the picture

A PNG is `89 50 4E 47 0D 0A 1A 0A`, then a sequence of chunks:

```
length (4, big endian) | type (4) | data (length) | crc32(type + data) (4)
```

Walk them and print the types:

```
[*] IHDR 13 bytes, crc ok
[*] IDAT 996 bytes, crc ok
[*] tEXt 27 bytes, crc ok
[*] tEXt 52 bytes, crc ok
    Comment: cmVjdGYyNntjaHVuazVfNHIzX3RoM19tM3Q0ZDR0NH0=
    decoded: rectf26{chunk5_4r3_th3_m3t4d4t4}
```

`tEXt` is a free-form key/value chunk. It survives most pipelines that
"strip metadata" by re-encoding pixels — a re-save through an editor usually
drops it, but `cp`, archiving and upload do not.

## 2. The decoy

After `IEND` there are extra bytes:

```
--- recovered note ---
flag: rectf26{th15_15_4_d3c0y_p4dd1ng}
```

Everything after `IEND` is outside the image. It is a real technique when the
bytes *are* meaningful (appended archives, polyglot files), and a decoy when
they are not — which is why you check structure and CRCs instead of grepping
for a pattern.

## 3. Real-world equivalents

* `tEXt`/`iTXt`/`zTXt` comments carrying credentials, notes or malware config;
* appended ZIPs after `IEND` (`binwalk` finds them immediately);
* `eXIf` chunks in modern PNGs;
* the same trick in JPEG (APPn segments), PDF (incremental updates), MP4
  (`moov`/`udta` atoms).

When you are the one publishing, `exiftool -all= file.png` and a re-encode
handle the metadata cases; when you are the one investigating, walk the
structure before you look at the picture.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* PNG specification, *Chunk layout* and `tEXt`:
  <https://www.w3.org/TR/png-3/#11tEXt>
* `binwalk` — firmware and appended-data scanner:
  <https://github.com/ReFirmLabs/binwalk>
* exiftool FAQ on metadata persistence:
  <https://exiftool.org/faq.html>
* CWE-538 (sensitive information in externally accessible files):
  <https://cwe.mitre.org/data/definitions/538.html>
