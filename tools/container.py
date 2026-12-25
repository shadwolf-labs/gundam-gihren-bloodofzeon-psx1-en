"""One unpacked MKD file as a tree: MRG bundles, picture sets (PTN), loose pictures (TX), raw parts; put back together with changes.
  f = File(bytes); f.items -> [Item] every text-like 4-bit picture (a picture cut in two at 248 pixels counts as one)
  item.pix() -> (w, h, pixels one byte each); item.set(w, h, pixels); f.pack() -> bytes (identical if nothing changed)"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptnset
from ptn import cmp0


def tx(b):
    n, w, h = struct.unpack_from('<IHH', b, 4); w = (w + 3) // 4 * 4; return w, h, b[12:12 + w * h // 2]     # rows are padded to 4 pixels


def mktx(w, h, px4): return b'TX\0\0' + struct.pack('<IHH', 12 + len(px4), w, h) + px4


def to8(px): return bytes(x for b in px for x in (b & 15, b >> 4))


def to4(px): return bytes(px[i] | px[i + 1] << 4 for i in range(0, len(px), 2))


class Raw:
    def __init__(s, b, o): s.b = b
    def pack(s): return s.b


class Tx(Raw):                                  # a loose picture
    def pic(s): return s.b if s.b[:4] == b'TX\0\0' else cmp0(s.b, 0)[0]


class Mrg:
    def __init__(s, b, o):
        s.b = b; n = struct.unpack_from('<I', b, 8)[0]; s.o = o; s.parts = []
        for x in struct.unpack_from('<%dI' % n, b, 12): s.parts.append(node(b[x:x + struct.unpack_from('<I', b, x - 4)[0]], o + x))

    def pack(s):
        o, off, body = 12 + 4 * len(s.parts), [], b''
        for q in s.parts:
            q = q.pack(); off.append(o + 4); q = struct.pack('<I', len(q)) + q; q += bytes(-len(q) % 4); body += q; o += len(q)
        return b'MRG\0' + struct.pack('<II', o, len(s.parts)) + struct.pack('<%dI' % len(off), *off) + body


class Ptn:
    def __init__(s, b, o):
        s.b, s.o, s.set, s.dirty = b, o, ptnset.Set(b), False
        t = len(s.set.head); s.place = {}
        for i, l in enumerate(s.set.level1):
            for j in range(len(s.set.subs[i])): s.place[i, j] = o + t + l + struct.unpack_from('<I', b, t + l + 4 * j)[0]

    def pack(s): return s.set.pack() if s.dirty else s.b


def node(b, o):
    m = b[:4]
    try:
        if m == b'MRG\0': r = Mrg(b, o)
        elif b[:8] == b'PTN\0SET\0': r = Ptn(b, o)
        elif m == b'TX\0\0' or m == b'CMP0': r = Tx(b, o); r.o = o
        else: return Raw(b, o)
        return r
    except (struct.error, IndexError, ValueError, ZeroDivisionError): return Raw(b, o)


class Item:
    """one or two pictures of a set shown side by side (cut at 248), or a loose picture"""
    def __init__(s, owner, refs, frames, place): s.owner, s.refs, s.frames, s.place = owner, refs, frames, place

    def pics(s):
        if isinstance(s.owner, Tx): return [tx(s.owner.pic())]
        return [tx(s.owner.set.pixels(i, j)[0]) for i, j in s.refs]

    def pix(s):
        P = s.pics(); h = P[0][1]; w = sum(p[0] for p in P); P = [(a, to8(c)) for a, _, c in P]
        return w, h, b''.join(c[y * a:y * a + a] for y in range(h) for a, c in P)

    def set(s, w, h, px, u=None, v=None):
        """new picture(s): the same number of parts; one part may get a new size and place (u, v) in the texture page"""
        o = s.owner
        if isinstance(o, Tx): o.b = mktx(w, h, to4(px)); return
        o.dirty = True; x = 0; ws = [w] if len(s.refs) == 1 else [p[0] for p in s.pics()]
        assert sum(ws) == w and w % 4 == 0
        for k, ((i, j), a) in enumerate(zip(s.refs, ws)):
            t = mktx(a, h, to4(b''.join(px[y * w + x:y * w + x + a] for y in range(h)))); x += a
            r = struct.unpack_from('<H', o.set.pixels(i, j)[0], 8)[0]
            if r != a and (r + 3) // 4 * 4 == a: t = t[:8] + struct.pack('<H', r) + t[10:]; a = r          # keep an odd width
            o.set.subs[i][j] = ptnset.cmp0_pack(t) if o.set.subs[i][j][:4] == b'CMP0' else t
            if s.frames:
                f = s.frames[k]; struct.pack_into('<2B', o.set.head, f[0], a, h)
                if u is not None: struct.pack_into('<2B', o.set.head, f[0] + 2, u, v)


class File:
    def __init__(s, b):
        s.b = b; s.root = node(b, 0); s.items = []; s.walk(s.root)

    def walk(s, n):
        if isinstance(n, Mrg):
            for p in n.parts: s.walk(p)
        elif isinstance(n, Tx):
            if n.pic()[:4] == b'TX\0\0' and four(n.pic()): s.items.append(Item(n, None, None, getattr(n, 'o', 0)))
        elif isinstance(n, Ptn):
            q = n.set
            try: fr = q.frames()
            except struct.error: fr = []
            for i, blk in enumerate(q.subs):
                f = fr[i] if i < len(fr) and len(fr[i]) == len(blk) else None; j = 0
                while j < len(blk):
                    if not four(q.pixels(i, j)[0]): j += 1; continue
                    k = [j]
                    if f and j + 1 < len(blk) and f[j][1] == 248 and f[j + 1][5] == f[j][5] + 248 and f[j + 1][6] == f[j][6] and f[j + 1][2] == f[j][2] and four(q.pixels(i, j + 1)[0]): k.append(j + 1)
                    s.items.append(Item(n, [(i, a) for a in k], [f[a] for a in k] if f else None, n.place[i, j])); j = k[-1] + 1

    def pack(s): return s.root.pack()


def four(t):
    if len(t) < 12: return False
    w, h = struct.unpack_from('<HH', t, 8); w = (w + 3) // 4 * 4; return w * h > 0 and len(t) - 12 >= w * h // 2 and len(t) - 12 < w * h * 3 // 4


def palettes(st):
    """colours of a set: list of palettes [(r, g, b, solid)] and the palette number of every sub-table"""
    t = st.tail; n = struct.unpack_from('<I', t, 0)[0] // 4; out = []
    for o in struct.unpack_from('<%dI' % n, t, 0):
        if t[o:o + 4] != b'PL\0\0': out.append(None); continue
        k = (struct.unpack_from('<I', t, o + 4)[0] - 12) // 2
        out.append([((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31, c != 0) for c in struct.unpack_from('<%dH' % k, t, o + 12)])
    h = st.head; m = h[13]; idx = list(h[14:14 + m]) if m else []
    return out, [idx[i] if i < len(idx) and idx[i] < len(out) else 0 for i in range(len(st.subs))]
