r"""Movie subtitles: English laid over the picture by the movie player (disc 1 file 2, disc 2 file 129, disc 3 its own), movies untouched.
  python -X utf8 tools/moviesubs.py [K]     sizes and checks;   make(k, get) -> {file: new bytes}
The player is Sony's sample STR player at 0x80062000 (NOTES.md "Movies"). Our code, letters and texts stand behind it in the same
file, up to LIMIT: that memory only holds the start-up program, which the game loads again after a movie.
Hooks:  jal CdSearchFile (movie start, a1 = name)   -> MSTART: finds this movie's list
        lw v0, 8(a0)     (number of the next picture) -> FRAMEHOOK: text changes -> draw it into the block not in use
        jal LoadImage    (a 16-pixel strip is ready)  -> SLICEHOOK: puts the letters into the strip before it is sent
The picture number comes from the disc, so a slow drive cannot shift the English. Block: 320 x 32 dots, 2 bits a dot (0 see-through,
1 black edge, 2 grey, 3 white): one word = one strip. Texts: script/movies.txt, 15 pictures a second."""
import collections, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble
from PIL import Image, ImageDraw, ImageFont
FILE = {1: 2, 2: 129, 3: 4}
BASE, LIMIT = 0x80062000, 0x8006AC00
H, ROWS, MAXW = 16, 32, 292
TOP = 180                                     # row of the picture where the block starts (the picture is shown from line 8)
FONT = (os.path.join(paths.ROOT, 'tools', 'fonts', 'CabinCondensed-Bold.ttf'), 17)
LW_NAME, FPS = 0, 15

