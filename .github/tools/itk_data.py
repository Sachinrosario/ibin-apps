"""Data of ITK of North East India (Indigenous Technical Knowledge) for the web version.
Every list is what the original program's query gives (Food.mdb, Edible.mdb for plants, Edible1.mdb for insects).
usage: python3 .github/tools/itk_data.py <'ITK of NE India' folder> <web folder>"""
import csv, io, json, os, re, subprocess, sys, shutil, collections
S, W = sys.argv[1:3]; D = S + '/Data'; os.makedirs(W, exist_ok=True)
def R(f, t): return [{k: (v or '').replace('\r\n', '\n') for k, v in r.items()} for r in csv.DictReader(io.StringIO(subprocess.run(['mdb-export', f'{D}/{f}', t], capture_output=True).stdout.decode('utf-8', 'replace')))]
low = lambda s: s.lower()
def uniq(rows, key=None):           # GROUP BY: one row per value (capitals ignored, as Access does), in the order Access sorts the group columns
    d = {}
    for r in rows: d.setdefault(tuple(low(str(x)) for x in r), r)
    o = list(d.values())
    return sorted(o, key=key or (lambda r: [low(str(x)) for x in r]))
def src_line(s):
    if s.get('Title', '').strip(): return f"{s['Source Id']}. " + ' : '.join(s.get(k, '').strip() for k in ('Title', 'Author', 'Journal', 'Volume', 'Issue', 'Page', 'Year1', 'Publisher'))
    return s.get('URL', '').strip()
def sources(f, folder):
    o = {}
    for s in R(f, 'SourceMaster'):
        k = s.get('Source Id') or s.get('SourceID'); s['Source Id'] = k
        if 'Vol' in s: s['Volume'] = s['Vol']
        o[k] = [src_line(s), os.path.exists(f'{D}/source/{folder}/{k}.pdf')]
    return o
# ---------------------------------------------------------------- traditionally processed foods (Food.mdb, keyed by product name)
pm = R('Food.mdb', 'ProductMaster'); pd = R('Food.mdb', 'ProductData')
byP = collections.defaultdict(list)
for x in pd: byP[x['ProductID']].append((x['DataID'], x['SourceID']))
names = collections.defaultdict(set); based = {}; desc = {}
for p in pm: names[low(p['ProductName'].strip())].add(p['ProductID']); based.setdefault(p['ProductName'].strip(), p['BasedOn']); desc.setdefault(p['ProductName'].strip(), p['Desc'].strip())
def rows_food(tab, cols, need=None):
    t = collections.defaultdict(list)
    for r in R('Food.mdb', tab): t[r['DataID']].append(r)
    def f(name):
        o = []
        for pid in names[low(name)]:
            for did, sid in byP[pid]:
                for r in t[did]:
                    if need and not r[need].strip(): continue
                    o.append([sid] + [r[c].strip() for c in cols])
        return uniq(o)
    return f
FP = {'cons': rows_food('Consumer', ['State', 'Place', 'District', 'Communities'], 'Communities'), 'sub': rows_food('substrate', ['English', 'Local', 'Scientific', 'Parts']), 'oth': rows_food('Other', ['English', 'Local', 'Scientific', 'Parts']),
      'meth': rows_food('Details', ['Method'], 'Method'), 'nat': rows_food('Details', ['Nature'], 'Nature'), 'mode': rows_food('Details', ['Mode'], 'Mode'), 'start': rows_food('Details', ['starter'], 'starter'), 'nutr': rows_food('Nutrition', ['value1'], 'value1'),
      'med': rows_food('Details', ['Medicine'], 'Medicine'), 'info': rows_food('Details', ['Info'], 'Info'), 'mic': rows_food('Microbe', ['Name1', 'Group1'], 'Name1')}
food = {}
for n in sorted(based, key=low):
    e = {'b': based[n], 'd': desc[n]}
    for k, f in FP.items():
        v = f(n)
        if v: e[k] = v
    e['r'] = sorted({s for pid in names[low(n)] for _, s in byP[pid]}, key=lambda x: int(x) if x.isdigit() else 0)
    food[n] = e
