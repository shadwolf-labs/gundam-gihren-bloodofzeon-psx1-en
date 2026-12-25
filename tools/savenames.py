"""Names of the saves as the PlayStation's own memory card screen shows them: plain Shift-JIS text in the main program (SLPS...), full-width letters.
Title = PREFIX + name + turn "ＴＵＲＮ　Ｎｏ：" number; 32 letters at most, so a name may have 11 letters.   make(k) -> (file name, new bytes)"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
PREFIX = ('ジオンの系譜：', 'Gihren:')
NAMES = {'システムファイル　達成率　': 'System File', '第１部・連邦編　': 'Fed. Part 1', '第２部・連邦編　': 'Fed. Part 2', '第１部・ジオン編　': 'Zeon Part 1', '第２部・ジオン編　': 'Zeon Part 2',
         'ティターンズ編　': 'Titans', '続ティターンズ編　': 'Titans 2', '正統ジオン編　': 'Legit. Zeon', '新生ジオン編　': 'Zeon Reborn', 'ネオジオン編　': 'Neo Zeon', 'エゥーゴ編　': 'A.E.U.G.',
         'アクシズ編　': 'Axis', 'デラーズフリート編　': 'Delaz Fleet', 'ジオン・特別編　': 'ZeonSpecial', '連邦・特別編　': 'Fed.Special'}


def wide(s): return ''.join('　' if c == ' ' else chr(ord(c) + 0xfee0) for c in s).encode('cp932')


def make(k):
    p = glob.glob(os.path.join(paths.DISCDIRS[k], 'SLPS_*'))[0]; b = bytearray(open(p, 'rb').read())
    a = b.index(PREFIX[0].encode('cp932') + b'\0'); b[a:a + 14] = wide(PREFIX[1])
    for j, e in NAMES.items():
        o = j.encode('cp932') + b'\0'; at = [i for i in range(0, len(b)) if b[i:i + 1] == o[:1] and b.startswith(o, i) and (b[i - 1] == 0 or b[i - 1] == 0x80)]; assert len(at) == 1 and len(e) <= 11, (j, at)
        a = at[0]; assert not any(b[a + len(o) - 1:a + 40]); b[a:a + 40] = wide(e + ' ').ljust(40, b'\0')
    return os.path.basename(p), bytes(b)
