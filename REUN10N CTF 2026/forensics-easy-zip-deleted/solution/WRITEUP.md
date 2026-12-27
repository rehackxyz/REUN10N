# Export — solution

```
rectf26{d3l3t3d_3ntr13s_4r3_5t1ll_th3r3}
```

## 1. Two indexes, one archive

Each entry in a zip has a **local header** (`PK\x03\x04`) directly in front of
its compressed data, and there is also a **central directory** (`PK\x01\x02`)
at the end listing every entry. Readers seek to the central directory because
it is fast; the local headers are just inline markers.

Remove a central-directory record and the file becomes invisible to `unzip -l`,
`zipfile`, and the OS — while its data sits in the same place.

```
[*] central directory lists 3 entries: ['manifest.txt', 'notes/readme.txt', 'render.png']
[*] local header: notes/flag.txt (41 bytes)   <- not in the central directory
    rectf26{d3l3t3d_3ntr13s_4r3_5t1ll_th3r3}
```

## 2. The general technique

This is "file carving": ignore the index, scan for structure, and rebuild what
you find. The same approach recovers:

* files deleted from a filesystem (inode gone, blocks still there);
* entries in a partially corrupted zip, where the central directory is lost
  (`zip -FF` does this for you);
* data in unallocated space, slack space, or after the end of a file.

The flags are consistent: `PK\x03\x04` for zip, `\xFF\xD8\xFF` for JPEG,
`\x89PNG` for PNG, `%PDF` for PDF. `binwalk`, `foremost` and `scalpel` are the
standard tools; writing a 40-line scanner (as here) is often faster.

## 3. Why trustworthy deletion matters

"Deleted" on most filesystems means "the name is gone". The bytes remain until
overwritten, which is why secure erasure (overwrite or full-disk encryption)
exists, and why handing over a disk without wiping it is handing over its
history. In an archive, `zip -d` does rewrite the central directory but does not
compact the file, so the data can persist there too.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* PKWARE, *.ZIP File Format Specification* (4.3.7 local header, 4.3.12 central
  directory): <https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT>
* `binwalk` and `foremost` file carving:
  <https://github.com/ReFirmLabs/binwalk> · <https://foremost.sourceforge.net/>
* NIST SP 800-88 Rev.1, *Guidelines for Media Sanitization*:
  <https://csrc.nist.gov/pubs/sp/800/88/r1/final>
* `zip -FF` fix-and-recover documentation: <https://linux.die.net/man/1/zip>
