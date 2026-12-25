"""Jeeva Sampada Version 2 = the Version 1 screens of the databases + a layer with the names of 2026 (now/now.js).
usage: python3 .github/tools/jeeva_v2.py <taxa animals> <taxa marine plants> <extra animals> <extra marine plants>
Pictures, films and web pages are read from Version 1's copy (web page and small installers) or from the folder itself (offline copy)."""
import json, sys, os, glob, shutil, re, csv, zlib, collections
A = 'apps/jeeva-sampada/web'; B = 'apps/jeeva-sampada-2/web'; N = 40
load = lambda d: {k: v for f in sorted(glob.glob(d + '/jeeva-*.json')) for k, v in json.load(open(f)).items()}
T = {**load(sys.argv[2]), **load(sys.argv[1])}; X = {**load(sys.argv[4]), **load(sys.argv[3])}
from now_names import *
names, shards, rows, c, used = build(T, X)
# ---- the pages: everything of Version 1 that is not a picture, film or document ----
V = json.load(open('apps/jeeva-sampada-2/release.json'))['version']
MEDIA = {}
os.makedirs(B, exist_ok=True)
for f in ('classic.js', 'links.js', 'index.html'): shutil.copy(f'{A}/{f}', B)
for d in ('ui', 'img'): shutil.rmtree(f'{B}/{d}', ignore_errors=True); shutil.copytree(f'{A}/{d}', f'{B}/{d}')
for d in ('amr', 'birds', 'croppest', 'domestic', 'fish', 'insects', 'labanimal', 'marine', 'microbial', 'silkworm'):
    shutil.rmtree(f'{B}/{d}', ignore_errors=True); os.makedirs(f'{B}/{d}')
    for e in sorted(os.listdir(f'{A}/{d}')):
        p = f'{A}/{d}/{e}'
        if os.path.isfile(p): shutil.copy(p, f'{B}/{d}/{e}')
        elif e == 'ui': shutil.copytree(p, f'{B}/{d}/ui')
        else: MEDIA.setdefault(d, []).append(e)
    h = f'{B}/{d}/index.html'; s = open(h, encoding='utf-8').read(); i = s.index('<body>') + 6
    s = s[:i] + f'\n<script>window.JS2 = {json.dumps({"db": d, "media": MEDIA.get(d, [])})};</script>\n<script src="../now/now.js"></script>' + s[i:]; open(h, 'w', encoding='utf-8').write(s)
h = f'{B}/index.html'; s = open(h, encoding='utf-8').read()
s = s.replace('<link rel="manifest" href="manifest.webmanifest">\n', ''); s = re.sub(r"if \('serviceWorker' in navigator.*\n", '', s)
a = "plants: 'sasya/index.html'"; assert a in s
s = s.replace(a, "plants: (/github\\.io$/.test(location.hostname) ? '../sasya-sampada-2/' : 'sasya/index.html') + '?back=1'").replace("location.href = p + (q || '')", "location.href = p + (q ? (p.includes('?') ? q.replace('?', '&') : q) : '')")
s = s.replace('// ---- menu bar ----', f"""// ---- Version 2 ----
{{ const c = el('div', 'position:absolute;left:0;top:688px;width:1024px;height:46px;background:rgba(255,255,255,.88);text-align:center;font:bold 13px/18px Arial,Helvetica,sans-serif;color:#004000;padding-top:3px;box-sizing:border-box;'); c.id = 'credit';
  c.innerHTML = 'Proprietary right holder - Dr. K.N. Ganeshaiah &middot; Updated in 2026 by Dr. Sachin A. Rosario &middot; Version 2 ({V})<br><span style="font-weight:400;font-size:12px">Names now in brackets (Catalogue of Life 2026). Open a species and press <b>Names today</b> for IUCN status, synonyms, common names and DNA records.</span>'; }}
// ---- menu bar ----""", 1); open(h, 'w', encoding='utf-8').write(s)
write(B, names, shards, rows, 'jeeva-sampada-2')
SF = [f'jeeva-sampada/web/{d}/{e}\t{d}/{e}' for d, l in MEDIA.items() for e in l] + ['sasya-sampada-2/web\tsasya', 'jeeva-sampada/web/sasya/Images\tsasya/Images', 'jeeva-sampada/web/sasya/NEWhtml\tsasya/NEWhtml', 'jeeva-sampada/web/media\tmedia']
open(f'{B}/SHARED_FOLDERS', 'w').write('\n'.join(SF) + '\n')
os.makedirs(f'{A}/media', exist_ok=True); open(f'{A}/media/here.js', 'w').write('window.MEDIA_HERE = 1;   // present only in copies that hold the pictures and web pages themselves\n')
r = json.load(open('apps/jeeva-sampada-2/release.json')); r['remote'] = [f'{d}/{e}' for d, l in MEDIA.items() for e in l] + ['sasya/Images', 'sasya/NEWhtml', 'media']; json.dump(r, open('apps/jeeva-sampada-2/release.json', 'w'), indent=2, ensure_ascii=False)
print(len(names), dict(c), 'with details', len(used), {k: sum(1 for x in used if X[x].get(k)) for k in ('syn', 'cm', 'bold')}, 'DNA', sum(1 for x in used if (X[x].get('ncbi') or {}).get('all')))
