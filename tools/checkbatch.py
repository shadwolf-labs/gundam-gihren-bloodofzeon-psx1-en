"""python -X utf8 tools/checkbatch.py NAME : is script/out/NAME.tsv complete and within the rules?"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = sys.argv[1]; bad = 0
I = [l.rstrip('\n').split('\t') for l in open(R + '/script/batches/%s.tsv' % n, encoding='utf-8')]
O = {}
for i, l in enumerate(open(R + '/script/out/%s.tsv' % n, encoding='utf-8-sig')):
    p = l.rstrip('\n').split('\t')
    if len(p) != 2 or not p[1].strip(): print('line', i + 1, 'is not "key TAB English":', l[:60]); bad += 1; continue
    O[p[0]] = p[1]
for k in set(O) - {x[0] for x in I}: print('unknown key', k); bad += 1
ans = {}
for key, kind, who, place, mx, ja in I:
    if key not in O: print('missing', key, ja[:30]); bad += 1; continue
    e = O[key]; x = re.sub(r"[A-Za-z0-9 .,!?'\"\-:;()/&%+|]", '', e)
    if x: print(key, 'forbidden characters', x, ':', e[:60]); bad += 1
    if mx != '-' and len(e) > int(mx): print(key, 'too long', len(e), 'of', mx, ':', e); bad += 1
    if kind == 'talk' and len(e) > 60 + 3.6 * len(ja): print(key, 'very long for its Japanese', len(e), len(ja)); bad += 1
    if kind == 'answer':
        if e in ans.get(place, ()): print(key, 'same answer twice in', place, e); bad += 1
        ans.setdefault(place, []).append(e)
print(n, len(O), 'of', len(I), 'lines;', bad, 'problems')
