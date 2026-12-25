"""Data of the Plant Chromosome Database for the web version, from the original chrom.mdb (tables exported with mdb-export).
usage: python3 .github/tools/chromosome_data.py <csv folder> <pics folder with list.json> <web folder>
 data/core.js   window.CH: species, family list, records (species master), sources, search values, taxonomy
 data/k<n>.js   per species (number % 100): records with sources, collection, DNA, mitosis, meiosis, pictures, reference; common names, distribution, synonyms, plant pictures
 k/, h/         pictures of the karyotypes and of the plants, WebP"""
import csv, json, re, sys, os, collections, difflib, shutil
csv.field_size_limit(10 ** 9); C, P, W = sys.argv[1:4]; os.makedirs(W + '/data', exist_ok=True)
L = lambda t: [{k: (v or '').replace('\r\n', '\n') for k, v in x.items()} for x in csv.DictReader(open(f'{C}/{t}.csv', encoding='utf-8', errors='replace'))]
srt = lambda r: sorted(r, key=lambda x: [str(y).lower() for y in x])
def uniq(rows):                                       # GROUP BY: one row per value, sorted, capitals ignored
    d = {}
    for r in rows: d.setdefault(tuple(str(y).lower() for y in r), r)
    return srt(d.values())
num = lambda s: re.sub(r'\.0+$', '', s)
sm = L('species master'); key = lambda g, s: (g.lower(), s.lower())
SP = {}                                               # species in the order of the original list
for g, s in uniq((x['genus'], x['species']) for x in sm): SP[key(g, s)] = [g, s]
K = {k: i for i, k in enumerate(SP)}; N = len(K)
fam = collections.defaultdict(list)
for x in L('family'): fam[x['TOID'], x['fam id']].append(x['family'])
cls = collections.defaultdict(list)
for x in L('class'): cls[x['family_syn'].lower()].append([x[c] for c in ('kingdom', 'phyllum', 'class', 'subclass', 'order', 'family_syn')])
famsp = [set() for _ in range(N)]; rec = []; pair = collections.defaultdict(list)
for x in sm:
    i = K[key(x['genus'], x['species'])]; famsp[i] |= {f for f in fam[x['TOID'], x['fam id']]}
    spp = ' '.join(x[c] for c in ('genus', 'species', 'subsp', 'var', 'strain', 'cytotype', 'population', 'author'))
    pair[x['TOID'], x['spid']].append(len(rec)); rec.append([i, x['TOID'], x['spid'], spp])
book = {x['TOID']: x['book'] for x in L('book')}
fams = uniq([f] for v in fam.values() for f in v)
tax = []
for i in range(N):
    o = uniq(tuple(c) for f in famsp[i] for c in cls[f.lower()]); tax.append(o[0] if o else None)
S = [{'r': [], 'n': [], 'd': [], 's': [], 'h': []} for _ in range(N)]
G = lambda t: (lambda d: [d[x['TOID'], x['spid']].append(x) for x in L(t)] and d)(collections.defaultdict(list))
chro, dna, mei, coll, com, img = (G(t) for t in ('chromosome', 'dna', 'meiotic', 'coll master', 'comments', 'images'))
det, typ, tit = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
for x in L('chrom_details'): det[x['TOID'], x['chromid']].append((x['Chrom No'], x['Length'], x['Centro index']))
for x in L('chrom_typ'): typ[x['TOID'], x['chromid']].append((x['Chromosome type'], x['Numbers']))
for x in L('titles'): tit[x['TOID'], x['imageid']].append((x['Title of paper'], x['Title of journal']))
# folders of karyotype pictures: names in the database that differ from the folder by blanks or one spelling are put right
F = json.load(open(P + '/list.json'))['files']; fold = collections.defaultdict(list)
for i, f in enumerate(F['k']): fold[f.split('/')[0]].append(i)
low = {d.lower(): d for d in fold}; nk = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); ex = {nk(d): d for d in fold}; dig = lambda s: re.findall(r'\d+', s); fixed = {}
taken = {low.get(x['path'].lower()) for r in img.values() for x in r}; free = {nk(d): d for d in fold if d not in taken}
for v in ('Bhogjira', 'Patnai-23', 'Satika', 'Tepa-1'):
    d = [f for f in fold if nk(f) == nk(f'Oryza sativa var. {v}-Satyabrata Mukhopadhyay')][0]; low[f'o sativa {v}-satya mukhopadhyay'.lower()] = d; fixed[f'O sativa {v}-Satya Mukhopadhyay'] = d
