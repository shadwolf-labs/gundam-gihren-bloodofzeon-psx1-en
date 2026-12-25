"""Quiz questions of the Kouryaku Shireisho disc (files 12-1179 and 1505-1567): question picture 240 wide + up to four answers.
The game shows the question letter by letter in cells of 16 x 16 dots: the cells stand one after another in the picture (15 to a row),
the last part of the file says how many cells each line has: [lines, cells of line 1, cells of line 2 ...] (at most 4 lines, 60 cells).
make(F, english) : english(item) -> text or None; returns (texts put in, remarks)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container, engpic
MAXANSWER = 224


def is_quiz(root):
    p = root.parts if isinstance(root, container.Mrg) else []; k = ''.join(type(x).__name__[0] for x in p)
    return k in ('TTTTTRR', 'PTRR', 'TTTTRR') and len(p[-1].pack()) >= 2 and 1 <= p[-1].pack()[0] <= 4


def make(F, english):
    root = F.root; tail = root.parts[-1]; z = tail.pack(); n0 = z[0]; most = max(z[1:1 + n0]); lim = 10 if most <= 11 and n0 <= 3 else 16; bad = []; n = 0
    q = next(i for i in F.items if i.pix()[0] == 240 and not i.frames)
    e = english(q)
    if e is None: bad.append('no English')
    else:
        e = e.replace('|', ' ')
        for s in ('dialog', 'small', 'tiny', 'mini'):
            L = engpic.wrap(e, lim * 16 - 2, s); C = [min(lim, -(-int(engpic.width(l, s) + 2) // 16)) for l in L]
            if len(L) <= 4 and sum(C) <= 60: break
        else: bad.append('question too long: ' + e)
        L, C = L[:4], C[:4]; rows = max(q.pix()[1] // 16, -(-sum(C) // 15)); px = bytearray(240 * 16 * rows); at = 0
        for l, c in zip(L, C):
            a, _, b = engpic.draw(l, c * 16, 16, s); a = container.to8(a); bad += b
            for i in range(c):
                x, y = (at + i) % 15 * 16, (at + i) // 15 * 16
                for r in range(16): px[(y + r) * 240 + x:(y + r) * 240 + x + 16] = a[r * c * 16 + i * 16:r * c * 16 + i * 16 + 16]
            at += c
        q.set(240, 16 * rows, bytes(px)); n += 1
        t = bytes([len(L)] + C); t += bytes(-len(t) % 4); root.parts[-1] = container.Raw(t, 0)
    for it in F.items:
        if it is q or it.frames or it.pix()[1] != 16: continue
        e = english(it)
        if e is None: bad.append('answer without English'); continue
        w = it.pix()[0]
        for s in ('dialog', 'small', 'tiny'):
            need = int(engpic.width(e, s)) + 2
            if need <= MAXANSWER: break
        else: bad.append('answer too long: ' + e)
        w = max(w, min(MAXANSWER, -(-need // 16) * 16)); a, _, b = engpic.draw(e, w, 16, s); it.set(w, 16, container.to8(a)); bad += b; n += 1
    return n, bad
