"""Build a test disc: a NEW copy of an original data track with some MKD files replaced. Originals are only read.
  build(k, {file id: new unpacked bytes}, 'NAME')  -> test_NAME/ (.bin + .cue)

A new file stays at its old sector if it fits; otherwise the files after it move up and fall back to their old sectors as soon
as there is room again. Unchanged files keep their packed bytes exactly. Only changed sectors are written (EDC/ECC right)."""
import time, hashlib, os, pickle, re, shutil, struct, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkd, paths, savenames, sd0
import ctypes, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _D = os.path.join(ROOT, 'work', 'sector.dll')
if not os.path.exists(_D): subprocess.run(['gcc', '-O2', '-shared', '-o', _D, os.path.join(ROOT, 'tools', 'sector.c')], check=True)
_fix = ctypes.CDLL(_D).fix


def fix_form1(r): _fix((ctypes.c_char * 2352).from_buffer(r), 1)


SECTOR = 2352


def packall(new, orig):
    """packed files; results are kept in work/packed.pkl (checksums of the original and the plain new file -> packed), so a rebuild only packs what changed.
    The original's packed pieces are kept wherever the contents are the same (sd0.repack): the release patch must not carry the game's own data"""
    p = os.path.join(ROOT, 'work', 'packed.pkl'); old = {}
    try: old = pickle.load(open(p, 'rb'))
    except Exception: pass
    key = {i: hashlib.sha1(orig(i)).digest() + hashlib.sha1(d).digest() for i, d in new.items()}; todo = {key[i]: (orig(i), d) for i, d in new.items() if key[i] not in old}
    with ThreadPoolExecutor(6) as ex: old.update(zip(todo, ex.map(lambda q: sd0.repack(*q), todo.values())))
    if todo:
        t = '%s.%d' % (p, os.getpid()); pickle.dump({h: old[h] for h in list(old)[-20000:]}, open(t, 'wb'))
        for i in range(50):                              # another build may be reading the cache just now
            try: os.replace(t, p); break
            except PermissionError: time.sleep(.2)
        else: os.remove(t)
    return {i: old[key[i]] for i in new}


def layout(k, new):
    """-> [new contents of each MKD], log"""
    m = mkd.MKD(paths.DISCDIRS[k]); out = [bytearray(v) for v in m.vol]; log = []
    packed = packall(new, m.get)
    index = bytearray(m.get(0))
    for v, (a, z, lba, off) in enumerate(m.ranges):
        pos = moved = 0
        buf = bytearray(len(m.vol[v]))
        for i in range(a, z + 1):
            old = m.files[i][1]
            data = packed.get(i) if i in packed else m.get(i)
            n = (len(data) + 2047) // 2048
            s = max(pos, old); moved += s != old
            end = s + n
            if end * 2048 > len(buf): raise SystemExit('MKD %d is full at file %d' % (v, i))
            nxt = m.files[i + 1][1] if i < z else len(buf) // 2048
            if i in packed or s != old:
                buf[s * 2048:end * 2048] = data.ljust(n * 2048, b'\0')
            else: buf[s * 2048:end * 2048] = m.vol[v][s * 2048:end * 2048]
            struct.pack_into('<HH', index, off + 4 * (i - a), s, len(data) - (n - 1) * 2048)
            if i in packed or s != old: log.append((i, old, s, n))
            pos = end
        out[v] = buf
    # the game takes a file's sector count from the next file's start: gaps are not allowed to change the size
    for v, (a, z, lba, off) in enumerate(m.ranges):
        for i in range(a, z + 1):
            s, last = struct.unpack_from('<HH', index, off + 4 * (i - a)); e, = struct.unpack_from('<H', index, off + 4 * (i - a) + 4)
            if i in packed:
                n = (len(packed[i]) + 2047) // 2048
                if e - s != n: struct.pack_into('<H', index, off + 4 * (i - a) + 2, 2048)     # gap behind it: count whole sectors
    out[0][:len(index)] = index
    return m, out, log


def build(k, new, name, log=print):
    m, out, moved = layout(k, new)
    d = os.path.join(paths.ROOT, 'test_' + name); os.makedirs(d, exist_ok=True)
    src = paths.BINS[k]; dst = os.path.join(d, 'GZ_%s.bin' % name); shutil.copyfile(src, dst); os.chmod(dst, 0o644)
    n = 0
    with open(dst, 'r+b') as f:
        for v, (a, z, lba, off) in enumerate(m.ranges):
            for s in range(len(out[v]) // 2048):
                q = out[v][s * 2048:s * 2048 + 2048]
                if q != m.vol[v][s * 2048:s * 2048 + 2048]:
                    f.seek((lba + s) * SECTOR); r = bytearray(f.read(SECTOR)); r[24:2072] = q; fix_form1(r)
                    f.seek((lba + s) * SECTOR); f.write(r); n += 1
        name_, exe = savenames.make(k); old = open(os.path.join(paths.DISCDIRS[k], name_), 'rb').read(); assert len(exe) == len(old)      # the main program (save names)
        f.seek(16 * SECTOR); r = f.read(SECTOR)[24:]; root, = struct.unpack_from('<I', r, 158); f.seek(root * SECTOR); r = f.read(SECTOR)[24:2072]; a = r.index(name_.encode()) - 33; lba, = struct.unpack_from('<I', r, a + 2)
        for s in range(-(-len(exe) // 2048)):
            q = exe[s * 2048:s * 2048 + 2048]; o = old[s * 2048:s * 2048 + 2048]
            if q == o: continue
            f.seek((lba + s) * SECTOR); r = bytearray(f.read(SECTOR)); assert r[24:24 + len(o)] == o; r[24:24 + len(q)] = q; fix_form1(r)
            f.seek((lba + s) * SECTOR); f.write(r); n += 1
    cue = open(paths.CUES[k], encoding='utf-8').read()
    cue = re.sub(r'FILE "([^"]*)"', lambda x: 'FILE "%s"' % (os.path.basename(dst) if 'Track 2)' not in x[1] else os.path.join(paths.ROOT, x[1])), cue)
    p = os.path.join(d, 'GZ_%s.cue' % name); open(p, 'w', encoding='utf-8').write(cue)
    open(os.path.join(d, 'index.bin'), 'wb').write(out[0][:len(m.get(0))])
    log('%s: %d files changed, %d moved, %d sectors written' % (p, len(new), sum(o != s for _, o, s, _ in moved), n))
    return p


if __name__ == '__main__':          # build_disc.py K NAME: disc K from work/new_K.pkl (tools/insert.py) -> test_NAME/
    import sys
    build(int(sys.argv[1]), pickle.load(open(os.path.join(ROOT, 'work', 'new_%s.pkl' % sys.argv[1]), 'rb')), sys.argv[2])
