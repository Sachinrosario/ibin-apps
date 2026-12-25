"""Version 2 of a one-window program (Pest Identification Kit, Species Cluster, Biological Diversity) = the Version 1 screens + the
"Names today" layer (now.js). usage: python3 .github/tools/simple_v2.py <app> <taxa folder> <extra folder> [ids of text boxes holding a name, comma-separated] [css for the Names today button]"""
import sys, glob, shutil, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from now_names import *
A, TD, XD = sys.argv[1:4]; inputs = [x for x in (sys.argv[4] if len(sys.argv) > 4 else '').split(',') if x]; css = sys.argv[5] if len(sys.argv) > 5 else ''
V1 = f'apps/{A}/web'; B = f'apps/{A}-2/web'; ver = json.load(open(f'apps/{A}-2/release.json'))['version']
load = lambda d: {k: v for f in sorted(glob.glob(d + '/*.json')) for k, v in json.load(open(f)).items() if isinstance(v, dict)}
names, shards, rows, c, used = build(load(TD), load(XD))
shutil.rmtree(B, ignore_errors=True); shutil.copytree(V1, B); write(B, names, shards, rows, A + '-2'); shutil.copy('apps/jeeva-sampada-2/web/now/now.js', B + '/now/')
s = open(B + '/index.html', encoding='utf-8').read()
assert s.count("const VERSION = '1.0.0'") == 1; s = s.replace("const VERSION = '1.0.0'", f"const VERSION = '{ver}'")
s = re.sub(r'<title>(.*?)</title>', lambda m: f'<title>{m[1]} 2</title>', s, count=1)
if css: s = s.replace('</head>', f'<style>{css}</style>\n</head>', 1)
s = s.replace('<body>', f'<body>\n<script>window.JS2 = {json.dumps({"inputs": inputs})};</script>\n<script src="now/now.js"></script>', 1)
open(B + '/index.html', 'w', encoding='utf-8').write(s); print(A, len(names), dict(c), 'with details', len(used))
