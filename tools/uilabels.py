"""English for the interface pictures (script/ui.txt): buttons, labels, message boxes.  UI = {(w, h, pixels): [(kind, text), ...]};
draw(item, jobs) -> problems.  Colour numbers run from 1 (lightest) to 15 (darkest), 0 = see-through."""
import collections, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container, engpic
from PIL import Image, ImageDraw, ImageFont
ST = ('dialog', 'small', 'tiny', 'mini')
FILES = {}


# terrain codes of the unit page: the game colours them with palettes that only have colours 1-3 (3 = the strokes), so no soft edges here
PIX = {'S': '.###.|#...#|#....|.###.|....#|#...#|.###.', 'A': '.###.|#...#|#...#|#####|#...#|#...#|#...#', 'W': '#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#',
       'C': '.###.|#...#|#....|#....|#....|#...#|.###.', 'F': '#####|#....|#....|####.|#....|#....|#....', 'M': '#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#',
       'D': '####.|#...#|#...#|#...#|#...#|#...#|####.', 'L': '#....|#....|#....|#....|#....|#....|#####',
       'p': '....|....|###.|#..#|#..#|#..#|###.|#...|#...', 'r': '....|....|#.##|##..|#...|#...|#...', 'a': '....|....|.##.|...#|.###|#..#|.###',
       'o': '....|....|.##.|#..#|#..#|#..#|.##.', 't': '.#..|.#..|####|.#..|.#..|.#..|..##', 'e': '....|....|.##.|#..#|####|#...|.###'}


def load():
    want = collections.OrderedDict()
    for l in open('script/ui.txt', encoding='utf-8'):
        if l[0] == '#' or not l.strip(): continue
        a, kind, text = l.rstrip('\n').split('|', 2); k, a = a.split(':') if ':' in a else ('1', a); f, p = a.split('@'); want.setdefault((k, int(f), int(p, 16)), []).append((kind, text))
    out = {}; tpl = collections.defaultdict(list); left = set(want)
    for k, f in sorted({x[:2] for x in want}):
        for it in container.File(open('work/u%s/%04d.bin' % (k, f), 'rb').read()).items:
            q = it.pix()
            if (k, f, it.place) in want: out.setdefault(q, want[k, f, it.place]); left.discard((k, f, it.place))
            if q[:2] in ((40, 17), (60, 16), (84, 16)) and q[2][:3] == b'\1\1\1' and q[2][q[0]:q[0] + 2] == b'\1\4': tpl[q[:2]].append(q[2])
    assert not left, left
    T = {}
    for (w, h), l in tpl.items():                                                     # empty button: usual colour of each column (dithered in twos)
        l = set(l); a = bytearray(collections.Counter(p[i] for p in l).most_common(1)[0][0] for i in range(w * h)); end = h - (3 if h == 17 else 3)
        for x in range(3, w - 3):
            for par in (0, 1):
                v = collections.Counter(p[y * w + x] for p in l for y in range(2, end + 1) if y % 2 == par and p[y * w + x] not in (6, 15)).most_common(1)[0][0]
                for y in range(2, end + 1):
                    if y % 2 == par: a[y * w + x] = v
        T[w, h] = bytes(a)
    return out, T


def mask(text, w, styles=ST, least=.72):
    """(picture of the text, height of its capitals): the largest style that fits; the smallest one may be squeezed"""
    s = next((s for s in styles if engpic.width(text, s) <= w), styles[-1]); f = engpic.font(s); n = int(engpic.width(text, s)) + 1
    m = Image.new('L', (n, 24)); ImageDraw.Draw(m).text((0, 16), text, font=f, fill=255, anchor='ls'); bad = []
    if n > w:
        if w / n < least: bad = ['too wide: %s (%d in %d)' % (text, n, w)]
        m = m.resize((w, 24), Image.LANCZOS)
    c = -f.getbbox('H', anchor='ls')[1]; return m, c, bad


def stamp(g, m, x, base, clip, ink, shadow, clear=False, soft=0):
    """ink with a shadow one pixel down and right; clear = on a see-through ground"""
    q = m.load(); x0, y0, x1, y1 = clip
    for on, dx, v in ((shadow, 1, shadow), (True, 0, ink)):
        if not on: continue
        for r in range(m.height):
            for c in range(m.width):
                a = q[c, r]; X, Y = x + c + dx, base - 16 + r + dx
                if not (x0 <= X < x1 and y0 <= Y < y1): continue
                if clear and not g[X, Y] and a < (60 if soft else 90): continue
                if a < 28: continue
                b = g[X, Y] or (14 if shadow else soft or v); g[X, Y] = max(1, min(15, round(b + (v - b) * min(1, a * 1.15 / 255))))


