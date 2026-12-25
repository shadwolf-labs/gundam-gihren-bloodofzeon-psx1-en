"""Draw English text as one of the game's 4-bit text pictures (0 = empty, 1 = full ink ... 15 = faintest)."""
import os
from PIL import Image, ImageDraw, ImageFont
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
CFG = {'dialog': ('CabinCondensed-Bold.ttf', 15), 'small': ('CabinCondensed-Bold.ttf', 14), 'tiny': ('CabinCondensed-Bold.ttf', 12), 'mini': ('CabinCondensed-Bold.ttf', 11)}
_f = {}


def font(style):
    if style not in _f:
        n, s = CFG[style]; _f[style] = ImageFont.truetype(os.path.join(FD, n), s)
    return _f[style]


def width(s, style='dialog'):
    return font(style).getlength(s)


def wrap(text, w, style='dialog'):
    """'|' = forced new line"""
    out = []
    for part in text.split('|'):
        cur = ''
        for word in part.split():
            t = (cur + ' ' + word).strip()
            if cur and width(t, style) > w: out.append(cur); cur = word
            else: cur = t
        out.append(cur)
    return out


def draw(text, w, h, style='dialog', pitch=16, center=False):
    """-> (pixel bytes 4-bit, picture for checking, problems)"""
    f = font(style); lines = wrap(text, w - 1, style); bad = []
    if len(lines) * pitch > h: bad.append('%d lines, room for %d' % (len(lines), h // pitch))
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); asc = f.getmetrics()[0]
    for i, l in enumerate(lines[:h // pitch]):
        if width(l, style) > w: bad.append('too wide: ' + l)
        x = (w - width(l, style)) // 2 if center else 0
        if '{' in l:                                 # {x}: go on at x (the game prints a number in the gap)
            import re
            a = re.split(r'\{(\d+)\}', l); d.text((0, i * pitch + pitch - 4), a[0], font=f, fill=255, anchor='ls')
            for j in range(1, len(a), 2): d.text((int(a[j]), i * pitch + pitch - 4), a[j + 1], font=f, fill=255, anchor='ls')
            continue
        d.text((x, i * pitch + pitch - 4), l, font=f, fill=255, anchor='ls')
    px = im.tobytes(); q = [0 if p < 12 else max(1, 16 - round(p * 15 / 255)) for p in px]
    return bytes(q[i] | q[i + 1] << 4 for i in range(0, len(q), 2)), im, bad