# ---------------------------------------------------------------- plants (Edible.mdb) and insects (Edible1.mdb), keyed by "comb" (accepted genus and species)
def species_db(f, insects):
    sm = R(f, 'SpeciesMaster'); sd = R(f, 'SpeciesData'); um = R(f, 'Uses major')
    comb = {x['Species ID']: x['comb'].strip() for x in sm}; byC = collections.defaultdict(list)
    for x in sd: byC[low(comb.get(x['Species ID'], ''))].append((x['Data ID'], x['Source Id']))
    T = {}
    def tab(t):
        if t not in T:
            d = collections.defaultdict(list)
            for r in R(f, t): d[r['Data ID']].append(r)
            T[t] = d
        return T[t]
    def rows(c, t, cols, need=None, src=True):
        o = []
        for did, sid in byC[low(c)]:
            for r in tab(t)[did]:
                if need and not r[need].strip(): continue
                o.append(([sid] if src else []) + [r[k].strip() for k in cols])
        return o
    spm = collections.defaultdict(list)
    for x in sm: spm[low(x['comb'].strip())].append(x)
    sp_by_id = collections.defaultdict(list)
    for t in ('Common Names', 'Local Names', 'Synonyms'):
        for r in R(f, t): sp_by_id[t, r['Species ID']].append(r)
    out = {}
    for c in sorted({x['comb'].strip() for x in sm if x['comb'].strip()}, key=low):
        ids = [x['Species ID'] for x in spm[low(c)]]; e = {}
        tx = [x for x in spm[low(c)] if x['Author1'].strip()]
        if tx: x = sorted(tx, key=lambda x: [low(x.get(k, '')) for k in ('Author1', 'Year1', 'Kingdom', 'Phylum', 'Class', 'Order', 'Super Family', 'Family', 'Sub Family')])[0]; e['tax'] = [x.get(k, '').strip() for k in ('Author1', 'Year1', 'Kingdom', 'Phylum', 'Class', 'Order', 'Super Family', 'Family', 'Sub Family')]
        e['cn'] = [r[0] for r in uniq([[r['Common Name'].strip()] for i in ids for r in sp_by_id['Common Names', i] if r['Common Name'].strip()])]
        e['syn'] = [r[0] for r in uniq([[' '.join(r[k] for k in ('Genus', 'Species', 'Author', 'Year1'))] for i in ids for r in sp_by_id['Synonyms', i]], key=lambda r: [low(r[0])])]
        e['ln'] = [r[0] for r in uniq([[r['Language'] + ' - ' + r['Name1']] for i in ids for r in sp_by_id['Local Names', i] if r['Language'] + ' - ' + r['Name1'] != ' - '])]
        if not insects:
            h = [r[0] for r in rows(c, 'Info Details', ['Habitat'], 'Habitat', False)]; e['habit'] = h[-1] if h else ''
            e['add'] = [r[0] for r in rows(c, 'Info Details', ['Details'], 'Details', False)]
            e['eco'] = [[r[k] for r in rows(c, 'Economics Details', ['Global', 'Indian', 'Local'], None, False) if r[k]] for k in range(3)]
        e['world'] = [r[0] for r in rows(c, 'World Distribution', ['Continent'], None, False)]
        e['india'] = [r[0] for r in uniq(rows(c, 'India Distribution', ['State'], 'State', False))]
        e['other'] = [r[0] for r in uniq(rows(c, 'Uses Details', ['Others'], 'Others', False))]
        e['place'] = uniq(rows(c, '2Places', ['State', 'Place', 'District', 'Community', 'Latitudefrom', 'Latitudeto', 'Longitudefrom', 'Longitudeto']))
        e['nut'] = rows(c, '2Nutrient', ['Nutrient', 'factors'])
        by = {'fby': ('2Consumption', 'Edible'), 'fby3': ('2Consumption', 'Seasonal'), 'fby4': ('2Consumption', 'Mode'), 'fby5': ('2Processing', 'Processing'), 'fthe2': ('2Therapeutics', 'Seasonal'), 'fthe3': ('2Therapeutics', 'Stage'),
              'fthe4': ('2Therapeutics', 'Products'), 'fthe5': ('2Therapeutics', 'Parts'), 'fthe6': ('2Treatment', 'Diseases'), 'fthe7': ('2Treatment', 'mode'), 'fthe8': ('2Treatment', 'target')}
        if not insects: by['fby1'] = ('2Consumption', 'Taste')
        for k, (t, col) in by.items():
            v = uniq(rows(c, t, [col], col))
            if v: e[k] = v
        if insects:
            e['fby6'] = rows(c, 'Info Details', ['Details'], 'Details')
            e['ecoc'] = rows(c, 'Economics Details', ['Global', 'Indian', 'Local'])
            e['nat'] = [r[0] for r in rows(c, 'Natural Details', ['Details'], None, False)]; e['lab'] = [r[0] for r in rows(c, 'Lab Details', ['Details'], None, False)]
            e['habitl'] = [r[0] for r in uniq(rows(c, 'Ecology Habit', ['Habit'], 'Habit', False))]
            e['ecol'] = [r[0] + ' - ' + r[1] for r in rows(c, 'Ecology Details', ['Ecology', 'Details'], None, False)]
            e['habitat'] = [r[0] for r in rows(c, 'Ecology Habitat', ['Habitat'], 'Habitat', False)]
        e['r'] = sorted({s for _, s in byC[low(c)]}, key=lambda x: int(x) if x.isdigit() else 0)
        # the references the References button of each text window lists: sources of that window's rows
        sk = {'add': ('Info Details', 'Details'), 'dist1': ('World Distribution', 'Continent'), 'dist2': ('India Distribution', 'State'), 'other': ('Uses Details', 'Others'), 'eco': ('Economics Details', None)}
        if insects: sk.update({'nat': ('Natural Details', None), 'lab': ('Lab Details', None), 'beh2': ('Ecology Habit', 'Habit'), 'beh3': ('Ecology Details', None), 'beh4': ('Ecology Habitat', 'Habitat')})
        e['S'] = {k: sorted({r[0] for r in rows(c, t, [n] if n else [], n)}, key=lambda x: int(x) if x.isdigit() else 0) for k, (t, n) in sk.items()}
        e['S'] = {k: v for k, v in e['S'].items() if v}
        out[c] = {k: v for k, v in e.items() if v not in ([], '', None) and v != [[], [], []]}
    d2s = {x['Data ID']: x['Species ID'] for x in sd}; S = {x['Species ID']: x for x in sm}
    lists = {}
    if insects:
        for k, m in (('edi', 'edible'), ('the', 'therapeutic')):
            g = collections.defaultdict(set)
            for u in um:
                if low(u['Major']) in (m, 'both edible and therapeutic') and d2s.get(u['Data ID']) in S:
                    x = S[d2s[u['Data ID']]]
                    if x['Accepted Genus'].strip() and x['comb'].strip(): g[x['Accepted Genus'].strip()].add(x['comb'].strip())
            lists[k] = {a: sorted(v, key=low) for a, v in sorted(g.items(), key=lambda t: low(t[0]))}
    else:
        for k, col in (('wild', 'sel'), ('health', 'selh')):
            lists[k] = sorted({S[d2s[u['Data ID']]]['comb'].strip() for u in um if u[col] == '1' and d2s.get(u['Data ID']) in S and S[d2s[u['Data ID']]]['comb'].strip()}, key=low)
    return out, lists
