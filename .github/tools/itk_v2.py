"""Version 2 of ITK of North East India = the Version 1 screens + the "Names today" layer (now.js): current names in brackets,
IUCN status, synonyms, common names and DNA records of its insects and plants.
usage: python3 .github/tools/itk_v2.py <taxa folder of the insects> <of the plants> <extra folder of the insects> <of the plants>"""
import sys, glob, shutil, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from now_names import *
TI, TP, XI, XP = sys.argv[1:5]; V1 = 'apps/itk-ne-india/web'; B = 'apps/itk-ne-india-2/web'; ver = json.load(open('apps/itk-ne-india-2/release.json'))['version']
load = lambda *d: {k: v for x in d for f in sorted(glob.glob(x + '/*.json')) for k, v in json.load(open(f)).items() if isinstance(v, dict)}
names, shards, rows, c, used = build(load(TI, TP), load(XI, XP))
shutil.rmtree(B, ignore_errors=True); shutil.copytree(V1, B, ignore=shutil.ignore_patterns('source'))
write(B, names, shards, rows, 'itk-ne-india-2'); shutil.copy('apps/jeeva-sampada-2/web/now/now.js', B + '/now/')
open(B + '/SHARED_FOLDERS', 'w').write('itk-ne-india/web/source\tsource\n')       # the reference PDFs are those of Version 1
s = open(B + '/index.html', encoding='utf-8').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
R("const VERSION = '1.0.0'", f"const VERSION = '{ver}'"); R("Version 1 (${VERSION})", "Version 2 (${VERSION}) · names of 2026 in brackets")
R("e.id = form + '_' + c.n;", "e.id = form + '_' + c.n; if (c.t === 'ComboBox') e.querySelector('input').id = e.id + '_in';")
R("<title>ITK of North East India</title>", "<title>ITK of North East India 2</title>")
cfg = {'inputs': ['frmscientificnames_cbogenus_in', 'frmscientificnames1_cbospecies_in', 'frmclassification_Text7']}
s = s.replace('<body>', f'<body>\n<script>window.JS2 = {json.dumps(cfg)};</script>\n<script src="now/now.js"></script>', 1)
open(B + '/index.html', 'w', encoding='utf-8').write(s); print(len(names), dict(c), 'with details', len(used))