def folder(p):
    if not p: return None
    if p.lower() in low: return low[p.lower()]
    d = ex.get(nk(p))
    if not d:
        m = difflib.get_close_matches(nk(p), list(free), 1, .9); d = free[m[0]] if m and dig(m[0]) == dig(nk(p)) and p.split('-')[0].split()[1:2] and difflib.SequenceMatcher(None, ' '.join(p.lower().split()[:2]), ' '.join(free[m[0]].lower().split()[:2])).ratio() > .85 else None
    low[p.lower()] = d
    if d: fixed[p] = d
    return d
allp = set(); wantp = set()
for t, (i, T, s, spp) in enumerate(rec):
    k = (T, s); r = {'t': T, 'n': spp, 'b': book.get(T, '')}
    if t != pair[k][0]: pass                          # two names under one number share its data, as in the original
    if coll[k]: r['c'] = uniq((x['state'], x['place'], x['inst'], x['dept']) for x in coll[k])
    if dna[k]: r['d'] = [list(x) for x in uniq((x['C value'], num(x['Picograms']), num(x['Range']), x['AU']) for x in dna[k])]
    if chro[k]:
        x = chro[k][0]; q = (T, x['chromid']); r['m'] = [x['chro'], x['ploidy'], x['morphology'], sorted({(int(a or 0), b, c) for a, b, c in det[q]}, key=lambda z: (z[0], z[1], z[2])), typ[q]]
    if mei[k]: r['e'] = uniq(tuple(x[c] for c in ('Chrom No', 'Ploidy level', 'Univalent', 'Bivalent', 'Trivalent', 'Quadrivalent', 'Multivalent', 'Morphology')) for x in mei[k])
    ph = [x['path'] for x in sorted(img[k], key=lambda x: x['path'].lower()) if x['path']]
    f = None
    for p in ph:
        wantp.add(p); f = folder(p)
        if f: break
    if f: r['p'] = f; r['i'] = fold[f]; allp.add(f)
    a = [x for x in img[k] if x['author']]
    if a:
        x = sorted(a, key=lambda x: (x['author'].lower(), x['report'], x['year']))[0]; ti = [y for z in img[k] for y in tit[T, z['imageid']]]; r['a'] = [x['author'], x['year'], x['vol'], x['page'], x['report'], *(ti[0] if ti else ('', ''))]
    if com[k]: r['o'] = com[k][0]['comments']
    S[i]['r'].append(r)
none = lambda s: '' if s in ('none', 'None') else s
def join(t, f, to, raw=False):
    d = collections.defaultdict(list)
    for x in L(t):
        i = K.get(key(x['genus'], x['species']))
        if i is not None: d[i].append(f(x))
    for i, v in d.items(): S[i][to] = uniq(v)
join('cmname', lambda x: (x['Language'].strip(), x['Local Name'].strip()), 'n')
join('distribution', lambda x: tuple(x[c] for c in ('Country', 'State', 'District', 'Talluk', 'Misc')), 'd')
for s in S: s['d'] = [[none(y) for y in r] for r in s['d']]
syn = collections.defaultdict(lambda: collections.defaultdict(list)); nm = {}
for x in L('synonymssyn'):
    i = K.get(key(x['genus'], x['species']))
    if i is not None: k = key(x['synGenus'], x['synSpecies']); nm.setdefault(k, x['synGenus'] + '  ' + x['synSpecies']); syn[i][k].append(tuple(x[c] for c in ('Flora Name', 'Flora Volume', 'Author', 'Edition', 'YOP')))
