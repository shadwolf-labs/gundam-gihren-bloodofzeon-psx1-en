"""English for the short texts: script/names_src.txt + patterns.  lookup(japanese) -> English or None"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s):
    """same spelling for look-alikes: bar / 'one', be / pe, he, spaces"""
    s = s.replace('　', '').replace('|', '')
    s = re.sub(r'(?<=[ァ-ヴー])一', 'ー', s)
    return s.translate(str.maketrans('ペぺヘベべ', 'ベべへベベ')).replace('へ', 'へ')


def load():
    d = {}; sec = None
    for l in open(os.path.join(ROOT, 'script', 'names_src.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        if l[0] == '[': sec = l; continue
        for p in re.split(r';(?=[^;=]*[^ -~;=][^;=]*=)', l):
            j, e = p.split('=', 1); d[norm(j)] = e
    return d


D = load()
DIG = {chr(0xff10 + i): str(i) for i in range(10)}


def lookup(j):
    n = norm(j)
    if n in D: return D[n]
    m = re.fullmatch(r'宇宙空間（([０-９]+)）', n)
    if m: return 'Space (%s)' % ''.join(DIG[c] for c in m[1])
    for suf, pat in (('開発終了', '%s completed'), ('制圧完了', '%s captured'), ('攻略作戦開始', 'Offensive: %s'), ('制圧作戦開始', 'Offensive: %s')):
        if n.endswith(suf):
            b = lookup(n[:-len(suf)])
            if b: return pat % b
    m = re.fullmatch(r'ニューヤーク', n)
    if m: return 'New York'
    return {'サイド３': 'Side 3', 'ルナツー': 'Luna II', 'ハワイ': 'Hawaii', '資源【】が回収できます': 'Gain{98}resources.'}.get(n)
