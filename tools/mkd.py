"""The game's MKD data container (ZZZZZZZ0.MKD, ZZZZZZZ1.MKD ...).  NOTES.md "MKD container".

ZZZZZZZ0.MKD starts with 12-byte records {u16 first id, u16 last id, u32 disc sector of that MKD, u32 offset of its table},
ended by one with first id 0xFFFF (its u32 = the sector after the last MKD). Each table: one {u16 sector, u16 bytes used in
the last sector} per file + one closing {total sectors, 0?}. File 0 = the index itself.
  python -X utf8 -I tools/mkd.py info  DISCDIR
  python -X utf8 -I tools/mkd.py unpack DISCDIR OUTDIR      (files as NNNN.bin)
"""
import os, struct, sys


class MKD:
    def __init__(self, d):
        self.dir = d
        self.vol = []
        self.files = {}          # id -> (volume, sector, size)
        n = 0
        while os.path.exists(os.path.join(d, 'ZZZZZZZ%d.MKD' % n)):
            self.vol.append(open(os.path.join(d, 'ZZZZZZZ%d.MKD' % n), 'rb').read())
            n += 1
        b = self.vol[0]
        self.ranges, p = [], 0
        while True:
            a, z, lba, off = struct.unpack_from('<HHII', b, p)
            if a == 0xFFFF:
                self.endlba = lba
                self.endlba = struct.unpack_from('<I', b, p + 4)[0]
                break
            self.ranges.append((a, z, lba, off))
            p += 12
        for v, (a, z, lba, off) in enumerate(self.ranges):
            for i in range(a, z + 1):
                s, last = struct.unpack_from('<HH', b, off + 4 * (i - a))
                e = struct.unpack_from('<H', b, off + 4 * (i - a) + 4)[0]
                self.files[i] = (v, s, (e - s - 1) * 2048 + last if e > s else 0)

    def get(self, i):
        v, s, n = self.files[i]
        return self.vol[v][s * 2048:s * 2048 + n]


if __name__ == '__main__':
    m = MKD(sys.argv[2])
    if sys.argv[1] == 'info':
        print('ranges', m.ranges, 'end', m.endlba, 'files', len(m.files))
        for v, (a, z, lba, off) in enumerate(m.ranges):
            print('closing', struct.unpack_from('<HH', m.vol[0], off + 4 * (z + 1 - a)), 'sectors in file', len(m.vol[v]) / 2048)
    else:
        os.makedirs(sys.argv[3], exist_ok=True)
        for i in m.files:
            open(os.path.join(sys.argv[3], '%04d.bin' % i), 'wb').write(m.get(i))