ASM = r"""
MSTART:                     # a1 = name of the movie
    la t0, TABLE
MS_L:
    lw t1, 0(t0)
    lw t2, 4(t0)
    beq t1, zero, MS_F
    move t3, zero
    bne t1, a1, MS_L
    addiu t0, t0, 8
    move t3, t2
MS_F:
    la t0, LISTP
    sw t3, 0(t0)
    sw zero, 4(t0)          # SHOWN
    sw zero, 8(t0)          # CUR
    sw zero, 12(t0)         # LATCH
    j CDSEARCH
    nop

FRAMEHOOK:                  # a0 = header of the next picture; must give back v0 = its number, keep a0 a1 v1
    lw v0, 8(a0)
    la t0, LISTP
    lw t1, 0(t0)
    move t3, zero
    beq t1, zero, FH_F
    nop
FH_L:
    lhu t4, 0(t1)
    lhu t5, 2(t1)
    nop
    beq t5, zero, FH_F
    sltu t6, v0, t4
    bne t6, zero, FH_F      # sorted by time: not begun yet
    sltu t6, v0, t5
    beq t6, zero, FH_L
    addiu t1, t1, 8
    lw t3, -4(t1)
    nop
FH_F:
    lw t4, 4(t0)
    nop
    bne t4, t3, FH_NEW
    nop
    jr ra
    nop
FH_NEW:
    sw t3, 4(t0)
    bne t3, zero, FH_DRAW
    nop
    jr ra
    sw zero, 8(t0)
FH_DRAW:
    addiu sp, sp, -40
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    sw v0, 28(sp)
    sw v1, 32(sp)
    lw t4, 16(t0)           # LAST block used
    la a0, BLOCKA
    bne t4, a0, FH_S
    nop
    la a0, BLOCKB
FH_S:
    sw a0, 16(t0)
    jal EXPAND
    move a1, t3
    lw a0, 16(t0)
    la a1, TEXTBUF
    jal RENDER
    nop
    la t0, LISTP
    lw t1, 16(t0)
    lw ra, 16(sp)
    sw t1, 8(t0)            # CUR
    lw a0, 20(sp)
    lw a1, 24(sp)
    lw v0, 28(sp)
    lw v1, 32(sp)
    jr ra
    addiu sp, sp, 40

EXPAND:                     # a1 = packed text -> TEXTBUF: a byte 128-254 stands for two others; keeps t0
    la t1, TEXTBUF
    la t9, PAIRS-256
    move t2, sp             # little stack below ours
EX_N:
    lbu t3, 0(a1)
    addiu a1, a1, 1
EX_T:
    slti t4, t3, 128
    bne t4, zero, EX_L
    addiu t4, zero, 255
    beq t3, t4, EX_E
    sll t5, t3, 1
    addu t5, t5, t9
    lbu t3, 0(t5)
    lbu t6, 1(t5)
    addiu t2, t2, -4
    b EX_T
    sw t6, 0(t2)
EX_L:
    sb t3, 0(t1)
    beq t2, sp, EX_N
    addiu t1, t1, 1
    lw t3, 0(t2)
    b EX_T
    addiu t2, t2, 4
EX_E:
    jr ra
    sb t3, 0(t1)

RENDER:                     # a0 = block, a1 = text: byte row, then byte x + letters + 0 for each line, 255 ends
    move t0, a0
    addiu t1, zero, BLOCKSIZE
RD_CLR:
    addiu t1, t1, -4
    sw zero, 0(t0)
    bne t1, zero, RD_CLR
    addiu t0, t0, 4
RD_LINE:
    lbu t0, 0(a1)           # row of the line
    lbu t9, 1(a1)           # x of the pen
    addiu t1, zero, 255
    beq t0, t1, OUTLINE
    addiu a1, a1, 2
    sll t9, t9, 1           # kept halved
    sll t1, t0, 6           # row * 80
    sll t0, t0, 4
    addu t0, t0, t1
    addu t8, a0, t0
RD_C:
    lbu t0, 0(a1)
    addiu a1, a1, 1
    beq t0, zero, RD_LINE
    addiu t0, t0, -32
    sll t1, t0, 6
    sll t0, t0, 2
    addu t0, t0, t1         # * 68
    la t1, LETTERS
    addu t0, t0, t1
    lw t7, 0(t0)            # width
    srl t2, t9, 4
    sll t2, t2, 2
    addu t2, t2, t8         # word of the pen
    andi t3, t9, 15
    sll t3, t3, 1           # bits
    addiu t4, zero, 32
    subu t4, t4, t3
    addiu t5, zero, H
RD_ROW:
    lw t6, 4(t0)
    addiu t0, t0, 4
    beq t6, zero, RD_N
    sllv t1, t6, t3
    lw v0, 0(t2)
    nop
    or v0, v0, t1
    sw v0, 0(t2)
    beq t3, zero, RD_N
    srlv t1, t6, t4
    lw v0, 4(t2)
    nop
    or v0, v0, t1
    sw v0, 4(t2)
RD_N:
    addiu t5, t5, -1
    bgtz t5, RD_ROW
    addiu t2, t2, 80
    b RD_C
    addu t9, t9, t7

OUTLINE:                    # a black edge around every letter: rows 1-30, words 1-18 (the text never touches the border)
    addiu t0, a0, 80
    li t9, 0x55555555
    li t8, OUTEND
    addu t8, a0, t8
OL_W:                       # t1 = letter dots of this word and of the words around it, one bit each
    lw t1, 0(t0)
    lw t2, -80(t0)
    lw t3, 80(t0)
    srl t1, t1, 1
    or t4, t2, zero
    srl t4, t4, 1
    or t4, t4, t1
    srl t3, t3, 1
    or t4, t4, t3
    and t4, t4, t9          # the column above, here and below
    and t1, t1, t9          # here
    sll t5, t4, 2
    srl t6, t4, 2
    or t4, t4, t5
    or t4, t4, t6
    lw t5, -4(t0)           # last dot of the words to the left
    lw t6, -84(t0)
    lw t7, 76(t0)
    or t5, t5, t6
    or t5, t5, t7
    srl t5, t5, 31
    or t4, t4, t5
    lw t5, 4(t0)            # first dot of the words to the right
    lw t6, -76(t0)
    lw t7, 84(t0)
    or t5, t5, t6
    or t5, t5, t7
    srl t5, t5, 1
    andi t5, t5, 1
    sll t5, t5, 30
    or t4, t4, t5
    nor t1, t1, zero
    and t4, t4, t1          # not on the letters themselves
    lw t1, 0(t0)
    nop
    or t1, t1, t4
    sw t1, 0(t0)
    addiu t0, t0, 4
    bne t0, t8, OL_W
    nop
    jr ra
    nop

SLICEHOOK:                  # a0 = place of the strip (x in 24-bit half words: 24 a strip), a1 = its dots
    lh t0, 0(a0)
    la t9, LISTP
    slti t1, t0, 480        # the second picture buffer lies at x 480
    bne t1, zero, SL_X
    nop
    addiu t0, t0, -480
SL_X:
    bne t0, zero, SL_GO
    nop
    lw t1, 8(t9)            # first strip: this whole picture gets the text of now
    nop
    sw t1, 12(t9)
SL_GO:
    lw t1, 12(t9)
    addiu t2, zero, 2731
    beq t1, zero, SL_END
    multu t0, t2
    mflo t0
    srl t0, t0, 16          # number of the strip
    sll t0, t0, 2
    addu t1, t1, t0
    li t2, TOPOFF
    addu t2, a1, t2
    addiu t3, zero, ROWS
    addiu t7, zero, 1
    addiu t8, zero, 2
SL_ROW:
    lw t4, 0(t1)
    addiu t1, t1, 80
    beq t4, zero, SL_NR
    move t5, t2
SL_PX:
    andi t6, t4, 3
    beq t6, zero, SL_NP
    srl t4, t4, 2
    beq t6, t7, SL_PUT
    addiu t0, zero, 8       # black
    beq t6, t8, SL_PUT
    addiu t0, zero, 150     # grey
    addiu t0, zero, 240     # white
SL_PUT:
    sb t0, 0(t5)
    sb t0, 1(t5)
    sb t0, 2(t5)
SL_NP:
    bne t4, zero, SL_PX
    addiu t5, t5, 3
SL_NR:
    addiu t3, t3, -1
    bgtz t3, SL_ROW
    addiu t2, t2, 48
SL_END:
    j LOADIMAGE
    nop
.align 4
LISTP:  .word 0
SHOWN:  .word 0
CUR:    .word 0
LATCH:  .word 0
LAST:   .word 0
TEXTBUF: .space 160
"""