fl = {}
for i, d in syn.items(): S[i]['s'] = [[nm[k], [fl.setdefault('  '.join(r), len(fl)) for r in uniq(d[k])]] for k in sorted(d)]
hl = {f.lower(): i for i, f in enumerate(F['h'])}; missing = []
for x in L('herbimage'):
    i = K.get(key(x['genus'], x['species']))
    if i is None: continue
    q = hl.get(x['path'].replace('\\', '/').lower())
    if q is None: missing.append(x['path']); continue
    im = re.sub(r'\.\w+$', '', x['image']) if len(x['image']) > 4 else x['image']; S[i]['h'].append([x['category'], x['herbarium'], im, int(x['id']), x['WG'], q])
for s in S: s['h'].sort(key=lambda r: ((r[1] + '_' if r[0] == 'H' else '') + r[2] + '#' + str(r[3])).lower())
# ---- search values, by pair (thesis, number)
prs = sorted(pair); pi = {k: n for n, k in enumerate(prs)}; Q = []
f1 = lambda s: float(s) if re.fullmatch(r'\d*\.?\d+', s) else None
for k in prs:
    c = chro[k]; ln = sorted({v for x in c for d in det[k[0], x['chromid']] for v in [f1(d[1])] if v is not None})
    Q.append([sorted({rec[r][0] for r in pair[k]}), uniq([x['chro']] for x in c), uniq([x['ploidy']] for x in c), uniq([t[0]] for x in c for t in typ[k[0], x['chromid']]), ln, [[x[z] for z in ('Chrom No', 'Ploidy level', 'Univalent', 'Bivalent', 'Trivalent', 'Quadrivalent', 'Multivalent')] for x in mei[k]], [[x['C value'], x['Picograms'], x['AU']] for x in dna[k]], k[0]])
    Q[-1][1:4] = [[y[0] for y in v] for v in Q[-1][1:4]]
opt = lambda t, c: [x[0] for x in uniq([x[c]] for x in L(t)) if x[0]]
core = {'sp': list(SP.values()), 'fam': [x[0] for x in fams], 'sf': [sorted(f, key=str.lower) for f in famsp], 'tax': tax, 'q': Q, 'pl': opt('chromosome', 'ploidy'), 'ty': opt('chrom_typ', 'Chromosome type'), 'mp': opt('meiotic', 'Ploidy level'), 'cv': opt('dna', 'C value'), 'fl': list(fl)}
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
open(W + '/data/core.js', 'w', encoding='utf-8').write('window.CH=' + J(core) + ';\n')
for i, s in enumerate(S): s['r'] = [{**r, 'q': pi[next(k for k in [(r['t'], rec_s)] )]} for r, rec_s in zip(s['r'], [z[2] for z in rec if z[0] == i])]
for n in range(100): open(f'{W}/data/k{n}.js', 'w', encoding='utf-8').write(f'window.KD=window.KD||{{}};Object.assign(KD,' + J({i: S[i] for i in range(n, N, 100)}) + ');\n')
print('species', N, 'families', len(fams), 'records', len(rec), 'pairs', len(prs), 'no taxonomy', sum(t is None for t in tax)); print('karyotype folders used', len(allp), 'pictures', sum(len(fold[f]) for f in allp), 'names corrected', len(fixed), 'without folder', len({p for p in wantp if not folder(p)}))
print('plant pictures', sum(len(s['h']) for s in S), 'missing', len(missing)); json.dump({'fixed': fixed, 'nofolder': sorted(p for p in wantp if not folder(p)), 'missing': missing}, open('/tmp/chromo-names.json', 'w'), indent=1)
use = {'k': {i for f in allp for i in fold[f]}, 'h': {r[5] for s in S for r in s['h']}}
for o, u in use.items():
    shutil.rmtree(f'{W}/{o}', ignore_errors=True)
    for i in u: os.makedirs(f'{W}/{o}/{i // 500}', exist_ok=True); shutil.copy(f'{P}/{o}/{i // 500}/{i}.webp', f'{W}/{o}/{i // 500}/{i}.webp')
