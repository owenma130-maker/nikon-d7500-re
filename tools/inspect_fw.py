import json, struct, binascii, hashlib, sys, os
import numpy as np

HDR = 0x20
SEC = 256

def load_key(path):
    k = json.load(open(path))
    return [np.frombuffer(bytes.fromhex(k[n]), dtype=np.uint8) for n in ("T1","T2","T3")]

def decrypt(raw, t1, t2, t3):
    body = raw[HDR:]
    pad = -len(body) % SEC
    sectors = np.frombuffer(body + b"\0"*pad, dtype=np.uint8).reshape(-1, SEC)
    j = np.arange(sectors.shape[0])
    plain = (sectors ^ t1 ^ (t2[j & 0xFF] ^ t3[(j >> 8) & 0xFF])[:, None])
    out = plain.tobytes()[:len(body)]
    return raw[:HDR] + raw[HDR:HDR+32] + out[32:]

def analyse(path, t1, t2, t3):
    raw = open(path,'rb').read()
    name = os.path.basename(path)
    print(f"\n===== {name}  ({len(raw):,} bytes)")
    label_ok = raw[HDR:HDR+32] == b" "*32
    print(f"  space-label @0x20: {'legacy OK' if label_ok else 'NOT legacy'}")
    hdr = raw[:HDR]
    plain = decrypt(raw, t1, t2, t3)
    body = plain[HDR:]
    try:
        count, dirsize = struct.unpack_from(">II", body, 0x20)
        print(f"  module count={count} dirsize={dirsize} (expect {48+32*count})")
    except Exception as e:
        print("  directory read failed:", e); return
    if not (0 < count <= 64 and dirsize == 48+32*count):
        print("  -> directory does not parse as legacy Nikon format")
        return
    mods=[]
    ok = True
    payload_end = len(body)-16
    expect = dirsize
    for i in range(count):
        off = 0x30 + i*32
        nm = body[off:off+16].rstrip(b"\0")
        start, length = struct.unpack_from(">II", body, off+16)
        try: nm_s = nm.decode("ascii")
        except: nm_s = repr(nm)
        print(f"    [{i+1}] {nm_s:20s} off=0x{start:08x} len=0x{length:08x} ({length:,})")
        mods.append((nm_s,start,length))
        if start != expect: print(f"        !! start 0x{start:x} != expected 0x{expect:x}"); ok=False
        if start+length > payload_end: print("        !! extends past trailer"); ok=False
        expect = start+length
    if expect != payload_end:
        print(f"  !! last module ends 0x{expect:x}, expected 0x{payload_end:x}"); ok=False
    else:
        print("  extents chain cleanly to the 16-byte trailer")
    # CRCs
    crcs_ok = 0
    for nm,start,length in mods:
        m = body[start:start+length]
        stored = struct.unpack_from(">H", m, length-2)[0]
        calc = binascii.crc_hqx(m[:-2], 0)
        if stored == calc: crcs_ok += 1
        else: print(f"    !! {nm} CRC stored 0x{stored:04x} computed 0x{calc:04x}")
    pkg_stored = struct.unpack_from(">H", body, len(body)-16)[0]
    pkg_calc = binascii.crc_hqx(body[:-16], 0)
    print(f"  module CRCs passing: {crcs_ok}/{len(mods)}   package CRC: {'OK' if pkg_stored==pkg_calc else f'MISMATCH stored 0x{pkg_stored:04x} calc 0x{pkg_calc:04x}'}")
    print(f"  header[0:20] = {hdr[:20].hex()}")
    print(f"  SHA1(body)   = {hashlib.sha1(body).hexdigest()}  (keyed K8 means these differ)")
    z = plain.count(0)
    print(f"  zero-byte ratio: {100*z/len(plain):.2f}%")
    return plain

if __name__ == "__main__":
    key = sys.argv[1]
    t1,t2,t3 = load_key(key)
    for p in sys.argv[2:]:
        analyse(p, t1, t2, t3)
