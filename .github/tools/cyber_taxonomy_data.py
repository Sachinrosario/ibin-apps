"""Cyber Taxonomy: the tables of the original taxonomy.mdb -> web/data.js, pictures and scans copied.
usage: python3 .github/tools/cyber_taxonomy_data.py <unpacked program folder>"""
import sys, subprocess, csv, io, json, os, shutil
P = sys.argv[1]; W = 'apps/cyber-taxonomy/web'
def t(n):
    r = list(csv.reader(io.StringIO(subprocess.run(['mdb-export', P + '/taxonomy.mdb', n], capture_output=True, text=True, check=True).stdout))); return r[0], r[1:]
KEEP = {'flora master': None, 'species master': None, 'species data': ['record id', 'flora id', 'species id', 'newsp', 'publication'], 'synonym data': ['record id', 'species synonym id', 'newsp', 'publication', 'basionym id'],
 'basionym data': ['record id', 'species basionym id', 'newsp', 'publication'], 'synonym basionym data': ['species basionym id', 'newsp', 'publication', 'basionym id'],
 'temp': ['species id', 'flora id', 'status'], 'scan': None, 'images': None, 'distribution data': None}
NUM = {'record id', 'flora id', 'species id', 'species synonym id', 'species basionym id', 'basionym id', 'spid', 'Flora Id'}
D = {}
for n, cols in KEEP.items():
    h, rows = t(n); cols = cols or h; ix = [h.index(c) for c in cols]
    D[n.replace(' ', '_')] = {'c': cols, 'r': [[int(r[i]) if c in NUM and r[i].lstrip('-').isdigit() else r[i] for i, c in zip(ix, cols)] for r in rows]}
for d, tb, i in (('Images', 'images', 2), ('scanimages', 'scan', 1)):
    os.makedirs(f'{W}/{d}', exist_ok=True); have = {f.lower(): f for f in os.listdir(f'{P}/{d}')}
    for r in D[tb]['r']:
        f = have.get(r[i].lower())
        if not f: print('no file', d, r[i]); continue
        r[i] = f; shutil.copy(f'{P}/{d}/{f}', f'{W}/{d}/{f}')
open(f'{W}/data.js', 'w', encoding='utf-8').write('window.CT=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n')
print({k: len(v['r']) for k, v in D.items()})
