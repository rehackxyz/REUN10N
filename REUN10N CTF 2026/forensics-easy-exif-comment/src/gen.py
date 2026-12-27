#!/usr/bin/env python3
"""Build a JPEG with an EXIF UserComment holding the base64 flag."""
import base64, io, pathlib, struct
from PIL import Image, ImageDraw

flag = "rectf26{3x1f_15_4_f1l3_1n51d3_4_f1l3}"
comment = b"ASCII\x00\x00\x00" + base64.b64encode(flag.encode())

img = Image.new("RGB", (320, 200), (238, 236, 230))
d = ImageDraw.Draw(img)
d.rectangle([20, 20, 300, 180], outline=(90, 90, 90), width=2)
d.text((40, 90), "paperdesk facility - loading bay 2", fill=(40, 40, 40))
buf = io.BytesIO()
img.save(buf, "JPEG", quality=85)
jpeg = buf.getvalue()

# --- TIFF block: one IFD0 entry, UserComment (0x9286) -------------------
entry = struct.pack("<HHI", 0x9286, 7, len(comment)) + struct.pack("<I", 26)
ifd = struct.pack("<H", 1) + entry + struct.pack("<I", 0)
tiff = b"II*\x00" + struct.pack("<I", 8) + ifd + comment
assert len(b"II*\x00" + struct.pack("<I", 8) + ifd) == 26
app1 = b"Exif\x00\x00" + tiff
seg = b"\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1

assert jpeg[:2] == b"\xff\xd8"
out_bytes = jpeg[:2] + seg + jpeg[2:]
out = pathlib.Path(__file__).resolve().parent.parent / "dist" / "loading-bay.jpg"
out.write_bytes(out_bytes)
print("wrote", out, len(out_bytes), "bytes; APP1 is", len(seg), "bytes")
