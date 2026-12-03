import struct

kernel_min = 0xffffffff80000000
kernel_max = 0xffffffffffffffff
page_align = 0x1fffff

def candidate_pointers(blob):
    found = []
    for i in range(0, len(blob) - 7, 8):
        val = struct.unpack_from("<Q", blob, i)[0]
        if kernel_min <= val <= kernel_max:
            found.append((i, val))
    return found

def base_from_leak(blob, known_offset):
    for _, val in candidate_pointers(blob):
        base = val - known_offset
        if base & page_align == 0:
            return base
    return None

def hex_leak(blob):
    return blob.hex() if blob else ""