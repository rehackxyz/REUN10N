# Site Photo — solution

```
rectf26{52.5163_N_13.3777_E}
```

## 1. The GPS IFD

EXIF is a TIFF structure inside a JPEG APP1 segment. IFD0 holds a pointer
(tag `0x8825`, `GPSInfoIFDPointer`) to a second IFD that contains:

| tag | meaning |
|-----|---------|
| `0x0001` | latitude reference, ASCII `N` or `S` |
| `0x0002` | latitude, 3 RATIONALs (degrees, minutes, seconds) |
| `0x0003` | longitude reference, ASCII `E` or `W` |
| `0x0004` | longitude, 3 RATIONALs |

A RATIONAL is two 32-bit integers, numerator then denominator, so 52 degrees
is stored as `52/1`, and 30.6 seconds as `30600/1000`.

```
[*] GPS: 52.51630, 13.37770
```

Decimal degrees: `d + m/60 + s/3600`, negated for `S`/`W`.

## 2. The one-liner you would actually use

```bash
exiftool -GPSLatitude -GPSLongitude -n dist/site.jpg
# 52.5163  13.3777
```

`-n` prints numbers instead of the friendly DMS string. On a phone photo you
would also want `-GPSAltitude`, `-GPSImgDirection` (which way the camera faced)
and `-GPSDateTime` — direction plus position is often enough to confirm exactly
which window a photo was taken from.

## 3. Why "location removed" so often means "GPS tag removed"

Stripping one IFD does not strip the rest. Thumbnails can contain their own
EXIF, XMP carries duplicate GPS, and `MakerNotes` hold vendor-specific
positions. This is why OSINT practitioners ask for *original* files: a
re-encoded copy through a chat app usually loses the tags, while a file sent as
a document keeps them.

Practical removal: `exiftool -all= -overwrite_original photo.jpg`, then verify
with `exiftool -a -G1 photo.jpg` that nothing positional remains.

## 4. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* CIPA DC-008 (Exif 2.32), GPS IFD tag list:
  <https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf>
* ExifTool, `GPS` tag names and `-n` option:
  <https://exiftool.org/TagNames/GPS.html>
* Bellingcat, *A Beginner's Guide to Geolocation*:
  <https://www.bellingcat.com/resources/2021/11/09/a-beginners-guide-to-geolocation/>
* OWASP WSTG, information leakage through metadata:
  <https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/05-Review_Web_Page_Content_for_Information_Leakage>
