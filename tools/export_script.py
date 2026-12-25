"""Write script/GihrenZeon_script.xlsx (not in git: holds the game's Japanese text): every Japanese text, its English, and where it is used.
  python -X utf8 tools/export_script.py          (needs openpyxl)"""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import names, smallnames
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as BAD
E = {}
for f in sorted(glob.glob('script/out/*.tsv')):
    for l in open(f, encoding='utf-8-sig'):
        a = l.rstrip('\n').split('\t')
        if len(a) == 2: E[a[0]] = (a[1].strip(), os.path.basename(f)[:-4])
P = {}                                              # texts given by place: file@offset
for l in open('script/long_src.txt', encoding='utf-8'):
    for p in l.rstrip('\n').split(';'):
        if '=' in p and not l.startswith('#'): k, v = p.split('=', 1); P[k] = v
for l in open('script/extra.txt', encoding='utf-8'):
    if '|' in l and l[0] != '#': k, v = l.rstrip('\n').split('|', 1); P[k if k.count(':') else '1:' + k] = v
B = Workbook(); B.remove(B.active)


def sheet(title, head, widths, rows):
    s = B.create_sheet(title); s.append(head); n = 0
    for c in s[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F4F6F')
    for i, w in enumerate(widths): s.column_dimensions['ABCDEFG'[i]].width = w
    for r in rows: s.append([BAD.sub('', x) if isinstance(x, str) else x for x in r]); n += 1
    for r in s.iter_rows(min_row=2):
        for c in r: c.alignment = Alignment(wrap_text=True, vertical='top'); c.data_type = 's' if isinstance(c.value, str) else c.data_type
    s.freeze_panes = 'A2'; s.auto_filter.ref = s.dimensions; print(title, n)


KIND = (('story', 'Dialogue'), ('battle', 'Battle lines'), ('article', 'Articles'), ('quiz', 'Quiz (disc 3)'))
R = {k: [] for _, k in KIND}; R['Names and labels'] = []; miss = []
for fn in ('script/ja.tsv', 'script/ja2.tsv'):
    for l in open(fn, encoding='utf-8'):
        a = l.rstrip('\n').split('\t'); key, where, ja = a[0], a[1], a[3].replace('|', '\n'); en, src = E.get(key, (None, ''))
        if en is None:
            en = next((P[w] for w in where.split() if w in P), None) or names.lookup(a[3])
        k = next((k for p, k in KIND if src.startswith(p)), 'Names and labels')
        if not en: miss.append((where[:60], a[3][:40]))
        R[k].append((ja, en or '', where if len(where) < 400 else where[:400] + ' ...', key))
for k, r in R.items(): sheet(k, ['Japanese', 'English', 'Where (disc:file@place)', 'Id'], [60, 70, 40, 14], r)
sm = [(s, k, v[0], ' / '.join(v[1:])) for s in smallnames.SEC for k, v in smallnames.SEC[s].items()]
sheet('Small-font names', ['Group', 'Japanese', 'English', 'Shorter forms'], [12, 26, 34, 34], sm)
UI = [l.rstrip('\n').split('|', 2) for l in open('script/ui.txt', encoding='utf-8') if l.count('|') > 1 and l[0] != '#']
sheet('Interface pictures', ['Where', 'Kind', 'English'], [22, 18, 70], UI)
mv = []; cur = ''
for l in open('script/movies.txt', encoding='utf-8'):
    m = re.match(r'([\d.]+)-([\d.]+) (.*)', l)
    if l[0] == '#' and re.match(r'#\w+$', l.strip()): cur = l[1:].strip()
    elif m: mv.append((cur, float(m[1]), float(m[2]), m[3].replace('|', '\n')))
sheet('Movie subtitles', ['Movie', 'From (s)', 'To (s)', 'English'], [10, 10, 10, 80], mv)
sheet('Endings', ['Ending', 'Title', 'English'], [10, 40, 110], [(a, *b.replace('/', '\n').split('|', 1)) for a, b in (l.rstrip('\n').split('=', 1) for l in open('script/endings.txt', encoding='utf-8') if l[0] != '#' and '=' in l)])
sheet('Panels and titles', ['File', 'English'], [10, 120], [l.rstrip('\n').split('=', 1) for f in ('titles', 'panels') for l in open('script/%s.txt' % f, encoding='utf-8') if '=' in l and l[0] != '#'])
sheet('Staff credits', ['English'], [80], [(l.rstrip('\n'),) for l in open('script/credits.txt', encoding='utf-8') if l[0] != '#' and l.strip()])
B.save('script/GihrenZeon_script.xlsx'); print('without English here:', len(miss), miss[:12])
