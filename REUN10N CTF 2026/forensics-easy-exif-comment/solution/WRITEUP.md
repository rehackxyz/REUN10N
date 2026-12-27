# Loading Bay — solution

```
rectf26{3x1f_15_4_f1l3_1n51d3_4_f1l3}
```

## 1. JPEG segments

A JPEG starts `FF D8` and then carries segments: `FF <marker> <length:2> <data>`.
EXIF is marker `E1` (APP1), payload `Exif\0\0` + a TIFF structure.

```
[*] EXIF APP1, byte order LE, 1 IFD0 entr(ies)
    tag 0x9286 type 7 count 60
    UserComment -> rectf26{3x1f_15_4_f1l3_1n51d3_4_f1l3}
```

Tag `0x9286` is `UserComment`. Its payload here begins with the 8-byte character
code `ASCII\0\0\0` and then base64 of the flag. `exiftool -UserComment`
prints the same thing in one command.

## 2. What was actually removed

The release notes say metadata was removed; the GPS IFD was, but `UserComment`
was not. This is a very common half-job: "strip GPS" is a checkbox in many
tools, while comments, `Software`, `Artist`, `Copyright`, thumbnails and XMP
sidecars survive.

Worth knowing for both sides of this:

* metadata is *inside* the file, so copying, archiving and uploading preserve it;
* re-encoding (save-as) usually drops it, cropping does not always;
* `exiftool -all= -overwrite_original` is the reliable removal, and even then
  thumbnails and maker notes deserve a check.

## 3. Real incidents

Metadata has deanonymised published documents and photos repeatedly — printer
serial numbers in documents, office names in `Company`, GPS in photos posted to
social media, and camera serials linking supposedly separate leaks. The lesson
generalises past JPEG: the file format is part of the evidence.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* CIPA DC-008 / Exif 2.32, tag definitions including `UserComment` (0x9286):
  <https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf>
* ExifTool tag documentation:
  <https://exiftool.org/TagNames/EXIF.html>
* JPEG (ITU-T T.81) marker/segment structure:
  <https://www.w3.org/Graphics/JPEG/itu-t81.pdf>
* OWASP WSTG, *Review of metadata* / information leakage:
  <https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/05-Review_Web_Page_Content_for_Information_Leakage>
