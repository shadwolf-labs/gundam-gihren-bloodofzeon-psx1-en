"""Unpack every file of a disc's MKD: python -X utf8 -I tools/unpackall.py N   -> work/uN/NNNN.bin"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkd, paths, sd0
k = int(sys.argv[1]); m = mkd.MKD(paths.DISCDIRS[k]); o = os.path.join(paths.ROOT, 'work', 'u%d' % k)
os.makedirs(o, exist_ok=True)
for i in list(m.files)[1:]:
    open(os.path.join(o, '%04d.bin' % i), 'wb').write(sd0.unpack(m.get(i)))
