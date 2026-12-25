"""Dialogue files: inner MRG = {id, TX letter strip 240 wide, palette, line list, lip-sync, voice}.
The letters are 16x16 cells in reading order, 15 per row; line list = {u8 lines, u8 cells per line ..., pad to 4}."""
import struct
import engpic
CELLS = 18                       # longest line of the original script: 18 cells = 288 pixels


def mrg(b, o=0):
    """bundle -> list of parts; every part has its length in the u32 in front of it, parts are padded to 4"""
    n = struct.unpack_from('<I', b, o + 8)[0]
    return [b[o + x:o + x + struct.unpack_from('<I', b, o + x - 4)[0]] for x in struct.unpack_from('<%dI' % n, b, o + 12)]


def mkmrg(parts):
    o, off, body = 12 + 4 * len(parts), [], b''
    for p in parts:
        off.append(o + 4); q = struct.pack('<I', len(p)) + p; q += bytes(-len(q) % 4); body += q; o += len(q)
    return b'MRG\0' + struct.pack('<II', o, len(parts)) + struct.pack('<%dI' % len(off), *off) + body


def isdlg(p):
    return p[:4] == b'MRG\0' and struct.unpack_from('<I', p, 8)[0] == 6


def lines(sec):
    return list(sec[1:1 + sec[0]])


def make(p, text):
    """inner MRG + English -> (new inner MRG, problems)"""
    s = mrg(p); assert s[1][:4] == b'TX\0\0'
    W = CELLS * 16
    ls = engpic.wrap(text, W - 1); cells, lens, bad = [], [], []
    for l in ls:
        px, im, e = engpic.draw(l, W, 16); bad += e
        n = max(1, -(-int(engpic.width(l) + 1) // 16)); lens.append(min(n, CELLS))
        rows = [px[y * W // 2:(y + 1) * W // 2] for y in range(16)]
        for c in range(lens[-1]): cells.append([r[c * 8:c * 8 + 8] for r in rows])
    oldh = struct.unpack_from('<H', s[1], 10)[0]
    h = max(oldh, -(-len(cells) // 15) * 16)
    img = bytearray(120 * h)
    for i, c in enumerate(cells):
        x, y = i % 15 * 8, i // 15 * 16
        for k in range(16): img[(y + k) * 120 + x:(y + k) * 120 + x + 8] = c[k]
    s[1] = b'TX\0\0' + struct.pack('<IHH', 12 + len(img), 240, h) + bytes(img)
    d = bytes([len(lens)]) + bytes(lens)
    s[3] = d
    return mkmrg(s), bad, h > oldh, len(lens)
