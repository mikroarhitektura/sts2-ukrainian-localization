"""Minimal Godot 4 PCK reader/lister/extractor.
usage: pck.py list <pck> [filter] | extract <pck> <outdir> [filter]"""
import struct, sys, os

def read_index(path):
    f = open(path, 'rb')
    magic = f.read(4)
    assert magic == b'GDPC', magic
    ver, maj, mi, pa = struct.unpack('<4I', f.read(16))
    flags = 0; base = 0; diroff = None
    if ver >= 2:
        flags, base = struct.unpack('<IQ', f.read(12))
    if ver >= 3:
        diroff, = struct.unpack('<Q', f.read(8))
    f.read(16*4)
    if diroff is not None:
        f.seek(diroff)
    if flags & 1:
        raise SystemExit('encrypted directory')
    n, = struct.unpack('<I', f.read(4))
    entries = []
    for _ in range(n):
        l, = struct.unpack('<I', f.read(4))
        p = f.read(l).rstrip(b'\0').decode('utf-8')
        off, size = struct.unpack('<QQ', f.read(16))
        md5 = f.read(16)
        ef = 0
        if ver >= 2:
            ef, = struct.unpack('<I', f.read(4))
        entries.append((p, off + base, size, ef))
    return f, (ver, maj, mi, pa, flags), entries

if __name__ == '__main__':
    cmd, pck = sys.argv[1], sys.argv[2]
    f, hdr, ents = read_index(pck)
    if cmd == 'list':
        flt = sys.argv[3] if len(sys.argv) > 3 else ''
        print('header', hdr, 'files', len(ents))
        for p, o, s, ef in ents:
            if flt in p: print(p, s, 'ENC' if ef & 1 else '')
    elif cmd == 'extract':
        out = sys.argv[3]; flt = sys.argv[4] if len(sys.argv) > 4 else ''
        for p, o, s, ef in ents:
            if flt not in p: continue
            dst = os.path.join(out, p.replace('res://', '').lstrip('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            f.seek(o); open(dst, 'wb').write(f.read(s))
        print('ok')
