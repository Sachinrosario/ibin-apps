"""Version 2 of the single programs Crop Pests, Cyber Taxonomy and the Plant Chromosome Database = the Version 1 screens + the "Names today" layer (now.js).
usage: python3 .github/tools/single_v2.py crop-pests|cyber-taxonomy|chromosome <taxa folder> <extra folder>"""
import sys, glob, shutil, re, json, os
from now_names import *
A, TD, XD = sys.argv[1:4]; V1 = f'apps/{A}/web'; B = f'apps/{A}-2/web'; ver = json.load(open(f'apps/{A}-2/release.json'))['version']
load = lambda d: {k: v for f in sorted(glob.glob(d + '/*.json')) for k, v in json.load(open(f)).items() if isinstance(v, dict)}
T, X = load(TD), load(XD); js = lambda f: json.loads(re.search(r'=\s*(\{.*\})\s*;?\s*$', open(f, encoding='utf-8').read(), re.S)[1])
if A == 'crop-pests':      # only the names of its four databases
    P = js(V1 + '/data.js'); want = set(); clean = lambda s: re.sub(r'\s+', ' ', re.sub(r' \(.*?\)', '', s)).strip().lower().split(' ')
    for t, g in (('pest_master', 1), ('NATURAL_ENEMIES', 2), ('VECTORS', 1), ('POLLINATORS', 3)):
        for r in P[t]['r']: w = clean(f'{r[g]} {r[g + 1]}'); want |= {' '.join(w[:2]), ' '.join(w[:3])}
    T = {k: v for k, v in T.items() if k.lower() in want}
names, shards, rows, c, used = build(T, X)
shutil.rmtree(B, ignore_errors=True); shutil.copytree(V1, B, ignore=shutil.ignore_patterns('k', 'h') if A == 'chromosome' else None); write(B, names, shards, rows, A + '-2'); shutil.copy('apps/jeeva-sampada-2/web/now/now.js', B + '/now/')
s = open(B + '/index.html', encoding='utf-8').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
R("const VERSION = '", f"const VERSION = '{ver}', V1 = '")
cfg = {'cyber-taxonomy': {'inputs': ['name']}, 'chromosome': {'inputs': ['spc_in', 'kar_in']}}.get(A, {})
s = s.replace('<body>', f'<body>\n<script>window.JS2 = {json.dumps(cfg)};</script>\n<script src="now/now.js"></script>', 1)
if A == 'cyber-taxonomy':
    s = s.replace('</head>', '<style>#nowbtn{bottom:6px!important}</style>\n</head>', 1)   # below the legend of the colours
    R("KEY = 'cyber-taxonomy-changes'", "KEY = 'cyber-taxonomy-2-changes'"); R("Version 1 (${VERSION}) &middot; click <u>view</u> at the top left to open the names", "Version 2 (${VERSION}) &middot; click <u>view</u> at the top left to open the names &middot; names of 2026 (Catalogue of Life) stand in brackets; press <b>Names today</b> for more")
if A == 'chromosome':      # the pictures are those of Version 1
    R("a = el('i', '', c); i.autocomplete", "a = el('i', '', c); i.id = id + '_in'; i.autocomplete")
    open(B + '/SHARED_FOLDERS', 'w').write('chromosome/web/k\tk\nchromosome/web/h\th\n')
open(B + '/index.html', 'w', encoding='utf-8').write(s); print(A, len(names), dict(c), 'with details', len(used))
