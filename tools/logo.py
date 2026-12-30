"""English title logos in the style of the originals (silver bevelled letters; gold on disc 3).   draw(root, k): changes the title file (1752 / 1879 / 1781)
Discs 1, 2: part 9 = tile map 19 x 6, part 6 = 128 x 224 picture (112 tiles of 16 x 16, 256 colours), part 3 = its palette. Disc 3: two halves of 148 x 92, gold 180 x 40."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import container, ptnset
SMALL, BIG, GOLD = "MOBILE SUIT GUNDAM: GIHREN'S AMBITION", 'BLOOD OF ZEON', 'STRATEGY INSTRUCTIONS'
S = 6                                             # drawn this many times larger, then brought down
SERIF, SANS = 'C:/Windows/Fonts/georgiab.ttf', 'C:/Windows/Fonts/bahnschrift.ttf'
SILVER = ((0, 150), (.18, 175), (.28, 232), (.46, 255), (.52, 205), (.60, 150), (.80, 105), (1, 78))
YELLOW = ((0, (232, 208, 112)), (.30, (255, 246, 190)), (.45, (250, 232, 130)), (.55, (214, 180, 50)), (1, (176, 136, 16)))


def words(text, big, small, slant, squeeze, gap, space):
    """mask (S times large) of the text in small capitals: first letter of a word taller; leaning to the right"""
    f = {1: ImageFont.truetype(SERIF, big * S), 0: ImageFont.truetype(SERIF, small * S)}; run = []; x = 0
    for n, w in enumerate(text.split(' ')):
        x += space * S if n else 0
        for i, c in enumerate(w): k = f[i == 0 and w != 'OF']; b = k.getbbox(c, anchor='ls'); run.append((x - b[0], c, k)); x += b[2] - b[0] + gap * S
    h = big * S; im = Image.new('L', (int(x) + 8 * S, h + 4 * S)); d = ImageDraw.Draw(im)
    for a, c, k in run: d.text((a + 2 * S, h), c, font=k, fill=255, anchor='ls')
    im = im.crop(im.getbbox()); im = im.resize((int(im.width * squeeze), im.height), Image.LANCZOS); w, h = im.size; e = int(h * slant)
    return im.transform((w + e, h), Image.AFFINE, (1, slant, -e, 0, 1, 0), Image.BICUBIC)


def fat(m, r): return m.filter(ImageFilter.GaussianBlur(r * .5)).point(lambda v: 255 if v > 10 else 0) if r else m


def ramp(stops, t):
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if t <= b: u = (t - a) / (b - a); return np.array(p, float) + (np.array(q, float) - np.array(p, float)) * u
    return np.array(stops[-1][1], float)


def grow(a, r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; o = a.copy()
    for dy in range(-r, r + 1):
        s = int((r * r - dy * dy) ** .5); b = np.roll(a, dy, 0); c = np.cumsum(np.pad(b, ((0, 0), (s + 1, s))).astype(int), 1); o |= (c[:, 2 * s + 1:] - c[:, :-2 * s - 1]) > 0
    return o


def metal(W, H, mask, ox, oy, stops, rim, tint=(1, 1, 1)):
    """-> (picture H x W x 3, solid H x W): dark edge, grey rim lit from the upper left, dark groove, banded face"""
    m = np.zeros((H * S, W * S), bool); a = np.array(mask) > 127; y, x = int(oy * S), int(ox * S); m[y:y + a.shape[0], x:x + a.shape[1]] = a
    r1, r2, r3 = grow(m, int(.8 * S)), grow(m, int(1.9 * S)), grow(m, int(2.7 * S)); r3 |= np.roll(np.roll(r3, S // 2, 0), S // 2, 1)
    c = np.zeros((H * S, W * S, 3)); tint = np.array(tint); d = S
    c[r3] = 14 * tint; up = r2 & ~np.roll(np.roll(r2, d, 0), d, 1); lo = r2 & ~np.roll(np.roll(r2, -d, 0), -d, 1)
    c[r2] = rim[1] * tint; c[up] = rim[0] * tint; c[lo] = rim[2] * tint; c[r1] = 24 * tint
    n = a.shape[0]; rows = np.zeros((H * S, 3))
    for v in range(H * S): t = min(1, max(0, (v - y) / n)); rows[v] = ramp(stops, t) * (1 if v // S % 2 else .955)
    c[m] = np.broadcast_to(rows[:, None], c.shape)[m]; hi = m & ~np.roll(np.roll(m, S // 2, 0), S // 2, 1); c[hi] = np.minimum(255, c[hi] * 1.15 + 12)
    al = r3.reshape(H, S, W, S).mean((1, 3)); col = (c * r3[..., None]).reshape(H, S, W, S, 3).mean((1, 3)) / np.maximum(al, .001)[..., None]
    return col, al > .45


def silver(W, H):
    """the whole logo of the main game, W x H"""
    m = words(BIG, 68, 55, .2, 1, 3, 13); w = (W - 9) * S; m = m.resize((w, 62 * S), Image.LANCZOS); col, al = metal(W, H, m, 4, 24, SILVER, (150, 100, 58))
    f = ImageFont.truetype(SANS, 13 * S); f.set_variation_by_axes([700, 88]); q = Image.new('L', (W * S, 18 * S)); d = ImageDraw.Draw(q); n = [f.getlength(c) + .9 * S for c in SMALL]; x = (W * S - sum(n)) / 2
    for c, k in zip(SMALL, n): d.text((x, 13.2 * S), c, font=f, fill=255, anchor='ls'); x += k
    a = np.array(q) > 127; e = grow(a, int(1.1 * S)); t = np.zeros(a.shape + (3,)); t[e] = 12
    for v in range(a.shape[0]): t[v][a[v]] = 205 - 70 * v / a.shape[0]
    A = e.reshape(18, S, W, S).mean((1, 3)); T = (t * e[..., None]).reshape(18, S, W, S, 3).mean((1, 3)) / np.maximum(A, .001)[..., None]; k = A > .4
    col[:18][k] = T[k]; al[:18] |= k; return col, al


def gold(W, H):
    m = words(GOLD, 30, 25, .12, 1, 2.4, 10); m = m.resize(((W - 8) * S, 31 * S), Image.LANCZOS); return metal(W, H, m, 4, 4, YELLOW, (240, 190, 120), (1, .86, .42))


GILT = ((0, (255, 206, 60)), (.30, (255, 236, 130)), (.52, (255, 255, 236)), (.66, (255, 240, 150)), (1, (226, 150, 16)))


def quiz(W, H, two=False):
    """title of the quiz on disc 3 (file 10, two halves of 144 x 75): gold letters like the original's, small line on top"""
    if two: L = [('BLOOD OF ZEON', 15, 34, W - 8), ('QUIZ', 51, 22, 84)]
    else: L = [('BLOOD OF ZEON QUIZ', 18, 52, W - 8)]
    col = np.zeros((H, W, 3)); al = np.zeros((H, W), bool)
    for s, y, h, w in L:
        m = words(s, 68, 56, .2, 1, 3, 14).resize((w * S, h * S), Image.LANCZOS); c, a = metal(W, H, m, (W - w) / 2, y, GILT, (176, 128, 70), (1, .72, .30)); k = a & ~al if s == 'QUIZ' else a; col[k] = c[k]; al |= a
    f = ImageFont.truetype(SANS, 12 * S); f.set_variation_by_axes([700, 88]); q = Image.new('L', (W * S, 14 * S)); d = ImageDraw.Draw(q); n = [f.getlength(c) + .8 * S for c in SMALL]; x = (W * S - sum(n)) / 2
    for c, k in zip(SMALL, n): d.text((x, 11.5 * S), c, font=f, fill=255, anchor='ls'); x += k
    a = np.array(q) > 127; e = grow(a, int(1.1 * S)); t = np.zeros(a.shape + (3,)); t[e] = (30, 18, 6); t[a] = (250, 196, 60)
    A = e.reshape(14, S, W, S).mean((1, 3)); T = (t * e[..., None]).reshape(14, S, W, S, 3).mean((1, 3)) / np.maximum(A, .001)[..., None]; k = A > .4
    col[:14][k] = T[k]; al[:14] |= k; return col, al


