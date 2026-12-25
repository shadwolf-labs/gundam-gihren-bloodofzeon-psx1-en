"""The four phase cards: a packed block (SD0) inside program file 3 (disc 2: 130). Big Japanese title -> English; the small English line, which would
then say the same twice, goes away. The block must stay within its old packed size.   make(k, get) -> {file: new bytes}"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container, sd0, pages
from PIL import Image, ImageDraw, ImageFont
FILE = {1: 3, 2: 130}
TITLE = {0xe0: 'Strategy Phase', 0x8e0: 'Action Phase', 0x13ac: 'Attack Phase', 0x1df0: 'Enemy Phase'}
SMALL = (0x2754, 0x2a3c, 0x2c8c, 0x2f1c)


def make(k, get):
    if k not in FILE: return {}
    b = bytearray(get(FILE[k])); a = b.index(b'SD0\0'); n, = struct.unpack_from('<I', b, a + 4); F = container.File(sd0.unpack(bytes(b[a:a + n])))
    done = 0
    for it in F.items:
        w, h, px = it.pix()
        if it.place in SMALL: it.set(w, h, bytes(w * h)); done += 1
        if it.place not in TITLE: continue
        t = TITLE[it.place]; s = 28
        while (f := ImageFont.truetype(pages.CARDFONT, s)).getlength(t) > w - 6: s -= 1
        c = -f.getbbox('H', anchor='ls')[1]; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); x = (w - f.getlength(t)) / 2; d.text((x, (h + c) // 2 - 1), t, font=f, fill=255, anchor='ls'); q = im.tobytes()
        g = Image.new('L', (w, h)); ImageDraw.Draw(g).text((x, (h + c) // 2 - 1), t, font=f, fill=255, anchor='ls', stroke_width=1, stroke_fill=255); e = g.tobytes()
        it.set(w, h, bytes(max(1, 13 - p * 12 // 255) if p > 30 else 14 if r > 120 else 0 for p, r in zip(q, e))); done += 1
    assert done == 8
    p = sd0.pack(F.pack())
    if len(p) > n: raise SystemExit('phase cards: %d bytes too many' % (len(p) - n))
    b[a:a + n] = p.ljust(n, b'\0'); return {FILE[k]: bytes(b)}


if __name__ == '__main__':
    o = make(1, lambda f: open('work/u1/%04d.bin' % f, 'rb').read())[3]; a = o.index(b'SD0\0'); F = container.File(sd0.unpack(o[a:])); s = Image.new('L', (512, 80), 60)
    for i, it in enumerate(F.items[:4]):
        w, h, p = it.pix(); s.paste(Image.frombytes('L', (w, h), bytes(0 if v == 0 else 270 - v * 16 for v in p)), (i % 2 * 256, i // 2 * 40))
    s.resize((1024, 160)).save('captures/zz.png'); print(len(o))