def ground(g, x0, y0, x1, y1, W, H):
    """paint the text away: every row takes the colours of a row without text (every second row is dithered the same way)"""
    C = [r for r in range(y0, y1) if all(abs(g[x, r] - g[x - 1, r]) < 3 for x in range(x0 + 1, x1)) and 0 not in [g[x, r] for x in range(x0, x1)]
         and sum(abs(g[x, r] - g[x - 1, r]) == 2 for x in range(x0 + 1, x1)) < 3]
    if not C:                                                                         # no clean row: the usual colour of each column, smoothed
        col = [sorted(g[x, r] for r in range(y0, y1))[(y1 - y0) // 2] for x in range(x0, x1)]
        col = [sorted(col[max(0, i - 6):i + 7])[len(col[max(0, i - 6):i + 7]) // 2] for i in range(len(col))]
        for r in range(y0, y1):
            for x in range(x0, x1): g[x, r] = col[x - x0]
        return
    rows = {r: [g[x, r] for x in range(x0, x1)] for r in C}
    for r in range(y0, y1):
        s = min(C, key=lambda c: ((c - r) % 2, abs(c - r)))
        for x in range(x0, x1): g[x, r] = rows[s][min(x1 - x0 - 1, x - x0 + (s - r) % 2)]


def metal(text, w, h):
    """slanted metal letters: light band in the middle, a thick grey side to the lower right, like NEW GAME"""
    s = h
    while True:
        f = ImageFont.truetype('C:/Windows/Fonts/georgiaz.ttf', s); b = f.getbbox(text, anchor='ls')
        if b[2] - min(0, b[0]) <= w - 6 and b[3] - b[1] <= h - 4 or s < 9: break
        s -= 1
    base = 2 - b[1] + max(0, (h - 4 - (b[3] - b[1])) // 2); m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((1 - min(0, b[0]), base), text, font=f, fill=255, anchor='ls'); q = m.load()
    im = Image.new('L', (w, h)); g = im.load(); top, bot = base + b[1], base + b[3]
    for d, v in ((5, 13), (4, 10), (3, 9), (2, 8), (1, 12)):
        for y in range(d, h):
            for x in range(d, w):
                if q[x - d, y - d] > 110: g[x, y] = v
    for y in range(h):
        t = (y - top) / max(1, bot - top); v = 6 - 4 * t / .38 if t < .38 else 3 + 4 * (t - .38) / .62
        for x in range(w):
            a = q[x, y] / 255
            if a > .3: o = g[x, y] or 14; g[x, y] = max(1, round(o + (v - o) * a))
    return im.tobytes()


def draw(it, jobs):
    global UI, TPL
    w, h, px = it.pix(); im = Image.frombytes('L', (w, h), px); g = im.load(); bad = []; full = (0, 0, w, h)
    for kind, text in jobs:
        kind, _, arg = kind.partition(':'); A = [int(x) for x in arg.split(',')] if arg else []
        if kind == 'blank': im = Image.new('L', (w, h), collections.Counter(px).most_common(1)[0][0]); g = im.load()
        elif kind == 'pix':
            im = Image.new('L', (w, h)); g = im.load(); x0 = 0
            for ch in text:
                for y, r in enumerate(PIX[ch].split('|')):
                    for x, c in enumerate(r):
                        if c == '#': g[x0 + x, y] = 3
                x0 += len(PIX[ch].split('|')[0]) + 1
        elif kind == 'btn':
            im = Image.frombytes('L', (w, h), TPL[w, h]); g = im.load(); m, c, b = mask(text, w - 6, ('tiny', 'mini')); bad += b
            stamp(g, m, (w - m.width) // 2, (h - 1 + c + 1) // 2, (2, 2, w - 2, h - 2), 6, 15)
        elif kind in ('lab', 'labr'):                                                     # labr = at the right edge
            n = collections.Counter(v for v in px if v); ink = A[0] if A else min((v for v in n if n[v] > .12 * sum(n.values())), default=1); sh = 14 if n[14] + n[13] + n[12] + n[15] > .12 * sum(n.values()) and ink < 9 else 0
            if len(A) > 1: sh = A[1]
            im = Image.new('L', (w, h)); g = im.load(); m, c, b = mask(text, w - (1 if sh else 0), ('mini',) if h < 11 else ('tiny', 'mini') if h < 13 else ('small', 'tiny', 'mini')); bad += b
            stamp(g, m, w - m.width if kind == 'labr' else 0, min(h - 2, (h + c) // 2), full, ink, sh, True, 9 if ink == 1 and not sh else 0)
        elif kind == 'grad':
            x0, y0, x1, y1, ink, sh = A; side = text[0] if text[0] in '<>' else ''; text = text.lstrip('<>'); ground(g, x0, y0, x1, y1, w, h); m, c, b = mask(text, x1 - x0 - 2, ('tiny', 'mini')); bad += b
            x = 160 - m.width if text == 'Thin' else 0 if text == 'king' else x0 + (x1 - x0 - m.width) // 2 if x1 - x0 > 30 or sh == 0 else x0 + 1
            if side: x = x0 if side == '<' else x1 - m.width
            stamp(g, m, x, y0 + (y1 - y0 + c) // 2, (x0, y0, x1, y1), ink, sh)
        elif kind == 'line':
            bg = collections.Counter(px).most_common(1)[0][0]; ink = 7 if bg == 15 else 1; im = Image.new('L', (w, h), bg); g = im.load(); m, c, b = mask(text, w - 1, ('small', 'tiny', 'mini')); bad += b
            stamp(g, m, 0, (h + c) // 2, full, ink, 0, bg == 0)
        elif kind in ('box', 'warn', 'icon', 'title'):
            if kind == 'title': im = Image.new('L', (max(w, min(232, int(engpic.width(text, 'small')) + 5) // 4 * 4), h)); w = im.width; g = im.load()
            x0, x1, y0, y1 = 0, w, 0, h; paper = 0
            if kind == 'box':
                paper = 12
                if g[0, h // 2] == 12: y0, y1 = A or (0, h)
                else:
                    paper = g[9, h - 22]; R = [r for r in range(18, h) if all(g[x, r] == paper for x in (8, 9, 10))]; y0, y1 = R[0], R[-1] + 1; x0 = x1 = 8
                    while x1 < w and g[x1, y0] == paper: x1 += 1
            if kind == 'icon': x0 = A[0]
            for r in range(y0, y1):
                for x in range(x0, x1): g[x, r] = paper
            wide = x1 - x0 - (6 if kind == 'box' else 2)
            for s, p in (('small', 14), ('small', 13), ('tiny', 12), ('mini', 11)):
                L = engpic.wrap(text, wide, s)
                if len(L) * p <= y1 - y0 and all(engpic.width(l, s) <= wide for l in L) and (len(L) == text.count('|') + 1 or kind == 'box' or s == 'mini'): break
            else: bad.append('text too long: ' + text)
            c = -engpic.font(s).getbbox('H', anchor='ls')[1]; y = y0 + (y1 - y0 - len(L) * p) // 2 + (p + c) // 2
            big = max(engpic.width(l, s) for l in L); x = x0 if kind in ('icon', 'title') else x0 + (x1 - x0 - big) // 2 if kind == 'warn' or g[0, h // 2] == 12 and paper == 12 else x0 + 5
            for i, l in enumerate(L):
                m = Image.new('L', (int(engpic.width(l, s)) + 2, 24)); ImageDraw.Draw(m).text((0, 16), l, font=engpic.font(s), fill=255, anchor='ls')
                stamp(g, m, int(x), y + i * p, (0, y0, w, y1), 1, 0, paper == 0, 15 if paper == 0 else 0)
        elif kind == 'text':                                                              # a field of one colour with lines of text; - at the start = hanging point
            x0, y0, x1, y1 = A; paper = g[x0, y0]
            for r in range(y0, y1):
                for x in range(x0, x1): g[x, r] = paper
            for s, p in (('dialog', 18), ('dialog', 16), ('small', 15), ('small', 14), ('tiny', 12), ('mini', 11)):
                L = [('' if i == 0 or q[:1] != '-' else '  ') + l for q in text.split('|') for i, l in enumerate(engpic.wrap(q, x1 - x0 - 10, s) if q else [''])]
                if len(L) * p <= y1 - y0: break
            else: bad.append('text too long: ' + text)
            for i, l in enumerate(L):
                m = Image.new('L', (int(engpic.width(l, s)) + 2, 24)); ImageDraw.Draw(m).text((0, 16), l, font=engpic.font(s), fill=255, anchor='ls')
                stamp(g, m, x0 + 5, y0 + 13 + i * p, (x0, y0, x1, y1), 1, 0)
        elif kind == 'pad':                                                               # button legend of the battle's area map: three words with their own colour ramps
            G = [[g[x, r] for x in range(w)] for r in (0, 1)]
            for r in range(h):
                for x in range(41, 86): g[x, r] = G[r % 2][x]
            for t, top, R in zip(text.split('|'), (3, 16, 29), (((7, 1), (9, 9), (10, 8)), ((5, 1), (8, 13), (10, 12)), ((5, 1), (7, 2), (10, 3)))):
                m, c, b = mask(t, 43, ('tiny', 'mini')); bad += b; M = m.load(); base = 16
                for y in range(m.height):
                    for x in range(m.width):
                        r = y - base + 10
                        if M[x, y] > 105 and 0 <= r + top < h: g[42 + x, top + r] = next((v for e, v in R if r < e), R[-1][1])
        elif kind == 'metal': im = Image.frombytes('L', (w, h), metal(text, w, h)); g = im.load()
        else: raise ValueError(kind)
    it.set(w, h, im.tobytes()); return bad


UI, TPL = load()
