"""Decides which re-matched names are safe to update. usage: name_settle.py <rematch.json> <program.json {N,sp,fams}> <out.json>
A name is settled only when every Catalogue of Life entry for that spelling (or for one clearly closest spelling) leads to the
same accepted plant, and that plant's family fits the family of the 2015 program. Everything else stays for a taxonomist."""
import json, sys, re, collections
R = json.load(open(sys.argv[1])); P = json.load(open(sys.argv[2])); N = P['N']['n']; FA = P['fams']; SP = {str(r[0]): r for r in P['sp']}
pair = collections.Counter()
for k, r in N.items():
    if r[0] in (1, 2) and len(r) > 4 and r[4]: pair[(FA[SP[k][3]], r[4])] += 1
def dist(a, b):
    a, b = a.lower().replace('-', ''), b.lower().replace('-', ''); p = list(range(len(b) + 1)); pp = None
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1):
            v = min(p[j] + 1, c[-1] + 1, p[j - 1] + (x != y))
            if pp and i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y: v = min(v, pp[j - 2] + 1)
            c.append(v)
        pp, p = p, c
    return p[-1]
def auto(n):   # "X y subsp. y" is the plant X y itself
    m = re.match(r'^(\S+) (\S+) (?:subsp\.|var\.|f\.) (\S+)$', n or ''); return f'{m[1]} {m[2]}' if m and m[2] == m[3] else n
def targets(col):
    t = {}
    for u in col:
        if (u.get('family') or ['Plantae'])[0] not in ('Plantae', None) or u['status'] == 'misapplied': continue
        if u['status'] in ('accepted', 'provisionally accepted'): t.setdefault(auto(u['name']), []).append((u['author'], u['family'][1] if u['family'] else '', u))
        elif u.get('acc'): t.setdefault(auto(u['acc']), []).append((u['acc_author'], u['family'][1] if u['family'] else '', u))
    return t
out = {}; cnt = collections.Counter()
for i, r in R.items():
    n, fam = r['name'], r['family']; w = n.split()
    if len(w) < 2 or re.fullmatch(r'(?i)(sps?|spp|species|unidentified|\d+)\.?\d*', w[1]) or w[0].endswith('-'): out[i] = ['genus']; cnt['genus only'] += 1; continue
    via = n; t = targets(r['col'])
    if not t:
        alts = sorted(((dist(n, a), a, targets(c)) for a, c in (r.get('alt') or {}).items() if len(a.split()) >= 2 and targets(c)), key=lambda x: x[0])
        if not alts: out[i] = ['none']; cnt['not found'] += 1; continue
        d = alts[0][0]; best = [x for x in alts if x[0] == d]
        lim = 3 if len(n) >= 20 else 2
        t = {}
        for x in best: t.update(x[2])
        via = best[0][1]
        if d > lim: out[i] = ['far', via, d]; cnt['nearest spelling too different'] += 1; continue
    fit = {a: v for a, v in t.items() if any(pair.get((fam, x[1])) for x in v)} if fam != 'Unknown' else t
    use = fit if len(fit) == 1 else t
    if len(use) != 1: out[i] = ['many', via, {a: [x[2]['author'] or x[0] for x in v] for a, v in t.items()}]; cnt['several plants share the name'] += 1; continue
    a, v = next(iter(use.items())); f = v[0][1]
    ok = fam == 'Unknown' or pair.get((fam, f)); homonyms = len(t) > 1
    out[i] = ['set' if ok else 'family', via, a, v[0][0], f, [x for x in t if x != a] if homonyms else []]
    cnt[('settled' if ok else 'family differs') + (', spelling corrected' if via != n else '') + (' (by family)' if homonyms else '')] += 1
json.dump(out, open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
print(dict(cnt))
if len(sys.argv) > 4:
    for i, o in out.items(): print(R[i]['name'], '|', R[i]['family'], '|', *[json.dumps(x, ensure_ascii=False) if not isinstance(x, str) else x for x in o])
