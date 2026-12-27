#!/usr/bin/env python3
"""A photo with real EXIF GPS tags (Brandenburg Gate)."""
import io, pathlib, struct
from PIL import Image, ImageDraw

LAT, LON = 52.5163, 13.3777          # Brandenburger Tor
def deg2dms(v):
    d = int(v); m = int((v - d) * 60); s = round(((v - d) * 60 - m) * 60 * 1000)
    return [(d, 1), (m, 1), (s, 1000)]

def entry(tag, typ, count, value):
    return struct.pack("<HHI", tag, typ, count) + struct.pack("<I", value)

# --- GPS IFD -----------------------------------------------------------
# layout: header(8) | IFD0 @8 | GPS IFD | data area
GPS_TAGS = [(0x0000, 1, 4, b"\x02\x02\x00\x00"),                      # version, inline
            (0x0001, 2, 2, b"N\x00"),                                 # inline
            (0x0002, 5, 3, None), (0x0003, 2, 2, b"E\x00"),           # inline
            (0x0004, 5, 3, None)]
# data layout: lat 3 rationals (24 bytes), lon 3 rationals (24 bytes)
lat = b"".join(struct.pack("<II", n, d) for n, d in deg2dms(LAT))
lon = b"".join(struct.pack("<II", n, d) for n, d in deg2dms(LON))

ifd0_off = 8
gps_ifd_off = ifd0_off + 2 + 12 + 4          # one IFD0 entry, next-ifd pointer
data_off = gps_ifd_off + 2 + 12 * len(GPS_TAGS) + 4
lat_off, lon_off = data_off, data_off + 24

gps_entries = b""
for tag, typ, count, inline in GPS_TAGS:
    if tag == 0x0002:
        gps_entries += entry(tag, typ, count, lat_off)
    elif tag == 0x0004:
        gps_entries += entry(tag, typ, count, lon_off)
    else:
        val = inline.ljust(4, b"\x00")
        gps_entries += struct.pack("<HHI", tag, typ, count) + val
gps_ifd = struct.pack("<H", len(GPS_TAGS)) + gps_entries + struct.pack("<I", 0)

ifd0 = (struct.pack("<H", 1)
        + entry(0x8825, 4, 1, gps_ifd_off)      # GPSInfoIFDPointer
        + struct.pack("<I", 0))

tiff = b"II*\x00" + struct.pack("<I", ifd0_off) + ifd0 + gps_ifd + lat + lon
assert gps_ifd_off == 26
app1 = b"Exif\x00\x00" + tiff
seg = b"\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1

img = Image.new("RGB", (480, 320), (196, 205, 214))
d = ImageDraw.Draw(img)
d.rectangle([60, 180, 420, 260], fill=(180, 176, 168))
for x in range(80, 420, 24):
    d.rectangle([x, 100, x + 14, 180], fill=(150, 146, 140))
d.text((20, 20), "site photo - 2026-04-02 08:41", fill=(40, 40, 40))
buf = io.BytesIO(); img.save(buf, "JPEG", quality=88)
jpeg = buf.getvalue()
out = pathlib.Path(__file__).resolve().parent.parent / "dist" / "site.jpg"
out.write_bytes(jpeg[:2] + seg + jpeg[2:])
print("wrote", out, "lat", LAT, "lon", LON)
