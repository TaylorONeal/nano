"""Make iOpenPod write a full-size iTunesDB for the iPod nano 3rd gen.

The nano's own SysInfoExtended says DBVersion=3. iOpenPod 1.68.1 lets that
replace its correct table value (0x30), then writes 156-byte track records with
no room for media type, movie flag, artwork link or bookmark flags.
Importing this module ignores a reported version lower than the table value.
Call check(db_path) after every write.
"""
import dataclasses
import struct

from iopenpod.device import info as _info
from iopenpod.device.capabilities import capabilities_for_family_gen

MIN_VERSION = 0x30
MIN_MHIT = 624

_original = _info.DeviceInfo.capabilities.fget


def _capabilities(self):
    caps = _original(self)
    if not self.model_family:
        return caps
    table = capabilities_for_family_gen(
        self.model_family, self.generation or "",
        capacity=self.capacity, model_number=self.model_number)
    if table is not None and table.db_version > caps.db_version:
        caps = dataclasses.replace(caps, db_version=table.db_version)
    return caps


_info.DeviceInfo.capabilities = property(_capabilities)


def header(db_path):
    """Return (database version, size of the first track record)."""
    b = open(db_path, "rb").read()
    u = lambda o: struct.unpack_from("<I", b, o)[0]
    if b[:4] != b"mhbd":
        raise ValueError(f"{db_path}: not an iTunesDB")
    j = b.find(b"mhlt")
    i = j + u(j + 4)
    return u(0x10), (u(i + 4) if b[i:i + 4] == b"mhit" else 0)


def check(db_path):
    v, size = header(db_path)
    if v < MIN_VERSION or size < MIN_MHIT:
        raise SystemExit(f"BAD DATABASE: version {v:#x}, track record {size} bytes. DO NOT EJECT.")
    print(f"database format ok: version {v:#x}, track record {size} bytes")
