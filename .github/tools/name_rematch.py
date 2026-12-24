"""Second, stricter look at plant names that the first GBIF match could not settle (runs on a GitHub runner).
usage: python3 name_rematch.py <list.tsv: id<TAB>name<TAB>family[<TAB>suggested spelling]> <out.json>
For every name it keeps ALL candidates, so that a homonym (same name, different author) can be recognised afterwards:
  col   exact-name usages in the Catalogue of Life (latest release), with status, authorship, accepted name and family
  gbif  GBIF match with its alternatives (spelling variants included)
If neither knows the spelling, the closest spellings GBIF offers are looked up in the Catalogue of Life too."""
import json, sys, time, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
SRC, OUT = sys.argv[1:3]
UA = {'User-Agent': 'ibin-apps/1.0 (IBIN Apps rebuild; https://sachinrosario.github.io/ibin-apps/)'}
def get(url, tries=6):
    err = None
    for i in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e; time.sleep((15 + 15 * i) if e.code == 429 else 2 + 3 * i)
        except Exception as e: err = e; time.sleep(2 + 3 * i)
    raise RuntimeError(f'{url} {err}')
q = urllib.parse.urlencode
def usage(u):
    n = u.get('name') or {}; n = n if isinstance(n, dict) else {'scientificName': n}
    a = u.get('accepted') or {}; an = a.get('name') or {}
    return {'id': u.get('id'), 'name': n.get('scientificName'), 'author': n.get('authorship') or '', 'rank': n.get('rank'), 'status': u.get('status'),
            'acc_id': a.get('id'), 'acc': an.get('scientificName'), 'acc_author': an.get('authorship') or '', 'acc_rank': an.get('rank')}
fams = {}
def family(tid):
    if not tid: return None
    if tid not in fams:
        c = get(f'https://api.checklistbank.org/dataset/3LR/taxon/{tid}/classification') or []
        d = {x.get('rank'): (x.get('name') if isinstance(x.get('name'), str) else (x.get('name') or {}).get('scientificName')) for x in c}
        fams[tid] = [d.get('kingdom'), d.get('family')]
    return fams[tid]
def col(name):
    j = get('https://api.checklistbank.org/dataset/3LR/nameusage?' + q({'q': name, 'limit': 50})) or {}
    out = []
    for u in j.get('result') or []:
        x = usage(u)
        if (x['name'] or '').lower() != name.lower(): continue
        x['family'] = family(x['acc_id'] or (x['id'] if x['status'] in ('accepted', 'provisionally accepted') else None)); out.append(x)
    return out
def gbif(name):
    j = get('https://api.gbif.org/v1/species/match?' + q({'name': name, 'kingdom': 'Plantae', 'verbose': 'true'})) or {}
    f = lambda m: {k: m.get(k) for k in ('usageKey', 'acceptedUsageKey', 'scientificName', 'canonicalName', 'rank', 'status', 'matchType', 'confidence', 'family', 'species', 'kingdom')}
    return [f(j)] + [f(m) for m in j.get('alternatives') or []]
def one(l):
    p = l.split('\t') + ['', '', '']; i, name, fam, sug = p[:4]; r = {'name': name, 'family': fam}
    try:
        r['gbif'] = gbif(name); r['col'] = col(name)
        if not r['col']:
            alt = [sug] + [m['canonicalName'] for m in r['gbif'] if m.get('canonicalName') and m.get('matchType') in ('FUZZY', 'EXACT') and m.get('rank') in ('SPECIES', 'SUBSPECIES', 'VARIETY')]
            r['alt'] = {a: col(a) for a in list(dict.fromkeys(x for x in alt if x and x.lower() != name.lower()))[:6]}
    except Exception as e: r['error'] = repr(e)
    return i, r
L = [l.rstrip('\n') for l in open(SRC, encoding='utf-8') if l.strip()]
with ThreadPoolExecutor(4) as ex: res = dict(ex.map(one, L))
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res), 'names;', sum('error' in r for r in res.values()), 'errors;', sum(bool(r.get('col')) for r in res.values()), 'exact in the Catalogue of Life;', sum(any(r.get('alt', {}).values()) for r in res.values()), 'through another spelling')
for i in list(res)[:3]: print(json.dumps(res[i], ensure_ascii=False)[:900])
