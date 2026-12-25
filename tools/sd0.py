"""SD0 packed files: 'SD0\\0', u32 size of the whole packed file (multiple of 4), u32 unpacked size, then the stream.

Flag byte (lowest bit first): 0 = one plain byte; 1 = two bytes a, b with n = a & 15:
 n=2 plain run of (b<<4 | a>>4) + 18 bytes; n=1 byte b repeated (a>>4) + 3 times;
 n=0 copy of (next byte) + 16 bytes; n>=3 copy of n bytes; copies start b<<4 | a>>4 bytes back.
Unpacker in the game: SLPS_025.70 0x80016F28.   python -X utf8 -I tools/sd0.py test DISCDIR
"""
import ctypes, os, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DLL = os.path.join(os.path.dirname(HERE), 'work', 'sd0.dll')
SRC = os.path.join(HERE, 'sd0.c')
if not os.path.exists(DLL) or os.path.getmtime(DLL) < os.path.getmtime(SRC):
    subprocess.run(['gcc', '-O2', '-shared', '-o', DLL, SRC], check=True)
_l = ctypes.CDLL(DLL)


def unpack(b):
    assert b[:4] == b'SD0\0', b[:4]
    n = struct.unpack_from('<I', b, 8)[0]
    o = ctypes.create_string_buffer(n + 16)
    r = _l.sd0_unpack(b[12:], len(b) - 12, o, n)
    if r < 0:
        raise ValueError('bad SD0 stream %d' % r)
    unpack.used = r + 12
    return o.raw[:n]


def pack(d):
    o = ctypes.create_string_buffer(len(d) * 9 // 8 + 64)
    n = _l.sd0_pack(d, len(d), o)
    s = o.raw[:n]
    tot = (12 + n + 3) & ~3
    return (b'SD0\0' + struct.pack('<II', tot, len(d)) + s).ljust(tot, b'\0')


def repack(old, d):
    """pack d, keeping the packed bytes of the original file `old` wherever its contents did not change (small release patches)"""
    u = unpack(old); st = old[12:unpack.used]; o = ctypes.create_string_buffer(len(d) * 9 // 8 + len(old) + 256); k = ctypes.c_int()
    n = _l.sd0_repack(st + bytes(16), len(st), u + bytes(16), len(u), d + bytes(16), len(d), o, ctypes.byref(k)); assert n > 0 or not d
    s = o.raw[:n]; tot = (12 + n + 3) & ~3; r = (b'SD0\0' + struct.pack('<II', tot, len(d)) + s).ljust(tot, b'\0')
    assert unpack(r) == d; repack.kept = k.value; return r


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    import collections, mkd, time
    m = mkd.MKD(sys.argv[2])
    c, tot, d1, d2, big, t = collections.Counter(), 0, 0, 0, 0, time.time()
    for i in list(m.files)[1:]:
        b = m.get(i)
        u = unpack(b)
        tot += len(u)
        c[struct.unpack_from('<I', b, 4)[0] - len(b)] += 1
        c['slack', len(b) - unpack.used] += 1
        if i % 8 == 1:
            p = pack(u)
            assert unpack(p) == u
            d1 += len(b); d2 += len(p); big += len(p) > len(b)
    print('unpacked bytes', tot, 'header/size differences', c.most_common(12))
    print('repacked every 8th file: original', d1, 'ours', d2, 'bigger in', big, 'files; %.0f s' % (time.time() - t))
