"""Pest Identification Kit (maize): data, pictures and page, from the original program and Pests.mdb.
usage: python3 .github/tools/pest_id.py <'Pest Identification' folder> <folder of pictures taken from frmsit.frx>"""
import csv, io, json, os, re, subprocess, sys, shutil
from PIL import Image, ImageOps
S, X = sys.argv[1:3]; W = 'apps/pest-identification/web'; os.makedirs(W + '/ui/p', exist_ok=True); os.makedirs(W + '/ui/c', exist_ok=True)
def mdb(t): return list(csv.DictReader(io.StringIO(subprocess.run(['mdb-export', f'{S}/Data/Pests.mdb', t], capture_output=True, text=True).stdout)))
PARTS = ['Cobs', 'Cobs and Milky Kernels', 'Leaves', 'Mature Kernels', 'Milky kernels', 'Plant tissue', 'Pollens', 'Roots', 'Silk', 'Stem', 'Tassel']
pests = [[int(p['ID']), re.sub(r'\s+', ' ', p['Scientific Name']).strip()] for p in mdb('Pests')]; pests.sort()
cm = {}
for r in mdb('common name'): cm.setdefault(int(r['pest id']), []).append(r['name1'].strip())
def save(src, dst, mx, q=80):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB'); im.thumbnail((mx, mx), Image.LANCZOS); im.save(dst, 'WEBP', quality=q, method=5)
parts = []; nf = []
for k, p in enumerate(PARTS):
    st = {}
    for r in mdb(p):
        s = r['list'].replace('\xa0', ' ').rstrip(); st.setdefault(s, set()).add(int(r['ID']))
    L = []
    for j, s in enumerate(sorted(st, key=str.lower)):
        d = f'{S}/Data/Icons/{p}'; f = next((os.path.join(d, x) for x in os.listdir(d) if x.lower().rsplit('.', 1)[0].rstrip() == s.lower()), None) if os.path.isdir(d) else None
        if f: save(f, f'{W}/ui/c/{k}_{j}.webp', 320); save(f, f'{W}/ui/c/{k}_{j}f.webp', 1400)
        else: nf.append(f'{p}/{s}')
        L.append([s, sorted(st[s]), bool(f)])
    parts.append([p, L])
pic = sorted(x for x in os.listdir(X) if x.startswith('frmsit_') and x.endswith('Picture.png') and '1850' not in x)
order = ['B50859', 'AE425F', 'ADF202', 'A74D76', 'A0A8EA', '6C26AB', '37A46C', '133D57', '10C4C7', 'EF1B1', '3C6C']      # Image1(0..10) in the form
for k, o in enumerate(order): save(f'{X}/frmsit_{o}_Picture.png', f'{W}/ui/p/{k}.webp', 360)
Image.open(f'{X}/frmsit_1850_Picture.png').save(f'{W}/ui/home.png')
open(f'{W}/data.js', 'w', encoding='utf-8').write('window.PI=' + json.dumps({'pests': pests, 'cm': {str(k): v for k, v in cm.items()}, 'parts': parts}, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(pests), 'pests', sum(len(p[1]) for p in parts), 'characters, pictures missing:', nf)
