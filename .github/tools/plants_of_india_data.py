"""Plants of India: FLORA.mdb of the original program -> web/data (shards by species number).
usage: python3 .github/tools/plants_of_india_data.py <folder with Data/FLORA.mdb>"""
import csv, io, json, os, subprocess, sys, collections
P = sys.argv[1] + '/Data/FLORA.mdb'; W = 'apps/plants-of-india/web/data'; N = 200
def t(n): return list(csv.DictReader(io.StringIO(subprocess.run(['mdb-export', P, n], capture_output=True, text=True, check=True).stdout)))
D = collections.defaultdict; J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); T = lambda x: (x or '').strip()
sp = {int(r['SpeciesID']): (T(r['genus']), T(r['species'])) for r in t('SpeciesMaster')}
sd = {int(r['DataID']): (int(r['SpeciesID']), int(r['Flora Id'])) for r in t('SpeciesData') if r['SpeciesID'] and r['Flora Id']}
fl = {int(r['Flora Id']): [T(r[k]) for k in ('Flora Name', 'Flora Volume', 'Author', 'Edition', 'YOP', 'Type1')] for r in t('FloraMaster')}
pol = {int(r['PoliticalID']): [T(r[k]) for k in ('country', 'state', 'district', 'taluk')] for r in t('PoliticalMaster')}
s = D(lambda: {'t': 0, 'f': set(), 'c': set(), 'd': set(), 'y': set(), 'i': []}); lost = collections.Counter()
for a, f in sd.values(): s[a]['f'].add(f)
for r in t('TaxHier'): s[int(r['SpeciesID'])]['t'] = [T(r[k]) for k in ('Phyllum', 'Class', 'Subclass', 'Order', 'Family')]
com = D(lambda: D(set))
for r in t('CommonName'):
    k = sd.get(int(r['DataID'] or 0))
    if not k: lost['common'] += 1; continue
    s[k[0]]['c'].add((T(r['Language']), T(r['CommonName']))); com[T(r['Language'])][T(r['CommonName'])].add(k[0])
area = D(set); cnt = D(set)
for r in t('DistributionData'):
    k = sd.get(int(r['DataID'] or 0)); p = int(r['PoliticalID'] or 0)
    if not k or p not in pol: lost['distribution'] += 1; continue
    s[k[0]]['d'].add((p, T(r['Place']), k[1])); area[p].add(k[0])
for r in t('SpeciesSynonym'):
    k = sd.get(int(r['DataID'] or 0)); y = int(r['SpeciesID'] or 0)
    if not k or y not in sp: lost['synonym'] += 1; continue
    s[k[0]]['y'].add((y, k[1]))
byname = D(list); [byname[v].append(k) for k, v in sp.items()]; none = 0
for r in t('Images'):      # the original shows pictures by genus and species name
  k = byname.get((T(r['genus']), T(r['species'])), [])
  if not k: none += 1
  for q in k: s[q]['i'].append([int(r['id']), r['category'], T(r['herbarium']), r['image'], r['path'].replace('\\', '/'), r['WG'] or ''])
os.makedirs(W, exist_ok=True); [os.remove(f'{W}/{f}') for f in os.listdir(W)]
w = lambda n, v, o: open(f'{W}/{n}.js', 'w', encoding='utf-8').write(v + '=' + J(o) + ';\n')
G = D(list)
for i, (g, x) in sp.items(): G[g].append([i, x, 1 if s[i]['f'] else 0]) if i in s else G[g].append([i, x, 0])
w('names', 'window.PN', {g: sorted(v, key=lambda a: (a[1].lower(), a[0])) for g, v in sorted(G.items(), key=lambda a: a[0].lower())}); w('master', 'window.PM', {'f': fl, 'p': pol})
sh = [{} for _ in range(N)]
for i, v in s.items(): sh[i % N][i] = [v['t'], sorted(v['f']), sorted(v['c'], key=lambda a: (a[0].lower(), a[1].lower())), sorted(v['d']), sorted(v['y']), v['i']]
for i, o in enumerate(sh): w(f's{i}', f'(window.PS=window.PS||{{}})[{i}]', o)
L = sorted(com, key=str.lower); w('lang', 'window.PL', L)
for i, l in enumerate(L): w(f'c{i}', f'(window.PC=window.PC||{{}})[{i}]', {n: sorted(v) for n, v in sorted(com[l].items(), key=lambda a: a[0].lower())})
ar = D(dict)
for p, v in area.items(): ar[p % 40][p] = sorted(v)
for i, o in ar.items(): w(f'a{i}', f'(window.PA=window.PA||{{}})[{i}]', o)
nm = collections.Counter(sp.values()); print(len(sp), 'names;', sum(1 for v in s.values() if v['f']), 'in floras;', len(G), 'genera; same name twice', sum(1 for v in nm.values() if v > 1), '; languages', len(L), '; rows without species', dict(lost)); print('picture entries of names not in the list', none, '; species with pictures', sum(1 for v in s.values() if v['i']))
