"""Minimal MS-SHLLINK (.lnk) writer.

Builds a shortcut with:
  - LinkInfo -> LocalBasePath (the target executable)
  - RELATIVE_PATH, WORKING_DIR, ARGUMENTS, ICON_LOCATION (unicode strings)
  - terminal block

Only the fields an analyst needs to read what the shortcut runs are emitted.
"""
import struct

CLSID = bytes.fromhex("0114020000000000C000000000000046")

FLAG_HAS_LINKINFO = 0x00000002
FLAG_HAS_RELPATH = 0x00000008
FLAG_HAS_WORKDIR = 0x00000010
FLAG_HAS_ARGS = 0x00000020
FLAG_HAS_ICONLOC = 0x00000040
FLAG_IS_UNICODE = 0x00000080


def _cstr(s):
    return s.encode("ascii", "replace") + b"\x00"


def _linkinfo(local_base_path):
    """VolumeID + LocalBasePath + CommonPathSuffix."""
    base = _cstr(local_base_path)
    suffix = _cstr("")

    volume_label = _cstr("OS")
    # VolumeIDSize, DriveType(3=remote? use 3), DriveSerialNumber, VolumeLabelOffset(0x10)
    vol_body = struct.pack("<III", 3, 0x1234ABCD, 0x10) + volume_label
    volume_id = struct.pack("<I", len(vol_body) + 4) + vol_body

    header_size = 0x1C
    vol_off = header_size
    base_off = vol_off + len(volume_id)
    suffix_off = base_off + len(base)
    size = suffix_off + len(suffix)

    hdr = struct.pack(
        "<IIIIIII",
        size,                      # LinkInfoSize
        header_size,               # LinkInfoHeaderSize
        0x00000001,                # LinkInfoFlags: VolumeIDAndLocalBasePath
        vol_off,                   # VolumeIDOffset
        base_off,                  # LocalBasePathOffset
        0,                         # CommonNetworkRelativeLinkOffset
        suffix_off,                # CommonPathSuffixOffset
    )
    return hdr + volume_id + base + suffix


def _counted_string(s, unicode=True):
    if unicode:
        data = s.encode("utf-16le")
        return struct.pack("<H", len(s)) + data
    data = s.encode("ascii", "replace")
    return struct.pack("<H", len(data)) + data


def build_lnk(target_path, arguments, working_dir="", relative_path="",
              icon_location="", description=""):
    flags = 0
    sections = b""

    # LinkInfo for the target program
    if target_path:
        flags |= FLAG_HAS_LINKINFO
        li = _linkinfo(target_path)
    else:
        li = b""

    flags |= FLAG_IS_UNICODE
    strings = b""
    if description:
        # NAME_STRING is a flag we did not declare; keep description out
        pass
    if relative_path:
        flags |= FLAG_HAS_RELPATH
        strings += _counted_string(relative_path)
    if working_dir:
        flags |= FLAG_HAS_WORKDIR
        strings += _counted_string(working_dir)
    if arguments:
        flags |= FLAG_HAS_ARGS
        strings += _counted_string(arguments)
    if icon_location:
        flags |= FLAG_HAS_ICONLOC
        strings += _counted_string(icon_location)

    header = b""
    header += struct.pack("<I", 0x4C)          # HeaderSize
    header += CLSID                            # LinkCLSID
    header += struct.pack("<I", flags)         # LinkFlags
    header += struct.pack("<I", 0x00000020)    # FileAttributes: ARCHIVE
    header += struct.pack("<Q", 0)             # CreationTime
    header += struct.pack("<Q", 0)             # AccessTime
    header += struct.pack("<Q", 0)             # WriteTime
    header += struct.pack("<I", 0)             # FileSize
    header += struct.pack("<i", 0)             # IconIndex
    header += struct.pack("<I", 0x00000001)    # ShowCommand: SW_NORMAL
    header += struct.pack("<H", 0)             # HotKey
    header += struct.pack("<H", 0)             # Reserved1
    header += struct.pack("<I", 0)             # Reserved2
    header += struct.pack("<I", 0)             # Reserved3
    assert len(header) == 0x4C

    tail = struct.pack("<I", 0)                # TerminalBlock
    return header + li + strings + tail
