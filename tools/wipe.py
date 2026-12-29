"""Dialogue text slides in smoothly instead of in steps of one 16-dot block (a block holds about three narrow English letters, often a cut one).
The same routines stand in six program files of each game disc and in one of the guide disc; only their addresses differ, and those are read from the code itself.
  BUILD makes the sprites of all blocks anew for every picture: written shorter, same results (105 -> 65 instructions); the room it leaves holds WIPE.
  DRAW  puts the shown blocks into the drawing list: written shorter, and goes through WIPE.
  WIPE  draws the NEXT block too, as wide as the share of its waiting time that is over (a sprite of free size, 20 bytes, from the picture's own drawing memory).
Timing, voices, button and files stay as they are.
  make(k, get) -> {file: new bytes};   python -X utf8 tools/wipe.py K = put it into work/new_K.pkl (tools/insert.py does it by itself)"""
import hashlib, os, pickle, struct, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
from mipsasm import assemble
G = {4: (0x6C504, 0x6E96C), 5: (0xCE38, 0xF2A0), 6: (0xB4BC, 0xD924), 7: (0x41B74, 0x43FDC), 8: (0x42718, 0x44B80), 9: (0x47EA0, 0x4A308)}      # BUILD, DRAW
AT = {1: G, 2: {f + 127: v for f, v in G.items()}, 3: {8: (0x4AEC, 0x5EC8)}}
LOAD = {1: 0x8006AC00, 2: 0x8006AC00, 3: 0x80062000}
NB, ND = 105, 51                                   # instructions of the original routines
SUM = '2256fd5fff473b437be4bf99dd5129ddebd659f2'
# B = state: +0 time since the last block, +4 first block still on screen, +6 blocks shown, +8 lines scrolled, +A 1 = running; +30 the sprites; B-2C frames per block, B-2A blocks in all
SRC_BUILD = """
build:
    addiu sp, sp, -0x28
    sw ra, 0x24(sp)
    sw s0, 0x10(sp)
    sw s1, 0x14(sp)
    sw s2, 0x18(sp)
    sw s3, 0x1c(sp)
    sw s4, 0x20(sp)
    lui s0, %hi(B)
    addiu s0, s0, %lo(B)
    lhu v0, -0x2a(s0)
    move s1, zero
    beq v0, zero, built
    move s2, zero
    move s3, zero
    lui s4, 0x3fe3
block:
    jal ALLOC
    addiu a0, zero, 0x10
    lui v1, 0x0300
    sw v1, 0(v0)
    lui v1, 0x7c80
    ori v1, v1, 0x8080
    sw v1, 4(v0)
    sw s4, 0xc(v0)
    sll a1, s1, 2
    addu a1, a1, s0
    sw v0, 0x30(a1)
    sll v1, s2, 4
    addiu v1, v1, 0x10
    sh v1, 8(v0)
    lhu a1, 8(s0)
    addiu s4, s4, 0x10
    subu v1, s3, a1
    sll v1, v1, 4
    addiu v1, v1, 0xac
    sh v1, 0xa(v0)
    andi v1, s4, 0xf0
    addiu a0, zero, 0xf0
    bne v1, a0, samerow
    lui a0, %hi(LINES)
    addiu s4, s4, 0xf10
samerow:
    lw a0, %lo(LINES)(a0)
    nop
    addu v0, s3, a0
    lbu v0, 1(v0)
    nop
    addiu v0, v0, -1
    sltu v0, s2, v0
    bne v0, zero, sameline
    addiu s2, s2, 1
    lbu v0, 0(a0)
    move s2, zero
    sltu v0, s3, v0
    addu s3, s3, v0
sameline:
    lhu v0, -0x2a(s0)
    addiu s1, s1, 1
    sltu v0, s1, v0
    bne v0, zero, block
    nop
built:
    lw ra, 0x24(sp)
    lw s0, 0x10(sp)
    lw s1, 0x14(sp)
    lw s2, 0x18(sp)
    lw s3, 0x1c(sp)
    lw s4, 0x20(sp)
    jr ra
    addiu sp, sp, 0x28
wipe:
    lhu v0, 0xa(s2)
    lw t0, 0(s2)
    addiu v1, zero, 1
    bne v0, v1, nowipe
    lui v1, %hi(STEP)
    lw v1, %lo(STEP)(v1)
    lhu a2, -0x2c(s2)
    slti v0, v1, 2
    bne v0, zero, wait
    sll t0, t0, 4
    divu a2, v1
    mflo a2
wait:
    addiu a2, a2, 1
    nop
    divu t0, a2
    mflo s1
    addiu v0, s1, -1
    sltiu v0, v0, 15
    beq v0, zero, nowipe
    move s0, a0
    jal ALLOC
    addiu a0, zero, 0x14
    beq v0, zero, nowipe
    lui v1, 0x0400
    sw v1, 0(v0)
    lui v1, 0x6480
    ori v1, v1, 0x8080
    sw v1, 4(v0)
    lw a1, 8(s0)
    lw a2, 0xc(s0)
    lui v1, 0x10
    or v1, v1, s1
    sw a1, 8(v0)
    sw a2, 0xc(v0)
    sw v1, 0x10(v0)
    j ADDLAST
    move a0, v0
nowipe:
    j BACK
    nop
"""
SRC_DRAW = """
    addiu sp, sp, -0x28
    sw ra, 0x24(sp)
    sw s2, 0x20(sp)
    sw s1, 0x1c(sp)
    sw s0, 0x18(sp)
    lui s2, %hi(B)
    addiu s2, s2, %lo(B)
    lhu s0, 4(s2)
loop:
    lhu v0, 6(s2)
    sll v1, s0, 2
    addu v1, v1, s2
    lw a0, 0x30(v1)
    sltu v0, s0, v0
    beq v0, zero, last
    nop
    lh v0, 0xa(a0)
    addiu a1, zero, 0x6a
    slti v0, v0, 0xac
    beq v0, zero, show
    nop
    b next
    sh s0, 4(s2)
show:
    jal ADDPRIM
    nop
next:
    b loop
    addiu s0, s0, 1
last:
    j WIPE
    nop
addlast:
    jal ADDPRIM
    addiu a1, zero, 0x6a
back:
    jal ALLOC
    addiu a0, zero, 0xc
    move s0, v0
    move a0, s0
    move a1, zero
    move a2, a1
    addiu a3, zero, 0xa
    jal DRMODE
    sw zero, 0x10(sp)
    move a0, s0
    jal ADDPRIM
    addiu a1, zero, 0x6a
    lw ra, 0x24(sp)
    lw s2, 0x20(sp)
    lw s1, 0x1c(sp)
    lw s0, 0x18(sp)
    jr ra
    addiu sp, sp, 0x28
"""


