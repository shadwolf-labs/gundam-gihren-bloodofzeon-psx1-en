"""Texts tools/dumpscript.py misses (pictures cut in two, odd heights) -> script/ja2.tsv; the other undecoded 4-bit pictures -> work/rest.pkl"""
import collections, hashlib, os, pickle, sys
sys.path[:0] = ['work', 'tools']
import container
from concurrent.futures import ProcessPoolExecutor
KNOWN = {}
for l in open('script/ja.tsv', encoding='utf-8'):
    for p in l.split('\t')[1].split(): KNOWN[p] = 1


def scan(a):
    k, f = a; b = open('work/u%d/%04d.bin' % (k, f), 'rb').read(); out = []
    if b[:3] not in (b'MRG', b'PTN', b'TX\0', b'CMP'): return out
    for i, it in enumerate(container.File(b).items):
        p = '%d:%d@%x' % (k, f, it.place)
        if p in KNOWN: continue
        w, h, px = it.pix(); out.append((p, w, h, hashlib.md5(px + bytes([w & 255, h & 255])).hexdigest()[:10], px))
    return out


if __name__ == '__main__':
    from glyphtable import full, tidy
    T = full(); pl, pic = collections.OrderedDict(), {}
    jobs = [(k, int(f[:4])) for k in (1, 2, 3) for f in sorted(os.listdir('work/u%d' % k))]
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(scan, jobs, chunksize=40):
            for p, w, h, m, px in r: pl.setdefault(m, []).append(p); pic[m] = (w, h, px)
    rest, n = [], 0
    with open('script/ja2.tsv', 'w', encoding='utf-8', newline='\n') as o:
        for m, (w, h, px) in pic.items():
            L, a, bad = [], 0, 0
            if h % 16 == 0:
                for y in range(0, h, 16):
                    s = ''
                    for x in range(0, w // 16 * 16, 16):
                        c = bytes(px[(y + j) * w + x + i] * 17 for j in range(16) for i in range(16))
                        if not any(c): s += '　'
                        else: a += 1; q = T.get(c); bad += q is None; s += q or '□'
                    L.append(s.rstrip('　'))
            if a > 1 and bad <= a * .12: o.write('%s\t%s\t%dx%d\t%s\n' % (m, ' '.join(pl[m]), w, h, tidy('|'.join(L).rstrip('|')))); n += 1
            elif any(px): rest.append((m, pl[m], w, h, px))
    pickle.dump(rest, open('work/rest.pkl', 'wb')); print(n, 'more texts,', len(rest), 'other pictures')
    print(collections.Counter((r[2], r[3]) for r in rest).most_common(40))
