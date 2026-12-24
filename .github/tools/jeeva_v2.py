"""Jeeva Sampada Version 2 = the Version 1 screens of the databases + a layer with the names of 2026 (now/now.js).
usage: python3 .github/tools/jeeva_v2.py <taxa animals> <taxa marine plants> <extra animals> <extra marine plants>
Pictures, films and web pages are read from Version 1's copy (web page and small installers) or from the folder itself (offline copy)."""
import json, sys, os, glob, shutil, re, csv, zlib, collections
A = 'apps/jeeva-sampada/web'; B = 'apps/jeeva-sampada-2/web'; N = 40
load = lambda d: {k: v for f in sorted(glob.glob(d + '/jeeva-*.json')) for k, v in json.load(open(f)).items()}
T = {**load(sys.argv[2]), **load(sys.argv[1])}; X = {**load(sys.argv[4]), **load(sys.argv[3])}
LAB = {'LEAST_CONCERN': 'Least Concern (LC)', 'NEAR_THREATENED': 'Near Threatened (NT)', 'VULNERABLE': 'Vulnerable (VU)', 'ENDANGERED': 'Endangered (EN)', 'CRITICALLY_ENDANGERED': 'Critically Endangered (CR)',
       'NOT_EVALUATED': 'Not Evaluated (NE)', 'DATA_DEFICIENT': 'Data Deficient (DD)', 'EXTINCT': 'Extinct (EX)', 'EXTINCT_IN_THE_WILD': 'Extinct in the Wild (EW)', 'NOT_APPLICABLE': 'Not Evaluated (NE)', 'REGIONALLY_EXTINCT': 'Regionally Extinct (RE)'}
def dist(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
def norm(w):      # spellings that differ only in Latin endings, doubled letters or h/y/ae
    w = w.lower().replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('ph', 'f').replace('h', '').replace('k', 'c'); w = re.sub(r'(.)\1', r'\1', w)
    return re.sub(r'(orum|arum|ensis|ense|us|um|is|er|ra|rum|os|on|es|a|e|i)$', '', w)
def same(a, b):
    a, b = a.lower().split(), b.lower().split()
    if len(a) != len(b): return False
    return all(x == y or norm(x) == norm(y) or (min(len(x), len(y)) > 5 and dist(x, y) <= 1) for x, y in zip(a, b))
names = {}; used = {}; rows = []; c = collections.Counter()
for n, r in sorted(T.items()):
    acc = r.get('accepted') or (r.get('col_name') if r.get('col_status') == 'accepted' else '') or ''; m = r.get('col_match')
    acc = re.sub(r'^(\S+) \([A-Z][^)]*\) ', r'\1 ', acc)      # without the subgenus
    if m in ('higherrank', 'none', 'error') or len(acc.split()) < 2:
        st = 'the name of several species' if m == 'ambiguous' else 'not found'; names[n] = ['', '', st, r.get('family') or '', '', '', '; '.join(r.get('col_options') or [])[:300]]; c[st] += 1; rows.append([n, '', st, r.get('family') or '', '']); continue
    maybe = m == 'variant' and not same(n, r.get('col_name') or '')
    st = 'possible' if maybe else ('accepted' if r.get('col_status') in ('accepted', 'provisionally accepted') else (r.get('col_status') or 'synonym'))
    key = r.get('dna_name') or ' '.join(n.split()[:2]); key = ' '.join(acc.split()[:2]) if '(' in key else key; key = key if key in X and not maybe else ''
    iu = '' if maybe else LAB.get(r.get('iucn') or '', '')
    names[n] = [acc if acc != n else '', r.get('accepted_author') or '', st, r.get('family') or '', iu, key, (r.get('col_name') or '') if m == 'variant' else '']
    c[('possible' if maybe else 'changed' if acc != n else 'same')] += 1; rows.append([n, acc, st, r.get('family') or '', iu])
    if key: used[key] = 1
shards = [{} for _ in range(N)]
for k in used:
    x = X[k]; nc = x.get('ncbi') or {}; mk = [m for m in nc if m != 'all']
    shards[zlib.crc32(k.lower().encode()) % N][k] = {'s': x.get('syn') or [], 'c': [[l, v] for l, v, *_ in x.get('cm') or []], 'n': nc, 'nn': x.get('ncbi_name') or k, 'b': x.get('bold'), 'd': x.get('checked')}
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
os.makedirs(f'{B}/now', exist_ok=True)
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
open(f'{B}/now/names.js', 'w', encoding='utf-8').write('window.NOW2026=' + J(names) + ';\n')
for i, sh in enumerate(shards): open(f'{B}/now/u{i}.js', 'w', encoding='utf-8').write(f'(window.NOWX=window.NOWX||{{}})[{i}]=' + J(sh) + ';\n')
w = csv.writer(open('apps/jeeva-sampada-2/name-changes.csv', 'w', newline='', encoding='utf-8')); w.writerow(['Name in the program', 'Name now (Catalogue of Life)', 'Status of the program name', 'Family now', 'IUCN Red List now']); w.writerows(rows)
SF = [f'jeeva-sampada/web/{d}/{e}\t{d}/{e}' for d, l in MEDIA.items() for e in l] + ['sasya-sampada-2/web\tsasya', 'jeeva-sampada/web/sasya/Images\tsasya/Images', 'jeeva-sampada/web/sasya/NEWhtml\tsasya/NEWhtml', 'jeeva-sampada/web/media\tmedia']
open(f'{B}/SHARED_FOLDERS', 'w').write('\n'.join(SF) + '\n')
os.makedirs(f'{A}/media', exist_ok=True); open(f'{A}/media/here.js', 'w').write('window.MEDIA_HERE = 1;   // present only in copies that hold the pictures and web pages themselves\n')
r = json.load(open('apps/jeeva-sampada-2/release.json')); r['remote'] = [f'{d}/{e}' for d, l in MEDIA.items() for e in l] + ['sasya/Images', 'sasya/NEWhtml', 'media']; json.dump(r, open('apps/jeeva-sampada-2/release.json', 'w'), indent=2, ensure_ascii=False)
print(len(names), dict(c), 'with details', len(used), {k: sum(1 for x in used if X[x].get(k)) for k in ('syn', 'cm', 'bold')}, 'DNA', sum(1 for x in used if (X[x].get('ncbi') or {}).get('all')))