def words(b, o, n): return struct.unpack_from('<%dI' % n, b, o)
def shape(w): return [x & 0xFC000000 if x >> 26 in (2, 3) else x & 0xFFFF0000 if x >> 26 == 15 else x for x in w]
def addr(hi, lo): return ((hi & 0xFFFF) << 16) + ((lo & 0xFFFF) ^ 0x8000) - 0x8000
def call(w): assert w >> 26 == 3; return 0x80000000 | (w & 0x3FFFFFF) << 2


def patch(b, build, draw, load):
    """a program file -> with the smooth text"""
    q = words(b, build, NB + 8); d = words(b, draw, ND); S = addr(d[1], d[2])
    # the code must be the original: everything but the addresses, which must lie as described above
    s = [x & 0xFFFF0000 if i in (1, 20, 22, 65, 89) else x for i, x in enumerate(shape(q))][:NB]
    t = [x & 0xFFFF0000 if i in (2, 14) else x for i, x in enumerate(shape(d))]
    assert hashlib.sha1(struct.pack('<%dI' % (NB + ND), *s, *t)).hexdigest() == SUM, 'not the original routines: ' + hashlib.sha1(struct.pack('<%dI' % (NB + ND), *s, *t)).hexdigest()
    assert addr(q[0], q[1]) == S - 0x2A and addr(q[88], q[89]) == S - 0x2A and addr(d[13], d[14]) == S + 0x30 == addr(q[21], q[22]) and addr(q[19], q[20]) == S and addr(q[NB + 5], q[NB + 6]) == S - 0x2C, 'state lies elsewhere'
    E = dict(B=S, LINES=addr(q[64], q[65]), STEP=addr(q[NB], q[NB + 1]), ALLOC=call(q[23]), ADDPRIM=call(d[26]), DRMODE=call(d[40]))
    assert call(d[33]) == E['ALLOC'] and call(d[43]) == E['ADDPRIM']
    _, D = assemble(SRC_DRAW, load + draw, dict(E, WIPE=load)); x, L = assemble(SRC_BUILD, load + build, dict(E, ADDLAST=D['addlast'], BACK=D['back'])); y, _ = assemble(SRC_DRAW, load + draw, dict(E, WIPE=L['wipe'])); assert len(x) <= NB * 4 and len(y) <= ND * 4, (len(x), len(y))
    r = bytearray(b); r[build:build + NB * 4] = x.ljust(NB * 4, b'\0'); r[draw:draw + ND * 4] = y.ljust(ND * 4, b'\0'); return bytes(r)


def make(k, get): return {f: patch(get(f), a, d, LOAD[k]) for f, (a, d) in AT[k].items()}


if __name__ == '__main__':
    k = int(sys.argv[1]); p = os.path.join(R, 'work', 'new_%d.pkl' % k); new = pickle.load(open(p, 'rb'))
    old = {f: open(os.path.join(R, 'work', 'u%d' % k, '%04d.bin' % f), 'rb').read() for f in AT[k]}
    base = {}
    for f, (a, d) in AT[k].items():                # an earlier smooth version goes out first
        b = bytearray(new.get(f, old[f])); b[a:a + NB * 4] = old[f][a:a + NB * 4]; b[d:d + ND * 4] = old[f][d:d + ND * 4]; base[f] = bytes(b)
    out = make(k, base.get); new.update(out); t = p + '.tmp'; pickle.dump(new, open(t, 'wb')); os.replace(t, p); print('disc', k, 'files', sorted(out))
