"""Title screen: "Translation by shadwolf-labs" under the copyright line (its picture grows from 8 to 16 rows into the empty rows of its own
place in video memory, and both lines move up 8 dots to stay inside what a TV shows).   draw(items) -> 1 if this file has the line"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engpic
from PIL import Image, ImageDraw, ImageFont
TEXT = 'Translation by shadwolf-labs'


def line(w, size=8):
    """8 rows of dots: hard-edged small letters, 4 times as large first, then brought down (even weight)"""
    f = ImageFont.truetype(os.path.join(engpic.FD, 'CabinCondensed-Bold.ttf'), size * 8); im = Image.new('L', (w * 8, 64)); d = ImageDraw.Draw(im); x = 0
    n = [f.getlength(c) * 1.12 + 5 for c in TEXT]; x = (w * 8 - sum(n)) / 2
    for c, k in zip(TEXT, n): d.text((x, 54), c, font=f, fill=255, anchor='ls'); x += k
    q = im.resize((w, 8), Image.BOX).tobytes(); return bytes(0 if v < 50 else max(1, 12 - v * 14 // 255) for v in q)


def draw(items):
    for it in items:
        w, h, px = it.pix()
        if (w, h) != (244, 8) or not it.frames: continue
        f = it.frames[0][0]; it.set(w, 16, px + line(w)); y, = struct.unpack_from('<h', it.owner.set.head, f + 6); struct.pack_into('<h', it.owner.set.head, f + 6, y - 8); return 1
    return 0


def draw3(F):
    """disc 3 (file 1781): the copyright line is a picture with 256 colours, 246 x 12, with 4 free rows below it in video memory"""
    import container, ptnset
    for p in [p for p in F.root.parts if isinstance(p, container.Ptn)] if isinstance(F.root, container.Mrg) else [F.root]:
        st = p.set
        for i, b in enumerate(st.subs):
            for j in range(len(b)):
                t = st.pixels(i, j)[0]; w, h = struct.unpack_from('<2H', t, 8)
                if (w, h) != (246, 12): continue
                pal, ix = container.palettes(st); q = [c[:3] for c in pal[ix[i]]]; W = (len(t) - 12) // h; px = t[12:12 + W * h]
                a, z = 2, 10                                       # the letters. The original carries a piece of the background around them: made see-through
                dark = min(range(1, len(q)), key=lambda c: sum(q[c])); near = {v: min(range(1, len(q)), key=lambda c: sum((k - (270 - v * 18)) ** 2 for k in q[c])) for v in range(1, 16)}
                g = [[px[(a + r) * W + x] if sum(q[px[(a + r) * W + x]]) > 120 and max(q[px[(a + r) * W + x]]) - min(q[px[(a + r) * W + x]]) < 16 else 0 for x in range(W)] for r in range(z - a)] + [[0] * W for _ in range(16 - z + a)]; m = line(w // 4 * 4); mw = w // 4 * 4
                for n, v in enumerate(m):
                    if v: g[8 + n // mw][n % mw] = near[v]
                lit = lambda r, x: 0 <= r < 16 and 0 <= x < w and g[r][x]; new = bytearray(g[r][x] or (dark if any(lit(r + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) else 0) for r in range(16) for x in range(W))
                o = t[:4] + struct.pack('<IHH', 12 + len(new), w, 16) + bytes(new); st.subs[i][j] = ptnset.cmp0_pack(o) if b[j][:4] == b'CMP0' else o
                f = st.frames()[i][j][0]; st.head[f + 1] = 16; y, = struct.unpack_from('<h', st.head, f + 6); struct.pack_into('<h', st.head, f + 6, y + a - 6); p.dirty = True; return 1
    return 0


if __name__ == '__main__':
    import container
    F = container.File(open('work/u1/1752.bin', 'rb').read()); print(draw(F.items)); i = [i for i in F.items if i.pix()[:2] == (244, 16)][0]; b = F.pack(); w, h, p = i.pix()
    print(i.frames, len(b)); Image.frombytes('L', (w, h), bytes(0 if v == 0 else 270 - v * 16 for v in p)).resize((w * 5, h * 5), 0).save('captures/zz.png')
