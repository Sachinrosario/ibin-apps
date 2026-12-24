"""Current name, threat status and DNA records for a list of scientific names (runs on a GitHub runner).
usage: python3 taxa_update.py <names.txt> <out.json> <kingdom: Animalia|Plantae> [part/parts]
Sources (all free, no key):
  Catalogue of Life (ChecklistBank, latest release 3LR; unknown spellings through GBIF's v2 matcher): name match -> status, accepted name, authorship, family, order
  GBIF species API: IUCN Red List category of the accepted species (from the IUCN Red List checklist in GBIF)
  NCBI Entrez (nucleotide): all sequences and COI (DNA barcode) sequences of the accepted species
  BOLD Systems public API: barcode records of the accepted species"""
import json, sys, time, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
IN, OUT, KING = sys.argv[1:4]
names = [l.strip() for l in open(IN) if l.strip()]
SPELL = {}       # lines "name in the program|name to look up" mark a misspelt or outdated entry of the program
for i, l in enumerate(names):
    if '|' in l: a, b = l.split('|', 1); names[i] = a; SPELL[a] = b
if len(sys.argv) > 4 and '/' in sys.argv[4]:  # part i of n (several runners share a long list)
    pi, pn = map(int, sys.argv[4].split('/')); names = names[pi::pn]
UA = {'User-Agent': 'ibin-apps/1.0 (IBIN Apps rebuild; https://sachinrosario.github.io/ibin-apps/)'}
def get(url, js=True, tries=5, to=40):
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=to).read()
            return json.loads(r) if js else r.decode('utf-8', 'replace')
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    print('FAILED', url, err); return None
XR = '7ddf754f-d193-4cc9-b351-99906754a03b'      # Catalogue of Life (extended release) in GBIF's matcher; same identifiers as ChecklistBank
_cl = {}
def classification(tid):
    if tid not in _cl:
        c = must(f'https://api.checklistbank.org/dataset/3LR/taxon/{tid}/classification') or []
        _cl[tid] = {x.get('rank'): (x.get('name') if isinstance(x.get('name'), str) else (x.get('name') or {}).get('scientificName')) for x in c}
    return _cl[tid]
def must(url):      # a 404 is an answer (nothing there); anything else that keeps failing is an error, never "not found"
    err = None
    for i in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e
        except Exception as e: err = e
        time.sleep(2 + 3 * i)
    raise RuntimeError(f'{url} {err}')
def auto(n):       # "X y subsp. y" is X y itself
    w = (n or '').split(); return ' '.join(w[:2]) if len(w) == 4 and w[1] == w[3] else n
def gbif2(n):
    return must('https://api.gbif.org/v2/species/match?' + urllib.parse.urlencode({'scientificName': n, **({} if KING == 'Any' else {'kingdom': KING}), 'checklistKey': XR})) or {}
def col(n):
    """The name exactly as written, first in the Catalogue of Life itself. An accepted entry wins; otherwise all entries must lead to one
    accepted species (a name given to several species is reported, not guessed). Unknown spellings go to GBIF's matcher over the same catalogue."""
    j = must('https://api.checklistbank.org/dataset/3LR/nameusage?' + urllib.parse.urlencode({'q': n, 'limit': 50})) or {}
    U = []
    for u in j.get('result') or []:
        nm = u.get('name') or {}
        if (nm.get('scientificName') or '').lower() != n.lower() or u.get('status') == 'misapplied': continue
        ok = u.get('status') in ('accepted', 'provisionally accepted'); acc = u if ok else (u.get('accepted') or {})
        if not acc.get('id'): continue
        cl = classification(acc['id'])
        if KING != 'Any' and cl.get('kingdom') not in (KING, None): continue      # Any: sea plants, algae and plankton of several kingdoms
        an = acc.get('name') or {}
        U.append({'ok': ok, 'id': u.get('id'), 'status': 'accepted' if ok else u.get('status'), 'name': nm.get('scientificName'), 'author': nm.get('authorship') or '', 'aid': acc['id'], 'acc': auto(an.get('scientificName')), 'aau': an.get('authorship') or '', 'cl': cl})
    best = [u for u in U if u['ok']] or U
    if best and len({u['acc'] for u in best}) == 1:
        u = best[0]; return {'col_match': 'exact', 'col_id': u['id'], 'col_status': u['status'], 'col_name': u['name'], 'col_author': u['author'], 'accepted': u['acc'], 'accepted_author': u['aau'], 'accepted_id': u['aid'], 'family': u['cl'].get('family'), 'order': u['cl'].get('order'), 'class': u['cl'].get('class')}
    if best: return {'col_match': 'ambiguous', 'col_status': 'the name of several species', 'col_options': sorted({f"{u['name']} {u['author']} = {u['acc']}" for u in best})}
    g = gbif2(n); u = g.get('usage') or {}; mt = (g.get('diagnostics') or {}).get('matchType') or 'NONE'
    cl = {c.get('rank'): c.get('name') for c in g.get('classification') or []}
    r = {'col_match': {'EXACT': 'exact', 'VARIANT': 'variant'}.get(mt, 'higherrank' if u else 'none'), 'family': cl.get('FAMILY'), 'order': cl.get('ORDER'), 'class': cl.get('CLASS')}
    if u.get('rank') not in ('SPECIES', 'SUBSPECIES', 'VARIETY', 'FORM') or mt not in ('EXACT', 'VARIANT'):
        r['col_match'] = 'higherrank' if u else 'none'; return r
    acc = g.get('acceptedUsage') or u
    r.update(col_id=u.get('key'), col_status=(u.get('status') or 'accepted').lower().replace('_', ' '), col_name=u.get('canonicalName'), col_author=u.get('authorship') or '', accepted=auto(acc.get('canonicalName')), accepted_author=acc.get('authorship') or '', accepted_id=acc.get('key'))
    return r
