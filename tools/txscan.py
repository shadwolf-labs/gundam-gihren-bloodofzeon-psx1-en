"""Index all pictures (TX blocks, plain or CMP0-packed) in work/uN: python -X utf8 tools/txscan.py N -> work/txN.pkl
rows: (file, offset, packed?, w, h, bpp, md5, palette offset or -1)"""
import hashlib, os, pickle, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work'))
from ptn import cmp0
from concurrent.futures import ProcessPoolExecutor


def scan(p):
    b = open(p, 'rb').read(); f = int(os.path.basename(p)[:4]); out = []
    k = 0
    while True:
        a, c = b.find(b'TX\0\0', k), b.find(b'CMP0', k)
        if a < 0 and c < 0: break
        if c >= 0 and (a < 0 or c < a):
            try: d, e = cmp0(b, c)
            except Exception: k = c + 4; continue
            o, packed = c, 1
        else:
            n = struct.unpack_from('<I', b, a + 4)[0]; d, e, o, packed = b[a:a + n], a + max(n, 4), a, 0
        k = e
        if d[:4] != b'TX\0\0' or len(d) < 12: k = o + 4; continue
        w, h = struct.unpack_from('<HH', d, 8)
        if not w * h: continue
        bpp = (len(d) - 12) * 8 / (w * h)
        pl = b.find(b'PL\0\0', e)
        out.append((f, o, packed, w, h, bpp, hashlib.md5(d).hexdigest(), pl))
    return out


if __name__ == '__main__':
    d = 'work/u' + sys.argv[1]
    with ProcessPoolExecutor(8) as ex:
        r = [x for y in ex.map(scan, [d + '/' + f for f in sorted(os.listdir(d))], chunksize=40) for x in y]
    pickle.dump(r, open('work/tx%s.pkl' % sys.argv[1], 'wb'))
    import collections
    print(len(r), 'pictures', len({x[6] for x in r}), 'different', collections.Counter(round(x[5]) for x in r))
    fs = collections.defaultdict(list)
    for x in r: fs[x[0]].append((x[3], x[4], round(x[5])))
    prev = None; run = []
    for f in sorted(fs):          # summary of consecutive files with the same first sizes
        key = (len(fs[f]) if len(fs[f]) < 4 else 4, fs[f][0])
        if key != prev:
            if run: print('%d-%d' % (run[0], run[-1]), prev)
            run = []; prev = key
        run.append(f)
    print('%d-%d' % (run[0], run[-1]), prev)
