"""English into the unpacked files of disc k.  python -X utf8 tools/insert.py K [first last]  -> work/new_K.pkl {file: new bytes}, prints problems
Sources: script/ja.tsv + ja2.tsv (keys), script/out/*.tsv, names_src.txt, long_src.txt, titles.txt, ui.tsv"""
import collections, glob, os, pickle, re, struct, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path[:0] = ['tools', 'work']
import container, credit, disc3, pages, quiz, ranks, uilabels, dialog, engpic, names
from PIL import Image, ImageDraw


def pairs(fn):
    for l in open(fn, encoding='utf-8'):
        if l[0] != '#':
            for p in re.split(r';(?=\d+[:=])', l.rstrip('\n')):
                if '=' in p: yield p.split('=', 1)


J, KEY = {}, {}
for fn in ('script/ja.tsv', 'script/ja2.tsv'):
    for l in open(fn, encoding='utf-8'):
        k, pl, sz, t = l.rstrip('\n').split('\t')
        for p in pl.split(): KEY[p] = k; J[p] = t
EN = {}
for fn in sorted(glob.glob('script/out/*.tsv')):
    for l in open(fn, encoding='utf-8-sig'):
        a = l.rstrip('\n').split('\t')
        if len(a) == 2: EN[a[0]] = a[1]
for a, e in pairs('script/long_src.txt'): EN[KEY[a]] = e
TITLE = {int(a): e for a, e in pairs('script/titles.txt')}


def english(p):
    if p not in KEY: return None
    return EN.get(KEY[p]) or names.lookup(J[p])


def unitname(n):                                   # name of machine n (encyclopedia file 3935 + n), with (A) (B) (C) for the armaments
    def nm(i):
        for p in ('1:%d@' % (3935 + i),):
            for q in FIRST.get(3935 + i, []):
                if english(q): return english(q)
    e = nm(n)
    if e and ': ' in e and not e.startswith('Hyaku'):
        b = e.split(': ')[0]; g = [i for i in range(n - 3, n + 4) if (nm(i) or '').split(': ')[0] == b and ': ' in (nm(i) or '')]
        return '%s (%s)' % (b, 'ABCDE'[g.index(n)])
    return e


FIRST = collections.defaultdict(list)
for p in KEY:
    if p[0] == '1': FIRST[int(p[2:].split('@')[0])].append(p)
for v in FIRST.values(): v.sort(key=lambda p: int(p.split('@')[1], 16))


def fit(text, w, styles):
    for s in styles:
        if engpic.width(text, s) <= w: return s
    return None


def plate(it, text, styles, clean, x0, x1, base, light):
    """redraw a plate in real colours: clean(im) removes the Japanese, then the text centered between x0 and x1"""
    w, h, px = it.pix(); P, ix = container.palettes(it.owner.set); p = [c[:3] for c in P[ix[it.refs[0][0]]]]
    im = Image.new('RGB', (w, h)); im.putdata([p[v] for v in px]); clean(im)
    s = fit(text, x1 - x0, styles); bad = [] if s else ['plate too narrow: ' + text]; s = s or styles[-1]
    x = x0 + (x1 - x0 - engpic.width(text, s)) // 2
    lum = sorted(set(p[1:] if len(p) > 1 else p), key=sum); hi, lo = lum[-1], lum[0]
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((x, base), text, font=engpic.font(s), fill=255, anchor='ls')
    if light:
        sh = Image.new('L', (w, h)); sh.paste(m, (1, 1)); im.paste(lo, (0, 0, w, h), sh); im.paste(hi, (0, 0, w, h), m)
    else: im.paste(lo, (0, 0, w, h), m)
    old = list(px); new = im.tobytes(); cache = {}; out = bytearray(w * h)
    solid = [i for i, c in enumerate(p) if i or P[ix[it.refs[0][0]]][0][3]]
    for i in range(w * h):
        c = new[3 * i:3 * i + 3]
        if tuple(c) == p[px[i]]: out[i] = px[i]; continue
        if c not in cache: cache[c] = min(solid, key=lambda j: sum((a - b) ** 2 for a, b in zip(p[j], c)))
        out[i] = cache[c]
    it.set(w, h, bytes(out)); return bad


