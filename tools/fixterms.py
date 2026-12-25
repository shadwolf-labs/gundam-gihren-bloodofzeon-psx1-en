"""One wording for every term in script/out/*.tsv (run after new batches).  python -X utf8 tools/fixterms.py [name...]"""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = [(r'Lightning of the Wilderness|Desert Lightning', 'Lightning of the Wasteland'), (r'13th Independent (Squadron|Task Force|Corps)', '13th Independent Unit'), (r'\bAstaros\b', 'Astaroth'),
     (r'\bKonpeito\b', 'Konpeitoh'), (r'\b([Mm])agnetic ([Cc])oating', r'\1agnet \2oating'), (r'Gel Dorba', 'Gel Dorva'), (r'\b([NEWS])[- ]Field\b', r'Field \1'), (r'beam-scattering film', 'beam disruption film'),
     (r'G87 Luna Tank', 'G87 Lunar Tank'), (r'the Reaper', 'the Grim Reaper'), (r'Vice Admiral Kowen', 'Lieutenant General Kowen'), (r'Dozle dead\b', 'Dozle dead'), (r'Bio-Sensor', 'bio-sensor'),
     (r'Rosammy', 'Rosamy'), (r'Marigan', 'Mulligan'), (r'Dogosse Gier\b', 'Dogosse Giar'), (r'Zeigan', 'Zeygan'), (r'Kimbalite', 'Kimberlite'), (r'Elezism', 'Ereism'), (r'The Afterglow of Zeon', 'The Last Blitz of Zeon')]
for f in sorted(glob.glob('script/out/*.tsv')):
    if len(sys.argv) > 1 and os.path.basename(f)[:-4] not in sys.argv[1:]: continue
    s = open(f, encoding='utf-8').read(); t = s; c = 0
    for a, b in R: t, n = re.subn(a, b, t); c += n
    if t != s: open(f, 'w', encoding='utf-8', newline='\n').write(t)
    print(os.path.basename(f), c)
