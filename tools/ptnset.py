"""Picture sets 'PTN\\0SET\\0': take apart, put English pictures in (they may be wider), put together again.
+0xC (base): u8 a, u8 b, b x u8, pad 4; u32 palette offset, u32 picture table offset (from base); then the frame offsets and frames
{u16 n, n x {u8 w, u8 h, u16 flags, s16 x, s16 y}}; picture table = offsets to sub-tables, sub-table = offsets to TX / CMP0 blocks."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptn import cmp0


def cmp0_pack(d):
    """runs: u8 zeros, u8 plain count, plain bytes; the size field includes the 12-byte header and the padding"""
    out, i, n = bytearray(), 0, len(d)
    while i < n:
        z = i
        while z < n and d[z] == 0 and z - i < 255: z += 1
        out.append(z - i); i = z
        if i >= n: break
        j = i
        while j < n and j - i < 255 and not (d[j] == 0 and d[j + 1:j + 3] == b'\0\0'): j += 1
        out.append(j - i); out += d[i:j]; i = j
    t = 12 + len(out); t += -t % 4
    return (b'CMP0' + struct.pack('<II', t, n) + out).ljust(t, b'\0')


class Set:
    def __init__(self, b):
        self.size, = struct.unpack_from('<I', b, 8); B = 12; self.b = b
        self.n = b[B + 1]; self.h = B + 2 + self.n; self.h += -self.h % 4
        pal, tab = struct.unpack_from('<II', b, self.h)
        self.head, self.pal, self.tail = bytearray(b[:B + tab]), B + pal, b[B + pal:]
        t = B + tab; k = struct.unpack_from('<I', b, t)[0] // 4; self.subs = []; self.share = []
        self.level1 = struct.unpack_from('<%dI' % k, b, t)
        for o in self.level1:
            s = t + o; m = struct.unpack_from('<I', b, s)[0] // 4; blk = []
            off = struct.unpack_from('<%dI' % m, b, s)
            for q in off: blk.append(self.block(s + q))
            self.subs.append(blk); self.share.append([off.index(q) for q in off])

    def block(self, p):
        b = self.b
        if b[p:p + 4] in (b'CMP0', b'TX\0\0'): return b[p:p + struct.unpack_from('<I', b, p + 4)[0]]
        raise ValueError('block %r' % b[p:p + 8])

    def pack(self):
        body, l1, o = b'', [], 4 * len(self.subs)
        for blk, sh in zip(self.subs, self.share):
            l1.append(o + len(body)); off, x = [], b''
            for i, q in enumerate(blk):
                if sh[i] < i and q == blk[sh[i]]: off.append(off[sh[i]]); continue      # one picture used twice
                off.append(4 * len(blk) + len(x)); x += q + bytes(-len(q) % 4)
            body += struct.pack('<%dI' % len(off), *off) + x
        t = struct.pack('<%dI' % len(l1), *l1) + body
        h = bytearray(self.head); struct.pack_into('<I', h, self.h, len(h) - 12 + len(t))
        out = bytes(h) + t + self.tail; out = bytearray(out); struct.pack_into('<I', out, 8, len(out) - (len(self.b) - self.size))
        return bytes(out)

    def frames(self):
        """[[offset in head, w, h, u, v, x, y], ...] per frame: size, place in the texture page, place on screen"""
        a = self.h + 8; k = struct.unpack_from('<H', self.head, a)[0] // 2; out = []
        for o in struct.unpack_from('<%dH' % k, self.head, a):
            p = a + o; n, = struct.unpack_from('<H', self.head, p)
            out.append([[p + 2 + 8 * i, *struct.unpack_from('<4B2h', self.head, p + 2 + 8 * i)] for i in range(n)])
        return out

    def pixels(self, i, j):
        q = self.subs[i][j]; d = cmp0(q, 0)[0] if q[:4] == b'CMP0' else q
        return d, struct.unpack_from('<HH', d, 8)


if __name__ == '__main__':
    import collections
    k = sys.argv[1]; c = collections.Counter(); ex = {}; d = 'work/u' + k
    for f in sorted(os.listdir(d)):
        b = open(d + '/' + f, 'rb').read(); p = b.find(b'PTN\0SET\0')
        while p >= 0:
            n, = struct.unpack_from('<I', b, p + 8); q = b[p:p + n]
            try:
                r = 'same' if Set(q).pack() == q else 'differs'
            except Exception as e: r = 'error ' + type(e).__name__
            c[r] += 1; ex.setdefault(r, []).append((f, hex(p), n)); p = b.find(b'PTN\0SET\0', p + 8)
    print(k, c, {a: v[:5] for a, v in ex.items() if a != 'same'})
