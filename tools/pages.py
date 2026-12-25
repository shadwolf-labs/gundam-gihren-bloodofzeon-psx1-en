"""Texts made of 16x16 tiles (MP16 maps): the endings (script/endings.txt), the staff credits (script/credits.txt) and the
title cards of the campaigns. make(k, f, root) -> problems, or None if the file is not one of these.  NOTES.md "Tile maps"."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container, engpic
from PIL import Image, ImageDraw, ImageFont
END = {}
for l in open('script/endings.txt', encoding='utf-8'):
    if l[0] != '#': a, b = l.rstrip('\n').split('=', 1); END[a] = b.split('|')
G = "Gihren's Ambition Side Story"
CARD = {(1, 4362): ('Part 1', "Gihren's Ambition", 'Earth Federation'), (1, 4363): ('Part 2', 'Blood of Zeon', 'Earth Federation'),
        (1, 4364): (G, "Jamitov's Conspiracy", 'Titans (Jamitov)'), (1, 4365): (G, "Scirocco's Ambition", 'Titans (Scirocco)'),
        (1, 4366): (G, 'A Sign of Zeta', 'A.E.U.G.'), (1, 4367): (G, 'The Last Blitz of Zeon', 'Delaz Fleet'),
        (1, 4368): (G, 'A Magnificent Battle', 'Federation Disc Special'),
        (2, 4362): ('Part 1', "Gihren's Ambition", 'Principality of Zeon'), (2, 4363): ('Part 2', 'Blood of Zeon', 'Principality of Zeon'),
        (2, 4364): (G, 'The Legitimate Zeon', 'Legitimate Zeon'), (2, 4365): (G, "Garma's Glory", 'Zeon Reborn'),
        (2, 4366): (G, "Char's Counterattack", 'Neo Zeon'), (2, 4367): (G, "Haman's Sneer", 'Axis'),
        (2, 4368): (G, "Degwin's Melancholy", 'Zeon Disc Special')}


def tilemap(im):
    """picture of colour numbers -> (MP16, 256 wide picture block); equal tiles once, tile 0 = empty"""
    w, h = im.width // 16, im.height // 16; T = {bytes(256): 0}; m = []
    for i in range(w * h): x, y = i % w * 16, i // w * 16; m.append(T.setdefault(im.crop((x, y, x + 16, y + 16)).tobytes(), len(T)))
    n = max(1, -(-len(T) // 16)); tx = Image.new('L', (256, n * 16)); b = struct.pack('<%dH' % len(m), *m); b += bytes(-len(b) % 4)
    for t, i in T.items(): tx.paste(Image.frombytes('L', (16, 16), t), (i % 16 * 16, i // 16 * 16))
    return b'MP16' + struct.pack('<IHH', 12 + len(b), w, h) + b, container.mktx(256, n * 16, container.to4(tx.tobytes())), len(T)


def kinds(n): return ['M' if p.pack()[:4] == b'MP16' else 'T' if isinstance(p, container.Tx) else '-' for p in n.parts]


def sizes(n): return [struct.unpack_from('<2H', p.pack(), 8) for p, x in zip(n.parts, kinds(n)) if x == 'M']


def put(n, pages, where):
    bad = []; K = kinds(n)
    for im, a, t in zip(pages, [i for i, x in enumerate(K) if x == 'M'], [i for i, x in enumerate(K) if x == 'T']):
        m, x, c = tilemap(im)
        if c > 256: bad.append('%s: %d tiles, room for 256' % (where, c))
        n.parts[a] = container.Raw(m, 0); n.parts[t] = container.Raw(x, 0)
    return bad


def shade(m): return m.point([0 if v < 12 else max(1, 16 - round(v * 15 / 255)) for v in range(256)])


# start heights of the three pieces of each ending, from the game's program (file 11 +0x14114, disc 2: file 138): the pieces overlap
START = ((69, 138), (95, 190), (107, 214), (107, 214), (133, 266), (145, 290), (88, 176), (101, 202), (107, 214), (126, 252), (133, 266), (215, 430), (70, 140), (196, 392), (82, 164), (228, 456),
         (95, 190), (196, 392), (95, 190), (259, 518), (82, 164), (240, 480), (76, 152), (234, 468), (63, 126), (247, 494), (82, 184), (228, 456), (89, 178), (228, 456), (82, 164), (234, 468))


def ending(n, e, where, no):
    S = sizes(n); W = S[0][0] * 16; H = [h * 16 for _, h in S]; off = [0, *START[no]]; full = off[2] + H[2]; hole = (off[1] + H[1], off[2])
    P = 17; bad = []; f = engpic.font('dialog'); L = [engpic.wrap(p.replace('/', '|'), 286) for p in e[1:]]; need = P * sum(map(len, L))
    gap = min(26, (full - 8 - 24 - need) // max(1, len(L)))
    if gap < 6: bad.append('%s: ending too long (%d of %d)' % (where, need, full))
    im = Image.new('L', (W, full)); d = ImageDraw.Draw(im); t = '- %s -' % e[0]; d.text(((288 - engpic.width(t)) // 2, 15), t, font=f, fill=255, anchor='ls'); y = 20
    for p in L:
        y += gap
        for l in p:
            if hole[1] > hole[0] and y < hole[1] and y + P > hole[0]: y = hole[1]      # rows that no piece covers
            d.text((0, y + 13), l, font=f, fill=255, anchor='ls'); y += P
    if y > full: bad.append('%s: ending runs over (%d of %d)' % (where, y, full))
    im = shade(im); return put(n, [im.crop((0, o, W, o + h)) for o, h in zip(off, H)], where) + bad


def lines(im):
    g = im.load(); r = [any(g[x, y] and g[x, y] < 9 for x in range(im.width)) for y in range(im.height)]; L = []; y = 0
    while y < im.height:
        if r[y]:
            a = y
            while y < im.height and r[y]: y += 1
            if y - a > 5: L.append((a, y))
        y += 1
    return L


def old(m, t):
    w, h = struct.unpack_from('<2H', m, 8); c = struct.unpack_from('<%dH' % (w * h), m, 12); a, b, px = container.tx(t)
    q = Image.frombytes('L', (a, b), container.to8(px)); im = Image.new('L', (w * 16, h * 16))
    for i, x in enumerate(c): im.paste(q.crop((x % 16 * 16, x // 16 * 16, x % 16 * 16 + 16, x // 16 * 16 + 16)), (i % w * 16, i // w * 16))
    return im


_c = {}


def credit_canvas(k):
    if k in _c: return _c[k]
    I = []
    for f in range(4348, 4362) if k == 1 else range(27, 41):
        for n in container.File(open('work/u%d/%04d.bin' % (k, f), 'rb').read()).root.parts: I.append(old(n.parts[0].b, n.parts[1].pic()))
    im = Image.new('L', (288, sum(i.height for i in I))); y = 0; tops = []
    for i in I: im.paste(i, (0, y)); tops.append(y); y += i.height
    C = [l.rstrip('\n') for l in open('script/credits.txt', encoding='utf-8') if l[0] != '#']; L = lines(im); assert len(L) == len(C), (len(L), len(C))
    out = Image.new('L', im.size); d = ImageDraw.Draw(out); g = im.load(); cast = True; bad = []
    for (a, b), e in zip(L, C):
        if e == 'Staff': cast = False
        e = e.split('|'); x0 = next(x for x in range(288) if any(g[x, y] and g[x, y] < 9 for y in range(a, b))) // 16 * 16; mid = e[0] in ('Cast', 'Staff', 'Animation Part') or 'Co., Ltd.' in e[0]
        for j, t in enumerate(e):
            x = x0 if j == 0 else 192 if cast else 160
            s = next((s for s in ('dialog', 'small', 'tiny') if engpic.width(t, s) <= ((184 if cast else 156) if len(e) > 1 and j == 0 else 288 - x + 14)), None)
            if not s: bad.append('credit too wide: ' + t); s = 'tiny'
            x = min(x, 287 - int(engpic.width(t, s)))
            if mid: x = (288 - engpic.width(t, s)) // 2
            d.text((x, (a + b + 1) // 2 + 5), t, font=engpic.font(s), fill=255, anchor='ls')
    _c[k] = shade(out), tops, bad; return _c[k]


def card(n, k, f):
    im = Image.new('L', (320, 240), 0); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(CARDFONT, s)
    a, b, c = CARD[k, f]; s = 34
    while F(s).getlength(b) > 278: s -= 1
    d.text((160, 88), a, font=F(16), fill=255, anchor='ms'); d.text((160, 129), b, font=F(s), fill=255, anchor='ms'); d.text((160, 170), '~  %s  ~' % c, font=F(16), fill=255, anchor='ms')
    def tone(y, t, h): return 1 + 6 * max(0, y - t) / h                             # white at the top, grey at the bottom, like the original
    g = im.load(); o = Image.new('L', im.size, 15); q = o.load()
    for y in range(240):
        t = tone(y, 74, 15) if y < 95 else tone(y, 104, 26) if y < 145 else tone(y, 157, 15)
        for x in range(320):
            if g[x, y] > 10: q[x, y] = min(15, max(1, round(15 - (15 - min(t, 8)) * g[x, y] / 255)))
    return put(n, [o], '%d:%d' % (k, f))


CARDFONT = 'C:/Windows/Fonts/georgiab.ttf'


def make(k, f, root):
    f1 = f if k == 1 else f - 127; w = '%d:%d' % (k, f)
    if k < 3 and 1681 <= f1 <= 1688: return [x for i, n in enumerate(root.parts) for x in ending(n, END['%d.%d' % (f1, i)], '%s.%d' % (w, i), 4 * (f1 - 1681) + i)]
    if k == 1 and 4348 <= f <= 4361 or k == 2 and 27 <= f <= 40:
        im, tops, bad = credit_canvas(k); i = 4 * (f - (4348 if k == 1 else 27)); out = list(bad) if not i else []
        for j, n in enumerate(root.parts): h = sizes(n)[0][1] * 16; out += put(n, [im.crop((0, tops[i + j], 288, tops[i + j] + h))], w)
        return out
    if (k, f) in CARD: return card(root, k, f)
