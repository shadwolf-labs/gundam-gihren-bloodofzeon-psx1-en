"""Rank marks: two sprites side by side (12 pixels apart), chosen by a table of pairs in two program files; the twelve sprites
(65-76 of the big sheet in 275/276/277) become whole words with their own width, texture place and offset."""
from PIL import Image
import struct, uilabels
OLD = [(65, 66), (67, 68), (70, 69), (69, 68), (71, 74), (72, 74), (73, 74), (71, 75), (72, 75), (73, 75), (71, 76), (72, 76), (73, 76)]
PVT, NONE, CPL, M, SGT, TWO, ONE, LT, CPT, MAJ, COL, GEN = range(65, 77)
NEW = [(PVT, NONE), (CPL, NONE), (SGT, NONE), (SGT, M), (TWO, LT), (ONE, LT), (CPT, NONE), (MAJ, NONE), (LT, COL), (COL, NONE), (M, GEN), (LT, GEN), (GEN, NONE)]
#        sprite: text, width, screen offset, free texture place (None = where the old one was)
DRAW = {PVT: ('Pvt', 16, 0, (100, 214)), CPL: ('Cpl', 16, 0, (76, 226)), SGT: ('Sgt', 16, 0, (100, 228)), CPT: ('Cpt', 16, 0, (152, 228)), COL: ('Col', 16, 0, (208, 232)),
        GEN: ('Gen', 20, 0, (232, 232)), MAJ: ('Maj', 12, 0, None), M: ('M', 12, 3, None), TWO: ('2', 12, 6, None), ONE: ('1', 12, 8, None), LT: ('Lt', 12, 0, None), NONE: ('', 12, 0, None)}


def table(b):
    """b: bytearray of a program file; -> True if the table was there"""
    f = lambda t: bytes(x for p in t for x in p); i = b.find(f(OLD))
    if i < 0: return False
    b[i:i + 26] = f(NEW); return True


def sheet(items):
    n = 0
    for it in items:
        if not it.frames or it.refs[0][0] not in DRAW or it.pix()[:2] != (12, 12) or len(it.owner.set.subs) != 117: continue
        t, w, dx, at = DRAW[it.refs[0][0]]; im = Image.new('L', (w, 12)); g = im.load()
        if t: m, c, bad = uilabels.mask(t, w, ('mini',)); uilabels.stamp(g, m, 0, 10, (0, 0, w, 12), 1, 0, True, 9)
        f = it.frames[0][0]; it.set(w, 12, im.tobytes(), *(at or (None, None))); struct.pack_into('<h', it.owner.set.head, f + 4, dx); n += 1
    return n
