"""Decode every picture that is text on the 16x16 grid -> script/ja.tsv (one row per different picture):
key (first 10 of md5) TAB where (disc:file@offset, all places) TAB WxH TAB text (| = line).  python -X utf8 tools/dumpscript.py"""
import collections, os, pickle, sys
sys.path[:0] = ['work', 'tools']
from glyphtable import full, tidy
import txview
T = full()
pl, info = collections.OrderedDict(), {}
for k in (1, 2, 3):
    for r in pickle.load(open('work/tx%d.pkl' % k, 'rb')):
        if round(r[5]) != 4 or r[3] % 16 or r[4] % 16 or r[3] < 32: continue
        if r[6] in info and info[r[6]] is None: continue
        if r[6] not in info:
            im = txview.tx(k, r); L, n, m = [], 0, 0
            for y in range(0, r[4], 16):
                s = ''
                for x in range(r[3] // 16):
                    t = im.crop((x * 16, y, x * 16 + 16, y + 16)).tobytes()
                    if not any(t): s += '　'
                    else: n += 1; c = T.get(t); m += c is None; s += c or '□'
                L.append(s.rstrip('　'))
            info[r[6]] = None if not n or m > n * .12 else (r[3], r[4], tidy('|'.join(L).rstrip('|')), m)
            if info[r[6]] is None: continue
        pl.setdefault(r[6], []).append('%d:%d@%x' % (k, r[0], r[1]))
os.makedirs('script', exist_ok=True)
with open('script/ja.tsv', 'w', encoding='utf-8', newline='\n') as f:
    for h, p in pl.items():
        w, H, s, m = info[h]; f.write('%s\t%s\t%dx%d\t%s\n' % (h[:10], ' '.join(p), w, H, s))
c = collections.Counter(); n = collections.Counter()
for h, p in pl.items():
    w, H, s, m = info[h]; g = ('dialog' if w == 240 else 'name' if H == 16 else 'article') + ' disc ' + ''.join(sorted({x[0] for x in p})); c[g] += 1; n[g] += len(s.replace('|', '').replace('　', ''))
print(len(pl), 'different texts,', sum(n.values()), 'characters, unknown letters', sum(info[h][3] for h in pl))
for g in sorted(c): print('  ', g, c[g], n[g])
