#!/usr/bin/env python3
"""Create para_ota_marker.simg for a Rabbit R1 stuck on "dm-verity corruption".

The output is an Android sparse image of the 512 KB `para` partition. It writes
one 4 KB block at offset 0x1000 (the 32-bit value 1, then zeros) and skips the
rest, including the first 4 KB. This script never talks to the R1.
"""
import struct

BLOCK = 4096
TOTAL = 0x80000 // BLOCK          # para is 0x80000 bytes on the R1
RAW, SKIP = 0xCAC1, 0xCAC3


def chunk(kind, blocks, data=b""):
    return struct.pack("<HHII", kind, 0, blocks, 12 + len(data)) + data


marker = struct.pack("<I", 1) + bytes(BLOCK - 4)
image = struct.pack("<IHHHHIIII", 0xED26FF3A, 1, 0, 28, 12, BLOCK, TOTAL, 3, 0)
image += chunk(SKIP, 1) + chunk(RAW, 1, marker) + chunk(SKIP, TOTAL - 2)

with open("para_ota_marker.simg", "wb") as f:
    f.write(image)
print(f"para_ota_marker.simg: {len(image)} bytes, writes block 1 of {TOTAL}")