def index(col, al, pal, blue=0):
    ok = [i for i in range(1, len(pal)) if pal[i][3]]; P = np.array([pal[i][:3] for i in ok], float); c = col * (1 - blue, 1 - blue, 1 + blue)
    d = ((c[:, :, None] - P[None, None]) ** 2 * (1, 1.4, .8)).sum(-1); return np.where(al, np.array(ok)[d.argmin(-1)], 0).astype(np.uint8)


def palette(b): n = (struct.unpack_from('<I', b, 4)[0] - 12) // 2; return [((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31, c != 0) for c in struct.unpack_from('<%dH' % n, b, 12)]


def draw(root, k):
    if k < 3:
        P = root.parts; mp, tx = P[9], P[6]; assert mp.b[:4] == b'MP16' and struct.unpack_from('<2H', mp.b, 8) == (19, 6); t = tx.pic(); assert struct.unpack_from('<2H', t, 8) == (128, 224)
        g = index(*silver(304, 96), palette(P[3].b), .06 if k == 2 else 0); T = {bytes(256): 0}; m = []
        for i in range(114): x, y = i % 19 * 16, i // 19 * 16; m.append(T.setdefault(g[y:y + 16, x:x + 16].tobytes(), len(T)))
        assert len(T) <= 112, len(T); o = np.zeros((224, 128), np.uint8)
        for q, n in T.items(): o[n // 8 * 16:n // 8 * 16 + 16, n % 8 * 16:n % 8 * 16 + 16] = np.frombuffer(q, np.uint8).reshape(16, 16)
        new = t[:12] + o.tobytes(); assert len(new) == len(t); tx.b = new if tx.b[:4] == b'TX\0\0' else ptnset.cmp0_pack(new); mp.b = mp.b[:12] + struct.pack('<114H', *m); return len(T)
    for p in [p for p in root.parts if isinstance(p, container.Ptn)]:
        st = p.set; t = [st.pixels(0, j)[0] for j in range(len(st.subs[0]))]
        if [struct.unpack_from('<2H', a, 8) for a in t] != [(148, 92), (148, 92), (180, 40)]: continue
        pal, ix = container.palettes(st); q = pal[ix[0]]; g = index(*silver(296, 92), q); h = index(*gold(180, 40), q)
        for j, a in enumerate((g[:, :148], g[:, 148:], h)): o = t[j][:12] + a.tobytes(); assert len(o) == len(t[j]); st.subs[0][j] = ptnset.cmp0_pack(o) if st.subs[0][j][:4] == b'CMP0' else o
        p.dirty = True; return 1
    return 0


if __name__ == '__main__':                        # preview on the real title screens
    B = Image.new('RGB', (1920, 1440))
    for n, (k, f, s, x, y) in enumerate(((1, 1752, 'v1/s04800', 11, 16), (2, 1879, 'v2/s04800', 11, 16), (3, 1781, 'v3/s03000', 12, 17))):
        F = container.File(open('work/u%d/%04d.bin' % (k, f), 'rb').read()); print(k, draw(F.root, k)); b = Image.open('captures/%s.png' % s).convert('RGB')
        W, H = (304, 96) if k < 3 else (296, 92); L = [(silver(W, H), x, y)] + ([(gold(180, 40), x + 113, y + 94)] if k == 3 else [])
        for (c, a), x, y in L:
            Z = Image.new('RGB', (c.shape[1], c.shape[0]), (70, 40, 60)); b.paste(Z, (x, y)); b.paste(Image.fromarray(np.clip(c * .82, 0, 255).astype('uint8')), (x, y), Image.fromarray((a * 255).astype('uint8')))
        B.paste(b.resize((960, 720), 0), (n % 2 * 960, n // 2 * 720))
    B.save('captures/zz.png')
