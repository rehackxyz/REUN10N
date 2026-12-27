#!/usr/bin/env python3
"""Build a ZipCrypto-protected archive plus a small candidate list."""
import pathlib, subprocess, tempfile

flag = "rectf26{z1p_crypt0_15_n0t_3ncrypt10n}"
password = "sunflower7"
words = ["sunshine", "sunflower7", "monkey", "princess", "dragon", "shadow",
         "football", "baseball", "iloveyou", "trustno1", "letmein", "qwerty"]
root = pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    (tdp / "manifest.txt").write_text("paperdesk export\nfiles: 1\n")
    (tdp / "flag.txt").write_text(flag + "\n")
    subprocess.run(["zip", "-q", "-e", "-P", password, str(tdp / "bundle.zip"),
                    "manifest.txt", "flag.txt"], cwd=td, check=True)
    blob = (tdp / "bundle.zip").read_bytes()
(root / "dist" / "bundle.zip").write_bytes(blob)
(root / "dist" / "candidates.txt").write_text("\n".join(words) + "\n")
print("wrote", len(blob), "bytes; password not in candidates order 1:",
      words[0] != password)
