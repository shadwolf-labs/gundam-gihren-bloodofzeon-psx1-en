"""Kouryaku Shireisho disc: the Gundam Puzzle's text pages (files 1831-1849, tile maps) and the three stamps of the quiz (file 11).
make(f, F) -> remarks, or None if the file is not one of these"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container, engpic, pages, ptnset
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
STAGE = {1: ('Destroy the Gundam!', "Attacked by Zakus, White Base leaves Side 7. But out in space, a Zaku team led by Char lies in wait.", "Avoid Char's Zaku and destroy the Zakus!"),
         2: ('Entering the Atmosphere', "White Base dares to enter the atmosphere on its way to Jaburo, and Char's Zaku team attacks once more.", 'Guide the Gundam to White Base!'),
         3: ('Fly! Gundam', "Forced far off course by Char's attack, White Base is set upon by Zeon ground forces led by Garma.", "Destroy Garma's ground forces!"),
         4: ("Ramba Ral's Attack", "With Amuro gone, White Base has lost much of its fighting strength. As if waiting for this worst of moments, Ramba Ral's team begins its attack.", "Destroy Ramba Ral's team and guide the Gundam to White Base!"),
         5: ('Pursuit! Triple Dom', "Ordered by General Revil, White Base heads for Odessa. The Black Tri-Stars, Zeon's team of aces, close in on it.", 'Destroy the Black Tri-Stars and guide the Gundam to White Base!'),
         6: ('Fall at Jaburo!', "White Base has reached Jaburo, but the enemy has followed it. Zeon begins an all-out attack on Jaburo.", "Destroy the enemies that entered Jaburo, except Char's Z'Gok!"),
         7: ('The Battle of Solomon', "White Base sets out for space again and joins the battle of Solomon. In the fighting, the giant mobile armor Big Zam appears at Solomon.", "Slip through the enemy's fierce attack and destroy the Big Zam!"),
         8: ('Cosmic Glow', "A ghost has appeared at Solomon. The rumor badly hurts the Federation's morale. Worried, the military orders White Base to get rid of the ghost.", "Avoid Char's Gelgoog and destroy the Elmeth!"),
         9: ('Escape', "The final battleground, A Baoa Qu. In a gruesome fight that washes blood with blood, the boys begin their last battle, to protect the place they must return to and friends who can never be replaced.", "Defeat Char's Zeong and reach A Baoa Qu!")}
RULES = [('Goal', 'Connect the lines to steer the Gundam, achieve the goal set for each stage, and clear all 9 stages.'),
         ('Rules', 'The game ends if the supply line from the starting point is cut, or if the Gundam leaves the line. It also ends if you touch an enemy with more endurance than the Gundam.'),
         ('Controls', 'Directional buttons: move the cursor|L1 button: turn the surrounding lines left|R1 button: turn the surrounding lines right'), ('Secret', 'Press [L1+R2+START] at the title!')]
MAPS = {}


def cell(m): w, h = struct.unpack_from('<2H', m, 8); return w, h, struct.unpack_from('<%dH' % (w * h), m, 12)


def tone(im, mask, ink, box=(0, 0)):
    """white letters of a mask -> colour numbers, full colour = ink, edges darker"""
    g, q = im.load(), mask.load()
    for y in range(mask.height):
        for x in range(mask.width):
            if q[x, y] > 40: g[x + box[0], y + box[1]] = max(1, min(15, round(ink + (13 - ink) * (1 - q[x, y] / 255))))


def text(im, x, y, t, style, ink):
    m = Image.new('L', im.size); ImageDraw.Draw(m).text((x, y), t, font=engpic.font(style), fill=255, anchor='ls'); tone(im, m, ink)


def page(old, n):
    im = Image.new('L', old.size); bad = []
    if n:
        t, story, goal = STAGE[n]; im.paste(old.crop((0, 0, 320, 30)), (0, 0)); s = 30                                         # STAGE n stays
        while True:
            f = ImageFont.truetype(pages.CARDFONT, s)
            if f.getlength(t) <= 284: break
            s -= 1
        m = Image.new('L', im.size); ImageDraw.Draw(m).text((160, 59), t, font=f, fill=255, anchor='ms'); tone(im, m, 1)
        g = old.load(); ink = lambda a, b: min(g[x, y] for y in range(a, b) for x in range(320) if g[x, y]); L = engpic.wrap(story, 276, 'dialog'); st = 'dialog'
        if len(L) > 5: st = 'small'; L = engpic.wrap(story, 276, st)
        if len(L) > 5: bad.append('stage %d: story too long' % n)
        for i, l in enumerate(L): text(im, 24, 88 + 17 * i, l, st, ink(76, 150))
        y = 177 if len(L) < 6 else 185; text(im, 24, y, 'Clear condition', 'dialog', ink(168, 186))
        for i, l in enumerate(engpic.wrap(goal, 276, 'dialog')): text(im, 24, y + 18 + 18 * i, l, 'dialog', ink(187, 210))
    else:
        y = 27; g = old.load(); rows = [(12, 62), (72, 137), (147, 196), (204, 224)]
        for (a, b), (h, t) in zip(rows, RULES):
            ink = min(g[x, r] for r in range(a, b) for x in range(320) if g[x, r]); text(im, 18, y, h, 'small', ink); L = engpic.wrap(t, 232, 'small')
            for l in L: text(im, 72, y, l, 'small', ink); y += 14
            y += 8
        if y > 232: bad.append('rules too long')
    return im, bad


def puzzle(f, root):
    P = [p.pack() for p in root.parts]; ms = [i for i, p in enumerate(P) if p[:4] == b'MP16'][-1]
    tx = [i for i, p in enumerate(root.parts) if isinstance(p, container.Tx)][-1]; n = 0 if f == 1849 else (f - 1831) % 9 + 1; rows = struct.unpack_from('<2H', P[tx], 8)[1] // 16
    old = pages.old(P[ms], root.parts[tx].pic()); im, bad = page(old, n); m, t, c = pages.tilemap(im)
    w, h, px = container.tx(t)
    if c > rows * 16: bad.append('page %d: %d tiles, room for %d' % (n, c, rows * 16))
    if h < rows * 16: t = container.mktx(256, rows * 16, px + bytes(128 * (rows * 16 - h)))
    root.parts[ms] = container.Raw(m, 0); root.parts[tx] = container.Raw(t, 0); return bad


def stamps(F):
    """steel plates with red letters: the plate behind the letters is taken from the plate's own clean columns, the colours from its own palette"""
    p = next(p for p in F.root.parts if isinstance(p, container.Ptn) and len(p.set.subs) == 3); st = p.set; pal = [c[:3] for c in container.palettes(st)[0][0]]; near = {}
    def idx(c):
        c = tuple(max(0, min(255, int(v))) for v in c)
        if c not in near: near[c] = min(range(1, len(pal)), key=lambda j: sum((a - b) ** 2 for a, b in zip(pal[j], c)))
        return near[c]
    for i, (t, x0, s) in enumerate((('Correct!', 78, 34), ('Wrong!', 66, 36), ('Time Up!', 66, 32))):
        b = st.pixels(i, 0)[0]; w, h = struct.unpack_from('<2H', b, 8); d = bytearray(b[12:12 + w * h]); rgb = lambda x, y: pal[d[y * w + x]]
        a, z = x0, 191
        A = np.array([[rgb(x, y) for x in range(w)] for y in range(h)], float); y0, y1 = 10, h - 10; B = A.copy()
        for k in range(3): B[:, :, k] = np.array(Image.fromarray(A[:, :, k].astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), float)
        B[y0 - 1] = (A[y0 - 1] + A[y0 - 2]) / 2; box = B[y0:y1, a:z]; box[:] = B[[y0 - 1, y1]][:, a:z].mean(0)
        for _ in range(3000): B[y0:y1, a:z] = (B[y0 - 1:y1 - 1, a:z] + B[y0 + 1:y1 + 1, a:z] + B[y0:y1, a - 1:z - 1] + B[y0:y1, a + 1:z + 1]) / 4
        rnd = np.random.RandomState(i).normal(0, 3, (h, w)); new = {(x, y): list(B[y, x] + rnd[y, x]) for y in range(y0, y1) for x in range(a, z)}
        while True:
            f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', s)
            if f.getlength(t) <= z - a - 6: break
            s -= 1
        m = Image.new('L', (w, h)); x = a + (z - a - f.getlength(t)) / 2; ImageDraw.Draw(m).text((x, h // 2 + f.getbbox('H', anchor='ls')[1] / -2), t, font=f, fill=255, anchor='ls'); q = m.load(); G = lambda x, y: q[x, y] / 255 if 0 <= x < w and 0 <= y < h else 0
        for (x, y), c in new.items():
            for v, k in (((225, 225, 228), max(G(x - 1, y - 1), G(x - 2, y - 2))), ((60, 58, 58), max(G(x + 1, y + 1), G(x + 2, y + 2))), ((197, 38, 42), G(x, y))): c = [o + (n - o) * k for o, n in zip(c, v)]
            d[y * w + x] = idx(c)
        o = b[:12] + bytes(d) + b[12 + w * h:]; st.subs[i][0] = ptnset.cmp0_pack(o) if st.subs[i][0][:4] == b'CMP0' else o
    p.dirty = True


def make(f, F):
    if 1831 <= f <= 1849: return puzzle(f, F.root)
    if f == 11: stamps(F)                                                               # the other pictures of file 11 go the usual way
    return None


if __name__ == '__main__':
    s = Image.new('L', (1300, 740), 70); L = [1849] + list(range(1831, 1840))
    for k, f in enumerate(L):
        F = container.File(open('work/u3/%04d.bin' % f, 'rb').read()); print(f, puzzle(f, F.root)); P = [p.pack() for p in F.root.parts]; m = [p for p in P if p[:4] == b'MP16'][-1]; t = [p for p in P if p[:4] == b'TX\0\0'][-1]
        im = pages.old(m, t); s.paste(im.point([0] + [270 - v * 16 for v in range(1, 16)] + [0] * 240), (k % 4 * 324, k // 4 * 244))
    s.save('captures/zz.png'); F = container.File(open('work/u3/0011.bin', 'rb').read()); stamps(F); G = container.File(F.pack()); q = [p for p in G.root.parts if isinstance(p, container.Ptn) and len(p.set.subs) == 3][0].set
    P = [c[:3] for c in container.palettes(q)[0][0]]; o = Image.new('RGB', (208, 260))
    for i in range(3): b = q.pixels(i, 0)[0]; im = Image.new('RGB', (204, 82)); im.putdata([P[v] for v in b[12:12 + 204 * 82]]); o.paste(im, (0, 86 * i))
    o.resize((624, 780)).save('captures/zy.png')
