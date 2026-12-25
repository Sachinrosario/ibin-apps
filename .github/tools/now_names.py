"""Current names for the "Names today" layer (now.js): used by jeeva_v2.py and single_v2.py."""
import re, json, zlib, collections, os, csv
N = 40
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
def build(T, X):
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
    return names, shards, rows, c, used
def write(B, names, shards, rows, app):
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); os.makedirs(f'{B}/now', exist_ok=True)
    open(f'{B}/now/names.js', 'w', encoding='utf-8').write('window.NOW2026=' + J(names) + ';\n')
    for i, sh in enumerate(shards): open(f'{B}/now/u{i}.js', 'w', encoding='utf-8').write(f'(window.NOWX=window.NOWX||{{}})[{i}]=' + J(sh) + ';\n')
    w = csv.writer(open(f'apps/{app}/name-changes.csv', 'w', newline='', encoding='utf-8')); w.writerow(['Name in the program', 'Name now (Catalogue of Life)', 'Status of the program name', 'Family now', 'IUCN Red List now']); w.writerows(rows)