def letters():
    f = ImageFont.truetype(*FONT); top = f.getbbox('H')[1]; out = b''; w = []
    for c in range(32, 127):
        n = max(1, round(f.getlength(chr(c)))); im = Image.new('L', (16, H)); ImageDraw.Draw(im).text((0, 2 - top), chr(c), fill=255, font=f); q = im.load(); w.append(n)
        assert n <= 16
        out += struct.pack('<%dI' % (1 + H), n, *(sum((0 if q[x, y] < 56 else 2 if q[x, y] < 150 else 3) << 2 * x for x in range(16)) for y in range(H)))
    return out, w


def movies():
    out = {}; k = None
    for l in open(os.path.join(paths.ROOT, 'script', 'movies.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if l[:2] == '# ' or not l: continue
        if l[0] == '#': k = l[1:]; out[k] = []; continue
        t, e = l.split(' ', 1); a, b = t.split('-'); out[k].append((float(a), float(b), e))
    return out


def width(s, W): return sum(W[ord(c) - 32] for c in s)


def wrap(t, W):
    out = []
    for part in t.split('|'):
        ws = part.split(' ')
        if width(part, W) <= MAXW: out.append(part); continue
        c = [(' '.join(ws[:i]), ' '.join(ws[i:])) for i in range(1, len(ws))]; c = [x for x in c if max(width(y, W) for y in x) <= MAXW]
        if not c: raise SystemExit('too long: ' + part)
        out += min(c, key=lambda x: abs(width(x[0], W) - width(x[1], W)))
    if len(out) > 2: raise SystemExit('three lines: ' + t)
    return out


def text(t, W):
    L = wrap(t, W); r = b''
    for i, l in enumerate(L): r += bytes([(0 if len(L) == 2 and i == 0 else 16), (320 - width(l, W)) // 4]) + l.encode('ascii') + b'\0'
    assert len(r) < 159; return r


def squeeze(T):
    """byte pairs: the commonest pair of neighbours gets a code of its own, up to 127 times"""
    T = [list(t) for t in T]; pairs = []
    for c in range(128, 255):
        n = collections.Counter(p for t in T for p in zip(t, t[1:]))
        if not n or n.most_common(1)[0][1] < 4: break
        (a, b), _ = n.most_common(1)[0]; pairs.append((a, b))
        for t in T:
            i = 0
            while i < len(t) - 1:
                if t[i] == a and t[i + 1] == b: t[i:i + 2] = [c]
                i += 1
    return b''.join(bytes(p) for p in pairs).ljust(256, b'\0'), [bytes(t) + b'\xff' for t in T]


def patch(b, subs, base=BASE, limit=LIMIT):
    """b = the player's file -> new file"""
    b = bytearray(b); W_ = lambda a: struct.unpack_from('<I', b, a)[0]
    # the movie table: 9 words an entry, the first = name
    names = {}
    for o in range(0, len(b) - 36, 4):
        v = struct.unpack_from('<9I', b, o); n = v[0] - base
        if 0 < n < len(b) - 8 and v[1] < 2 and v[6:8] == (320, 240) and b[n:n + 1] == b'\\': names[bytes(b[n + 1:b.index(b'.', n)]).decode()] = v[0]
    find = lambda *w: [i for i in range(0, len(b) - 4 * len(w), 4) if all(x is None or W_(i + 4 * j) == x for j, x in enumerate(w))]
    J = lambda w: 0x80000000 | (w & 0x3FFFFFF) << 2
    fr, = find(0x8C820008, 0, 0x0043102B)                                 # lw v0,8(a0); nop; sltu v0,v0,v1
    li, = [i for i in find(None, 0x27A40010, 0x8FBF0024) if W_(i) >> 26 == 3]        # jal LoadImage; addiu a0,sp,16; lw ra,36(sp)
    cd, = [i for i in find(None, None, 0x14400008) if W_(i) >> 26 == 3 and W_(i + 4) >> 16 == 0xAE02]  # jal CdSearchFile; sw v0,..(s0); bnez v0
    while len(b) % 16: b.append(0)
    org = base + len(b); L, W = letters()
    src = ASM; ext = dict(CDSEARCH=J(W_(cd)), LOADIMAGE=J(W_(li)), H=H, ROWS=ROWS, TOPOFF=TOP * 48, BLOCKSIZE=ROWS * 80, OUTEND=(ROWS - 1) * 80 - 0)
    code, _ = assemble(src, org, dict(ext, TABLE=0, PAIRS=256, LETTERS=0, BLOCKA=0, BLOCKB=0))
    a = org + len(code); let = a; a += len(L); pai = a; a += 256; blk = a; a += 2 * ROWS * 80; tab = a; keys = [k for k in subs if k in names and subs[k]]; a += 8 * len(keys) + 8
    table = lists = texts = b''; n = sum(len(subs[k]) + 1 for k in keys) * 8; ta = a + n
    PA, Z = squeeze([text(t, W) for k in keys for _, _, t in subs[k]]); Z = iter(Z)
    for k in keys:
        table += struct.pack('<II', names[k], a + len(lists)); last = 0
        for s, e, t in subs[k]:
            s, e = round(s * FPS), round(e * FPS); assert last <= s < e, (k, t); last = e
            lists += struct.pack('<HHI', s, e, ta + len(texts)); texts += next(Z)
        lists += bytes(8)
    code, lab = assemble(src, org, dict(ext, TABLE=tab, PAIRS=pai, LETTERS=let, BLOCKA=blk, BLOCKB=blk + ROWS * 80))
    b += code + L + PA + bytes(2 * ROWS * 80) + table + bytes(8) + lists + texts; end = base + len(b)
    if end > limit: raise SystemExit('movie subtitles: %d bytes too many' % (end - limit))
    jal = lambda n: 0x0C000000 | (lab[n] & 0xFFFFFFF) >> 2
    struct.pack_into('<I', b, cd, jal('MSTART')); struct.pack_into('<I', b, fr, jal('FRAMEHOOK')); struct.pack_into('<I', b, li, jal('SLICEHOOK'))
    return bytes(b), limit - end


ONDISC = {k: ['G%02d' % i for i in v] for k, v in {1: [*range(14), 23, *range(28, 34), 38, *range(40, 45)], 2: [0, *range(13, 30), *range(34, 42)]}.items()}; ONDISC[3] = ['RENPO', 'ZEON']


def make(k, get):
    if k not in FILE: return {}
    b, room = patch(get(FILE[k]), {f: v for f, v in movies().items() if f in ONDISC[k]}); return {FILE[k]: b}


if __name__ == '__main__':
    for k in FILE:
        o = open(os.path.join(paths.ROOT, 'work', 'u%d' % k, '%04d.bin' % FILE[k]), 'rb').read(); b, room = patch(o, {f: v for f, v in movies().items() if f in ONDISC[k]}); print('disc', k, len(o), '->', len(b), 'room left', room)
