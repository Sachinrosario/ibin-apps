"""Jeeva Sampada: Windows ignores upper and lower case in file names, the web does not. Corrects the insect folders, two photographs of
domestic animals and the links inside the original web pages.  usage: python3 .github/tools/fix_jeeva_case.py"""
import os, re, json, urllib.parse
W = 'apps/jeeva-sampada/web'
f = W + '/insects/files.js'; s = open(f, encoding='utf-8').read(); d = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';')); n = 0
for g, t in d.items():
    real = {x.lower(): x for x in os.listdir(f'{W}/insects/{g}')}
    for k, v in t.items(): v['dir'] = real[k.lower()]; n += 1
open(f, 'w', encoding='utf-8').write('window.IF=' + json.dumps(d, ensure_ascii=False) + ';\n')
h = W + '/insects/index.html'; s = open(h, encoding='utf-8').read(); a = "function realFolder() { return Object.keys(IF[G[grp].dir]).find(k => k === name(cur).toLowerCase()); }"
if a in s: s = s.replace(a, "function realFolder() { return files(cur).dir; }"); open(h, 'w', encoding='utf-8').write(s)
f = W + '/domestic/data.js'; s = open(f, encoding='utf-8').read()
for a, b in (('"Camel Bikaneri.jpg"', '"camel Bikaneri.jpg"'), ('"Sheep Bellary.jpg"', '"Sheep bellary.jpg"')): s = s.replace(a, b)
open(f, 'w', encoding='utf-8').write(s); c = 0; low = lambda d: {re.sub(r'\s+', ' ', x.lower()): x for x in os.listdir(d)}; J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
# birds: folder and page names
f = W + '/birds/data.js'; s = open(f, encoding='utf-8').read(); m = re.match(r'(window\.BD\s*=\s*)', s); d = json.loads(s[m.end():].rstrip().rstrip(';')); D = low(W + '/birds/Html'); u = {}
for h in set(d['hp'].values()):
    if os.path.exists(f'{W}/birds/Html/{h}/{h}.htm'): continue
    a = D[h.lower()]; pages = [x for x in os.listdir(f'{W}/birds/Html/{a}') if x.lower().endswith('.htm')]; b = low(f'{W}/birds/Html/{a}').get(h.lower() + '.htm') or pages[0]; u[h] = a + '/' + b
d['hu'] = {**d.get('hu', {}), **u}; open(f, 'w', encoding='utf-8').write(m[1] + J(d) + ';\n')
f = W + '/birds/index.html'; s = open(f, encoding='utf-8').read(); a = "  if (h) window.open('Html/' + encodeURIComponent(h) + '/' + encodeURIComponent(h) + '.htm', '_blank');"
if a in s: open(f, 'w', encoding='utf-8').write(s.replace(a, "  if (h) window.open('Html/' + ((BD.hu || {})[h] || h + '/' + h + '.htm').split('/').map(encodeURIComponent).join('/'), '_blank');"))
# molluscs: 34 pages are called mollusc.htm, the others Mollusc.htm
M = W + '/fish/Mollusc Html'; mo = 0
for x in os.listdir(M):
    if os.path.exists(f'{M}/{x}/mollusc.htm') and not os.path.exists(f'{M}/{x}/Mollusc.htm'): os.rename(f'{M}/{x}/mollusc.htm', f'{M}/{x}/Mollusc.htm'); mo += 1
# mammals and one snake: pictures whose file is spelled a little differently from the program's list
P = {'Loris tardigradus.jpg': 'Loris tradigradus.jpg', 'Macaca arctioides.jpg': 'Macaca arctoides.jpg', 'Cuon alpinus,Indian.jpg': 'Cuon alpinus primaevus,Indian.jpg', 'Amblonyx cinereus.jpg': 'A cinerus.jpg', 'Uncia uncia.jpg': 'Uncia uncia .jpg',
     'Balaenoptera acutorostra,minke.jpg': 'Balaenoptera acutorostra.minke.jpg', 'Sus scrofa.jpg': 'Sus Serofa.jpg', 'Sus salvanius.jpg': 'Sus Salvaniusg.jpg', 'Cervus elaphus hangou.jpg': 'Cereus elephas hangou.jpg', 'Nilgiri Tahr.jpg': 'nilgiritahr.jpg'}
f = W + '/amr/files.js'; s = open(f, encoding='utf-8').read(); m = re.match(r'(window\.AF\s*=\s*)', s); d = json.loads(s[m.end():].rstrip().rstrip(';'))
for a, b in P.items(): assert os.path.exists(f'{W}/amr/Mammal Html/{b}'), b; d['img'][a.lower()] = 'Mammal Html/' + b
d['img']['hypnale hypnalecopy.jpg'] = 'snake photo/Hypnale hypnalecopy .jpg'; open(f, 'w', encoding='utf-8').write(m[1] + J(d) + ';\n')
f = W + '/amr/data.js'; s = open(f, encoding='utf-8').read(); m = re.match(r'(window\.AD\s*=\s*)', s); d = json.loads(s[m.end():].rstrip().rstrip(';'))      # two pictures that are not on the original disc
d['mam_images']['r'] = [r for r in d['mam_images']['r'] if r[2] not in ('Ursus thibetanus,Himalayan.jpg', 'Antilope cervicapra.jpg')]; open(f, 'w', encoding='utf-8').write(m[1] + J(d) + ';\n')
print(len(u), 'bird pages;', mo, 'mollusc pages')
def real(full):
    cur = '.'
    for part in os.path.normpath(full).split(os.sep):
        l = os.listdir(cur) if os.path.isdir(cur) else []; m = part if part in l else next((x for x in l if x.lower() == part.lower()), None)
        if not m: return None
        cur = os.path.join(cur, m)
    return cur
for root, _, fs in os.walk(W):
    for x in fs:
        if not x.lower().endswith(('.htm', '.html')) or root == W or x == 'index.html': continue
        p = os.path.join(root, x); b = open(p, 'rb').read(); s = b.decode('latin-1')
        def r(m):
            global c; u = m[3]
            if re.match(r'^([a-z]+:|#|/)', u, re.I): return m[0]
            q = re.split(r'[#?]', u)[0]; t = urllib.parse.unquote(q.replace('\\', '/'))
            if not t or os.path.exists(os.path.join(root, t)): return m[0]
            g = real(os.path.join(root, t))
            if not g: return m[0]
            c += 1; return m[1] + m[2] + urllib.parse.quote(os.path.relpath(g, root)) + u[len(q):] + m[2]
        z = re.sub(r'((?:src|href|background)\s*=\s*)(["\'])(.*?)\2', r, s, flags=re.I)
        if z != s: open(p, 'wb').write(z.encode('latin-1'))
print(n, 'insect folders;', c, 'links inside pages')