def columns(y, a, b, xa, xb):                      # every column gets the colour of its row y (the plates are shaded from left to right)
    def f(im):
        for x in range(xa, min(xb, im.width)):
            for r in range(a, b): im.putpixel((x, r), im.getpixel((x, y)))
    return f


def text_item(it, e, p):
    w, h, old = it.pix(); bad = []
    if e[0] in '^~':                               # ^ = the last 16 rows (LEVEL ...) stay; ~ = text only below row 64 (a small picture stands above)
        a, z = (0, h - 16) if e[0] == '^' else (64, h)
        for s, pitch in (('small', 14), ('tiny', 13), ('tiny', 12), ('mini', 11), ('mini', 10)):
            px, _, bad = engpic.draw(e[1:], w - 4, z - a, s, pitch)
            if not bad: break
        px = container.to8(px); px = b''.join(bytes(4) + px[r * (w - 4):(r + 1) * (w - 4)] for r in range(z - a)); it.set(w, h, old[:a * w] + px + old[z * w:]); return bad
    if h > 60 and w in (144, 148):                 # descriptions beside a panel's edge (disc 3): 4 dots of margin
        for s, pitch in (('dialog', 16), ('small', 15), ('small', 14), ('tiny', 13), ('tiny', 12), ('mini', 11), ('mini', 10)):
            px, _, bad = engpic.draw(e, w - 4, h, s, pitch)
            if not bad: break
        px = container.to8(px); it.set(w, h, b''.join(bytes(4) + px[r * (w - 4):(r + 1) * (w - 4)] for r in range(h))); return bad
    if h == 16:
        s = 'dialog'; need = max([engpic.width(e.split('}')[-1], s) + (int(re.findall(r'\{(\d+)\}', e)[-1]) if '{' in e else 0)]) + 2
        if len(it.refs or [0]) == 1 and need > w and it.frames:
            w = min(248, -(-int(need) // 16) * 16)
        if need > w: s = fit(e, w - 1, ('small', 'tiny')) or 'tiny'
        px, _, bad = engpic.draw(e, w, 16, s)
        if len(engpic.wrap(e, w - 1, s)) > 1: bad.append('one line of %d is not enough: %s' % (w, e))
    else:
        for s, pitch in (('dialog', 16), ('small', 16), ('small', 14), ('tiny', 13), ('tiny', 12)):
            px, _, bad = engpic.draw(e, w, h, s, pitch)
            if not bad: break
    it.set(w, h, container.to8(px)); return bad


def relayout(st, items):
    """encyclopedia pages: the big picture stays at 0,0; the 16 high name strips are packed below it"""
    big = [f for fr in st.set.frames() for f in fr if f[2] != 16]; H = max(f[2] for f in big) if big else 0; W = max(f[1] for f in big) if big else 0
    fr = [(it, sum(f[1] for f in it.frames)) for it in items]; bad = []
    rows = [[H + 16 * k, 256] for k in range(4)]; side = [16 * k for k in range(H // 16)]
    for it, w in sorted(fr, key=lambda a: -a[1]):
        ws = [q[0] for q in it.pics()]; pos = []
        for a in ws:
            if a <= 256 - W and side and len(ws) == 1: pos.append((W, side.pop(0))); continue
            r = next((r for r in rows if r[1] >= a), None); pos.append((256 - r[1], r[0])); r[1] -= a
        if max(q[1] for q in pos) + 16 > 208: bad.append('page is full')
        for f, (u, v) in zip(it.frames, pos): struct.pack_into('<2B', st.set.head, f[0] + 2, u, v)
    return bad


SHORT = {"Gelgoog Initial Prod. (Ramba Ral's)": "Gelgoog Init. (Ramba Ral's)", "High Mob. Gelgoog (S. Matsunaga's)": "HM Gelgoog (S. Matsunaga's)",
         "High Mob. Gelgoog (Black Tri-Stars)": "HM Gelgoog (Black Tri-Stars)", 'Cyber Newtype 001 (Leila Raymond)': 'Cyber Newtype 001'}   # for the narrow plates
PLATE = {496: 'Zero Murasame', 549: 'Gabriel Garcia'}


def fid(k, f):
    """the same picture's file number on disc 1 (disc 2 = +127)"""
    return f if k == 1 else f - 127


def dofile(a):
    k, f = a; b = open('work/u%d/%04d.bin' % (k, f), 'rb').read(); log = []; miss = 0; n = 0
    if b[:3] not in (b'MRG', b'PTN', b'TX\0', b'CMP'): return f, None, log, 0, 0
    F = container.File(b)

    def talk(m):                                    # dialogue bundles
        nonlocal n, miss
        for i, q in enumerate(m.parts):
            if not isinstance(q, container.Mrg): continue
            if len(q.parts) == 6 and isinstance(q.parts[1], container.Tx) and len(q.parts[0].pack()) == 12:
                p = '%d:%d@%x' % (k, f, q.parts[1].o); e = english(p)
                if e is None: miss += 1; log.append((p, 'no English', J.get(p, '?')[:30])); continue
                raw, bad, grew, nl = dialog.make(q.pack(), e); n += 1; m.parts[i] = container.Raw(raw, 0); log.extend((p, x, e) for x in bad)
            else: talk(q)
    root = F.root
    if isinstance(root, container.Mrg):
        w = container.Raw(b'', 0); w.parts = [root]; talk(w); root = w.parts[0]; F.root = root
        talk(root) if isinstance(root, container.Mrg) else None
    f1 = fid(k, f); sets = {}
    pg = pages.make(k, f, F.root) if isinstance(F.root, container.Mrg) else None
    if pg is not None: return f, F.root.pack(), [(x.split(' ')[0], x) for x in pg], n + 1, miss
    if k < 3 and f1 in PANEL:
        n += 1; log.extend(('%d:%d' % (k, f), x) for x in panel(F.items, PANEL[f1])); return f, F.root.pack(), log, n, miss
    if k < 3 and f1 in (275, 276, 277): n += ranks.sheet(F.items)
    if k == 3 and f == 1781: import logo; assert credit.draw3(F) and logo.draw(F.root, 3); n += 1
    if k < 3 and f1 == 1752: import logo; assert credit.draw(F.items) and logo.draw(F.root, k); n += 1
    if k == 3 and isinstance(F.root, container.Mrg):
        d3 = disc3.make(f, F)
        if d3 is not None: return f, F.root.pack(), [('3:%d' % f, x) for x in d3], n + 1, miss
    if k == 3 and quiz.is_quiz(F.root):
        def en(it): p = '3:%d@%x' % (f, it.place); return EXTRA.get(it.pix()) or english(p)
        n, bad = quiz.make(F, en); return f, F.root.pack(), [('3:%d' % f, x) for x in bad], n, sum('English' in x for x in bad)
    for it in F.items:
        if isinstance(it.owner, container.Tx) and root is not F.root: continue
        p = '%d:%d@%x' % (k, f, it.place); px = it.pix(); w, h, _ = px; bad = []
        if px in EXTRA: log.extend((p, x) for x in text_item(it, EXTRA[px], p)); n += 1; continue
        if px in uilabels.UI: log.extend((p, x) for x in uilabels.draw(it, uilabels.UI[px])); n += 1; continue
        if p in KEY:
            if isinstance(it.owner, container.Tx) and any(isinstance(x, container.Raw) for x in ()): continue
            if w == 240 and p in DLG: continue
            e = english(p)
            if e is None: miss += 1; log.append((p, 'no English', J[p][:30])); continue
            bad = text_item(it, e, p); n += 1
            if h == 16 and it.frames and k < 3 and 3780 <= f1 < 4228: sets.setdefault(id(it.owner), (it.owner, []))[1].append(it)
        elif k < 3 and (w, h) == (132, 21) and f1 in TITLE: bad = plate(it, TITLE[f1], ('dialog', 'small', 'tiny', 'mini'), columns(2, 3, 18, 2, 130), 3, 128, 15, False); n += 1
        elif k < 3 and (w, h) == (180, 13) and 599 <= f1 < 893:
            e = unitname(f1 - 599); e = SHORT.get(e, e); bad = plate(it, e, ('tiny', 'mini'), columns(1, 2, 11, 24, 155), 24, 156, 10, True) if e else ['no machine name']; n += 1
        elif k < 3 and (w, h) == (104, 13) and 443 <= f1 < 598:
            e = PLATE.get(f1) or next((english(q) for q in FIRST[3780 + f1 - 443] if english(q) in PEOPLE), None); e = SHORT.get(e, e)
            bad = plate(it, e, ('tiny', 'mini'), columns(1, 2, 11, 2, 101), 2, 101, 10, True) if e else ['no name']; n += 1
        log.extend((p, x) for x in bad)
    for o, l in sets.values(): log.extend(('%d:%d' % (k, f), x) for x in relayout(o, l))
    r = F.root.pack()
    return f, (r if r != b else None), log, n, miss


EXTRA = {}                                       # lines the reader did not know: found by their picture
for l in open('script/extra.txt', encoding='utf-8'):
    if l[0] != '#':
        a, e = l.rstrip('\n').split('|', 1); d_, a = a.split(':') if ':' in a else ('1', a); f, o = a.split('@'); F_ = container.File(open('work/u%s/%04d.bin' % (d_, int(f)), 'rb').read())
        EXTRA[next(i for i in F_.items if i.place == int(o, 16)).pix()] = e
PANEL = {}
for l in open('script/panels.txt', encoding='utf-8'):
    if l[0] != '#': a, e = l.rstrip('\n').split('=', 1); PANEL[int(a)] = e


def ink(g, W, H, x, y, text, style, paper, full=1):
    """write text (baseline y) over the paper colour: colour 1 = full ink"""
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x, y), text, font=engpic.font(style), fill=255, anchor='ls'); q = m.load()
    x1 = min(W, int(x + engpic.width(text, style)) + 3)
    for r in range(max(0, y - 13), min(H, y + 5)):
        for c in range(max(0, int(x) - 1), x1):
            if q[c, r] > 14: g[c, r] = max(full, round(paper - (paper - full) * q[c, r] / 255))


def panel(items, spec):
    """help / plan panel: a 240 wide picture and 36 wide strips to its right; colour c = paper, 1 = ink, d = the result box"""
    st = items[0].owner; its = [i for i in items if i.owner is st]; W = 276; h = its[0].pics()[0][1]; at = []; y = 0
    big = bytearray(W * h)
    for n, it in enumerate(its):
        w, b, px = it.pix(); x0, y0 = (0, 0) if n == 0 else (240, y); y += b if n else 0; at.append((it, x0, y0, w, b))
        for r in range(b): big[(y0 + r) * W + x0:(y0 + r) * W + x0 + w] = px[r * w:r * w + w]
    im = Image.frombytes('L', (W, h), bytes(big)); g = im.load(); assert y == h, (y, h)
    T = next(r for r in range(h) if g[130, r] and g[60, r]) - 4                       # top of the frame (some panels start lower)
    rows = [r for r in range(T + 29, h) if g[7, r] == 12 and g[262, r] == 12]; t0, t1 = rows[0], rows[-1]
    x1 = 229                                                                          # right edge of the title field
    if g[229, T + 13] not in (1, 2, 3): return ['panel frame is different: T %d, %s' % (T, [g[x, T + 13] for x in range(224, 236)])]
    full = g[229, T + 13]
    for r in range(T + 12, T + 26):
        for x in range(43, x1): g[x, r] = 12
    box = any(g[12, r] == 13 for r in range(t0 + 1, t1))
    for r in range(t0, t1 + 1):
        for x in range(8, 262): g[x, r] = 12
    title, rest = spec.split('#', 1); body, _, res = rest.partition('##'); body, _, adv = body.partition('#'); res = res.split('/') if res else []; bad = []
    s = fit(title, x1 - 47, ('dialog', 'small', 'tiny')) or 'tiny'
    ink(g, W, h, 43 + (x1 - 43 - engpic.width(title, s)) // 2, T + 23, title, s, 12, full)
    for s, p in (('small', 14), ('small', 13), ('tiny', 12)):
        L = [(l, 0) for l in engpic.wrap(body, 248, s)]
        if adv: L += [(l, 4) for l in engpic.wrap('Advice: ' + adv, 248, s)]
        need = len(L) * p + (4 if adv else 0) + (len(res) * p + 9 if res else 0)
        if need <= t1 - t0 + 1: break
    else: bad.append('panel text too long: %s (%d of %d)' % (title, need, t1 - t0 + 1))
    y = t0 + max(0, min(4, t1 - t0 + 1 - need))
    for l, gap in L: ink(g, W, h, 12, y + gap + p - 3, l, s, 12, full); y += p
    y += 4 if adv else 0
    if res:
        y = max(y + 4, t1 - len(res) * p - 8) if t1 - len(res) * p - 8 > y + 4 else y + 3
        for r in range(y, min(t1 + 1, y + len(res) * p + 5)):
            for x in range(12, 260): g[x, r] = 13
        for l in res: ink(g, W, h, 17, y + p - 1, ('- ' + l) if not l.startswith(('our ', 'can ')) else '  ' + l, s, 13, full); y += p
    out = im.tobytes()
    for it, x0, y0, w, b in at: it.set(w, b, b''.join(out[(y0 + r) * W + x0:(y0 + r) * W + x0 + w] for r in range(b)))
    return bad


PEOPLE, sec = {'Cyber Newtype 001 (Leila Raymond)'}, None
for l in open('script/names_src.txt', encoding='utf-8'):
    if l[0] == '[': sec = l.strip()
    elif sec == '[people]': PEOPLE |= {p.split('=')[1] for p in l.strip().split(';') if '=' in p}
DLG = set(pickle.load(open('script/ocr/spk.pkl', 'rb')))
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    k = int(sys.argv[1]); a, z = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 9999)
    fs = [int(f[:4]) for f in sorted(os.listdir('work/u%d' % k)) if a <= int(f[:4]) <= z]
    new, log, n, miss = {}, [], 0, 0
    with ProcessPoolExecutor(8) as ex:
        for f, r, l, c, m in ex.map(dofile, [(k, f) for f in fs], chunksize=25):
            n += c; miss += m; log += l
            if r is not None: new[f] = r
    if len(sys.argv) < 4:
        import smallnames
        o, r = smallnames.make(k, lambda f: new[f] if f in new else open('work/u%d/%04d.bin' % (k, f), 'rb').read()); new.update(o); log += r
        import moviesubs, phases, wipe
        new.update(phases.make(k, lambda f: open('work/u%d/%04d.bin' % (k, f), 'rb').read()))
        new.update(moviesubs.make(k, lambda f: new[f] if f in new else open('work/u%d/%04d.bin' % (k, f), 'rb').read()))
        new.update(wipe.make(k, lambda f: new[f] if f in new else open('work/u%d/%04d.bin' % (k, f), 'rb').read()))
    pickle.dump(new, open('work/new_%d.pkl' % k, 'wb'))
    open('work/insert_%d.log' % k, 'w', encoding='utf-8').write('\n'.join(map(str, log)))
    c = collections.Counter(re.split(r'[:\d]', str(x[1]))[0] for x in log)
    print('disc', k, len(new), 'files changed,', n, 'texts in,', miss, 'without English yet; remarks:', dict(c))