ins, il = species_db('Edible1.mdb', True); pla, pl = species_db('Edible.mdb', False)
data = {'food': food, 'fsrc': sources('Food.mdb', 'FOOD'), 'ins': ins, 'il': il, 'isrc': sources('Edible1.mdb', 'EDI1'), 'pla': pla, 'pl': pl, 'psrc': sources('Edible.mdb', 'EDI')}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vbform
NEED = ['MDIForm1', 'frmsplash', 'frmscientificnames', 'frmscientificnames1', 'frmmoduledi', 'frmmoduledi1', 'frmmodulethe', 'frmsource', 'frmby', 'frmnut', 'frmstudy', 'frmecoc', 'frmeco', 'frmclassification', 'frmdist', 'frmbeh', 'frmlife', 'frmother', 'frmadd', 'frmflower1', 'frmdetails', 'frmmicro']
forms = {f: vbform.parse(f'{S}/{f}.frm') for f in NEED}
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
open(f'{W}/data.js', 'w', encoding='utf-8').write('window.ITK=' + J(data) + ';\n')
open(f'{W}/forms.js', 'w', encoding='utf-8').write('// screen layout of every window of the original program, read from its form files (.frm)\nwindow.FORMS=' + J(forms) + ';\n')
os.makedirs(f'{W}/source', exist_ok=True)
for fo in ('FOOD', 'EDI', 'EDI1'):
    shutil.copytree(f'{D}/source/{fo}', f'{W}/source/{fo}', dirs_exist_ok=True)
for n in ('About Us', 'Credits', 'INTRODUCTION', 'Data'): shutil.copy(f'{D}/{n}.pdf', f'{W}/source/{n}.pdf')
print('foods', len(food), 'insects', len(ins), {k: (len(v), sum(map(len, v.values()))) for k, v in il.items()}, 'plants', len(pla), {k: len(v) for k, v in pl.items()})
print('sources', len(data['fsrc']), len(data['isrc']), len(data['psrc']), 'pdf', sum(v[1] for s in ('fsrc', 'isrc', 'psrc') for v in data[s].values()))