def gbif_iucn(n, alt=None):
    r = {}
    g = gbif2(n)
    for a in g.get('additionalStatus') or []:
        if a.get('datasetAlias') == 'IUCN' and (g.get('usage') or {}).get('rank') in ('SPECIES', 'SUBSPECIES'): r.update(iucn=a.get('status'), iucn_code=a.get('statusCode'), iucn_taxon=n)
    for q in [n] + ([alt] if alt and alt != n else []):      # the older GBIF number, used for common names and BOLD records
        j = must('https://api.gbif.org/v1/species/match?' + urllib.parse.urlencode({'name': q, **({} if KING == 'Any' else {'kingdom': KING}), 'strict': 'false'})) or {}
        if j.get('usageKey') and j.get('rank') in ('SPECIES', 'SUBSPECIES'):
            k = j.get('acceptedUsageKey') or j['usageKey']; r.update(gbif_key=k, gbif_name=j.get('species') or j.get('canonicalName'))
            if not r.get('iucn'):
                c = get(f'https://api.gbif.org/v1/species/{k}/iucnRedListCategory', tries=2) or {}; r.update(iucn=c.get('category'), iucn_code=c.get('code'), iucn_taxon=c.get('scientificName'))
            break
    return r
import threading
_lk = threading.Lock(); _last = [0.0]
def _slot():      # NCBI: at most 3 requests a second from one address
    with _lk:
        w = 0.36 - (time.time() - _last[0])
        if w > 0: time.sleep(w)
        _last[0] = time.time()
def ncbi(n, alt=None):
    def q(term):
        _slot(); return _q(term)
    _q = lambda term: get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?' + urllib.parse.urlencode({'db': 'nucleotide', 'term': term, 'retmode': 'json', 'retmax': 0}))
    a = q(f'"{n}"[Organism]')
    b = q(f'"{n}"[Organism] AND (COI[Gene] OR COX1[Gene] OR "cytochrome oxidase subunit I"[All Fields] OR "cytochrome c oxidase subunit I"[All Fields])')
    c = lambda j: int(((j or {}).get('esearchresult') or {}).get('count', 0) or 0)
    if alt and alt != n and c(a) == 0:          # NCBI may still file the sequences under the older name
        r2 = ncbi(alt); r2['ncbi_name'] = alt; return r2
    return {'ncbi_name': n, 'ncbi_all': c(a), 'ncbi_coi': c(b), 'ncbi_url': 'https://www.ncbi.nlm.nih.gov/nuccore/?term=' + urllib.parse.quote(f'"{n}"[Organism]')}
def bold(n):      # BOLD's public API refuses requests from cloud runners, so only the link to its taxon page is kept
    return {'bold_url': 'https://portal.boldsystems.org/result?query=' + urllib.parse.quote(n + '[tax]')}
def one(n):
    r = {'name': n}
    if n in SPELL: r['looked_up_as'] = SPELL[n]
    try: r.update(col(SPELL.get(n, n)))
    except Exception as e: r['col_error'] = repr(e)
    acc = r.get('accepted') or SPELL.get(n, n)
    acc2 = ' '.join(acc.split()[:2]) if acc else n
    try: r.update(gbif_iucn(acc2, n))
    except Exception as e: r['gbif_error'] = repr(e)
    r.update(ncbi(acc2, n)); r.update(bold(acc2)); r['dna_name'] = acc2
    print('done', n, flush=True)
    return n, r, acc2
res = {}
with ThreadPoolExecutor(6) as ex:
    out = list(ex.map(one, names))
for n, r, acc2 in out: res[n] = r
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(r.get('col_status') for r in res.values())); print(Counter(r.get('iucn') for r in res.values()))
for n, r in res.items():
    if (r.get('accepted') or n) != n: print('NAME', n, '->', r.get('accepted'), '|', r.get('col_status'))
bad = sum(1 for r in res.values() if 'col_error' in r or 'gbif_error' in r)
print(Counter(r.get('col_match') for r in res.values()), bad, 'with errors')
if bad > max(3, len(res) * .01): raise SystemExit(f'{bad} of {len(res)} names could not be looked up: the services are not answering properly, so nothing is kept')
