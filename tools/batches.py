"""Cut script/ja.tsv into translation batches (script/batches/*.tsv)."""
import collections, os, pickle, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
import sys; sys.path.insert(0, 'tools'); import names
spk = pickle.load(open('script/ocr/spk.pkl', 'rb')); who = {}
for l in open('script/speakers.txt', encoding='utf-8'):
    a, n = l.strip().split(' ', 1); a = a.split('-')
    for i in range(int(a[0]), int(a[-1]) + 1): who[i] = n
T = [l.rstrip('\n').split('\t') for l in open('script/ja.tsv', encoding='utf-8')]
first = {}
for x in T:                                    # the encyclopedia's character n is file 3780 + n of disc 1
    p = x[1].split()[0]; f = int(p.split(':')[1].split('@')[0])
    for q in x[1].split():
        d, f = q.split('@')[0].split(':'); f = int(f)
        if d == '1' and 3780 <= f < 3935 and x[2].endswith('x16') and names.norm(x[3]) in names.D and x[3] not in ('機動戦士ガンダム',): first.setdefault(f, []).append(names.D[names.norm(x[3])])
sec, people = None, set()
for l in open('script/names_src.txt', encoding='utf-8'):
    if l[0] == '[': sec = l.strip()
    elif sec == '[people]':
        for p in l.strip().split(';'): people.add(p.split('=')[1])
for f, n in first.items():
    n = [a for a in n if a in people]
    if n: who[f - 3780] = n[0]
out = collections.defaultdict(list)
for x in T:
    key, places, size, ja = x; w, h = map(int, size.split('x')); ps = places.split(); d, f = ps[0].split('@')[0].split(':'); f = int(f)
    small = h == 16 and not size.startswith('240')
    s = next((spk[p] for p in ps if p in spk), None); name = who.get(s, '' if s is None else 'speaker %d' % s)
    if s is not None: kind, mx = 'talk', 0
    elif d == '3': kind, mx = ('answer', min(38, 44)) if h == 16 else ('question', h // 16 * 40)
    elif small:
        if names.lookup(ja): continue
        kind, mx = 'name', w // 6
    else: kind, mx = 'article', int(w / 6.0) * (h // 14)
    o = int(ps[0].split('@')[1], 16)
    g = 'quiz' if d == '3' else 'article' if kind != 'talk' else 'battle' if s < 155 else 'story' + d
    out[g].append(((s if g == 'battle' else 0, f, o), '\t'.join([key, kind, name, '%s:%d' % (d, f), str(mx or '-'), ja]), len(ja)))
N = {'quiz': 2, 'article': 3, 'battle': 2, 'story1': 3, 'story2': 1}
for g, v in out.items():
    v.sort(); tot = sum(a[2] for a in v); n = N[g]; acc = 0; parts = [[] for _ in range(n)]
    for k, l, c in v: parts[min(n - 1, acc * n // tot)].append(l); acc += c
    for i, p in enumerate(parts):
        fn = 'script/batches/%s_%d.tsv' % (g, i + 1); open(fn, 'w', encoding='utf-8', newline='\n').write('\n'.join(p) + '\n'); print(fn, len(p), 'lines', sum(len(a.split('\t')[5]) for a in p), 'characters')
