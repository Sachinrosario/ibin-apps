#!/usr/bin/env python3
"""Pathanga Bharathi / Sahyadri Pathanga Version 2 = the Version 1 page plus today's names in brackets, IUCN status, synonyms,
common names and DNA barcode records. Every fix made to Version 1 reaches Version 2 by running this again.
usage: python3 .github/tools/butterflies_v2.py <pathanga-bharathi|sahyadri-pathanga> <taxa dir> <extra dir> <host taxa dir>"""
import sys, os, json, glob, re, shutil, collections, csv, subprocess
APP, TD, XD, HD = sys.argv[1:5]; PB = APP == 'pathanga-bharathi'
A, B = f'apps/{APP}/web', f'apps/{APP}-2/web'; ver = json.load(open(f'apps/{APP}-2/release.json'))['version']
# ---------- files ----------
os.makedirs(B + '/img', exist_ok=True); os.makedirs(B + '/data', exist_ok=True)
for d in ('fonts', 'img/ui'):
    if os.path.isdir(f'{A}/{d}'): shutil.rmtree(f'{B}/{d}', ignore_errors=True); shutil.copytree(f'{A}/{d}', f'{B}/{d}')
for f in glob.glob(A + '/data/*.js'): shutil.copy(f, B + '/data/')
open(B + '/img/SHARED_PHOTOS_FROM', 'w').write(APP + '\n')
if PB: open(B + '/data/SHARED_DATA_FROM', 'w').write(APP + '\n')
# ---------- data ----------
load = lambda d, pat: {k: v for f in sorted(glob.glob(os.path.join(d, pat))) for k, v in json.load(open(f)).items()}
T, X, H = load(TD, '*-taxa*.json'), load(XD, '*-extra-*.json'), load(HD, '*-taxa*.json')
core = json.loads(subprocess.check_output(['node', '-e', f"const vm=require('vm'),fs=require('fs');const c={{}};c.window=c;vm.createContext(c);vm.runInContext(fs.readFileSync('{A}/data/core.js','utf8'),c);console.log(JSON.stringify({{sp:c.SB.sp,hp:c.SB.hp}}))"], text=True))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
LAB = {'LEAST_CONCERN': 'Least Concern (LC)', 'NEAR_THREATENED': 'Near Threatened (NT)', 'VULNERABLE': 'Vulnerable (VU)', 'ENDANGERED': 'Endangered (EN)', 'CRITICALLY_ENDANGERED': 'Critically Endangered (CR)',
       'NOT_EVALUATED': 'Not Evaluated (NE)', 'DATA_DEFICIENT': 'Data Deficient (DD)', 'EXTINCT': 'Extinct (EX)', 'EXTINCT_IN_THE_WILD': 'Extinct in the Wild (EW)'}
species = lambda n: len((n or '').split()) >= 2
def current(x, k):      # (current name or '' when unchanged, author, status, known at species level?)
    if x.get('col_match') == 'ambiguous': return '', '', 'the name of several species', False
    if x.get('col_match') in ('higherrank', 'none', 'error') and not species(x.get('accepted') or x.get('col_name')): return '', '', 'not found (only the genus)', False
    a = norm(x.get('accepted') or (x.get('col_name') if x.get('col_status') == 'accepted' else '') or '')
    if not species(a): return '', '', x.get('col_status') or 'not found', False
    return ('' if a.lower() == k.lower() else a), x.get('accepted_author') or x.get('col_author') or '', x.get('col_status') or '', True
up, rows, fam, used = {}, [], collections.defaultdict(collections.Counter), {}
for r in core['sp']:
    k = norm(f'{r[2]} {r[3]}'); x = T.get(k[0].upper() + k[1:])
    if not x: raise SystemExit('not looked up: ' + k)
    acc, au, st, ok = current(x, k); f = x.get('family') or ''
    e = X.get(x.get('dna_name') or '') if ok else None
    up[str(r[0])] = [acc, au, st, f, LAB.get(x.get('iucn'), '') if ok else '', x.get('dna_name') or '' if ok else '']
    if ok and f: fam[r[1].lower()][f] += 1
    if e:
        n = e.get('ncbi') or {}
        used[x['dna_name']] = {'s': e.get('syn') or [], 'c': e.get('cm') or [], 'n': [n.get(m, 0) for m in ('all', 'COI', '16S', 'EF1a', 'wingless')], 'nn': e.get('ncbi_name') or x['dna_name'], 'b': e.get('bold'), 'd': e.get('checked')}
    n = (e or {}).get('ncbi') or {}
    rows.append([k, r[1], acc or k, st, f, up[str(r[0])][4], n.get('all', ''), n.get('COI', ''), n.get('16S', ''), n.get('EF1a', ''), n.get('wingless', ''), (e or {}).get('bold', ''), len((e or {}).get('syn') or []), '; '.join(f'{a}: {b}' for a, b, _ in (e or {}).get('cm') or [])])
now = {f.lower() for c in fam.values() for f in c}; fams = {}
for f, c in fam.items():
    top, n = c.most_common(1)[0]
    if f not in now and f != '-' and n / sum(c.values()) >= .6: fams[f] = top
hp = {}
for v in core['hp'].values():
    for p in v:
        k = norm(p[0] if PB else f'{p[0]} {p[1]}'); x = H.get(k)
        if x: a = current(x, k)[0]; hp.update({k.lower(): ' '.join(a.split())} if a else {})
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
open(B + '/data/updates.js', 'w', encoding='utf-8').write('SB.up=' + js({'sp': up, 'fam': fams, 'hp': hp}) + ';\n')
open(B + '/data/extra.js', 'w', encoding='utf-8').write('SB.ex=' + js(used) + ';\n')
with open(f'apps/{APP}-2/name-changes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Name in the program', 'Family in the program', 'Name now (Catalogue of Life)', 'Catalogue of Life status of the program name', 'Family now', 'IUCN Red List now', 'GenBank sequences', 'COI', '16S', 'EF-1a', 'wingless', 'BOLD public barcode records', 'Synonyms now', 'Common names now']); w.writerows(rows)
print(APP, len(up), 'butterflies;', sum(1 for v in up.values() if v[0]), 'with another current name;', sum(1 for v in up.values() if v[2].startswith('not found')), 'known only to genus;', dict(fams), 'families renamed;', len(hp), 'host plants renamed;',
      len(used), 'with details;', sum(bool(v['s']) for v in used.values()), 'synonyms;', sum(bool(v['c']) for v in used.values()), 'common names;', sum(v['n'][1] > 0 for v in used.values()), 'COI;', dict(collections.Counter(v[4] for v in up.values())))
# ---------- page ----------
s = open(A + '/index.html', encoding='utf-8').read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, ('patch point', s.count(a), a[:90]); s = s.replace(a, b)
name = 'Pathanga Bharathi' if PB else 'Sahyadri Pathanga'
R(f'<title>{name}</title>', f'<title>{name} – Version 2</title>')
s, k = re.subn(r"const VERSION = '1\.[0-9.]+';", f"const VERSION = '{ver}';", s); assert k == 1
R('<span id="ver"></span></div></div>', '<span id="ver"></span></div><div style="font-weight:400;font-size:12px">Names in brackets: Catalogue of Life (2026) &middot; IUCN Red List, synonyms, common names and DNA records added</div></div>')
R("$('ver').textContent = 'Version ' + VERSION;", "$('ver').textContent = 'Version 2 (' + VERSION + ')';")
COMMON = r"""// ---------- Version 2: today's names, status, synonyms, common names and DNA barcodes ----------
const NOWC = new Map(), NOWF = new Map(), NOWN = new Map();
function initUpdates() {
  if (!SB.up) return;
  for (const [f, now] of Object.entries(SB.up.fam)) NOWF.set(f, now);
  for (const r of SB.sp) { const u = SB.up.sp[r[0]]; if (!u) continue; NOWN.set(r[0], u); if (u[0]) NOWC.set((r[2] + ' ' + r[3]).toLowerCase(), u[0]); }
  for (const [h, now] of Object.entries(SB.up.hp)) if (!NOWC.has(h)) NOWC.set(h, now);
}
function LABEL(t) { const k = String(t).trim().replace(/\s+/g, ' ').toLowerCase(); const c = NOWC.get(k) || NOWF.get(k); return c && c.toLowerCase() !== k ? `${t} (${c})` : t; }
async function loadExtra(D) { D.ex = null; const u = NOWN.get(+D.key); if (!u || !u[5]) return; try { await loadJs('data/extra.js'); D.ex = SB.ex[u[5]] || null; } catch (e) { /* the page still opens without the extra details */ } }
const v2box = (l, t, w, h, html) => pos(el('div', { class: 'abs v2x', style: { background: 'rgba(255,255,255,.94)', border: '1px solid #7d0000', font: '12px/17px var(--arial)', color: '#202020', overflow: 'auto', padding: '6px 9px', boxSizing: 'border-box', whiteSpace: 'normal' } }, html), l, t, w, h);
function nowCard(D) {
  const lnk = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:#00e">${t}</a>`;
  if (D.kind === 'F') { const f = NOWF.get(String(D.key).toLowerCase()); return `<b>Family in the program:</b> ${esc(String(D.key).toUpperCase())}<br><b>Family now (Catalogue of Life 2026):</b> ${f ? esc(f) : 'unchanged'}`; }
  if (D.kind === 'G') return `<b>Genus:</b> <i>${esc(D.key)}</i> &middot; the current names of its species are shown in brackets in the lists.`;
  const u = NOWN.get(+D.key), nm = D.row[2] + ' ' + D.row[3], x = D.ex; if (!u) return '';
  let h = `<b>Name in the program:</b> <i>${esc(nm)}</i><br><b>Catalogue of Life (2026):</b> ` + (u[5] ? `<i>${esc(u[0] || nm)}</i> ${esc(u[1])} [${esc(u[0] ? (u[2] === 'accepted' ? 'accepted' : 'the program\'s name is a ' + u[2]) : u[2])}]` : (/several/.test(u[2]) ? 'this name has been given to several species, so the author is needed to say which one is meant' : 'this spelling is not known there at species level'));
  if (u[3]) h += `<br><b>Family now:</b> ${esc(u[3])}`;
  h += `<br><b>IUCN Red List now:</b> ${esc(u[4] || 'not assessed / not found')}`;
  if (x) { const g = t => 'https://www.ncbi.nlm.nih.gov/nuccore/?term=' + encodeURIComponent('"' + x.nn + '"[Organism]' + (t ? ' AND ' + t : ''));
    h += `<br><b>DNA barcodes</b> (GenBank${x.nn !== u[5] ? ', filed as <i>' + esc(x.nn) + '</i>' : ''}; checked ${esc(x.d || '')}): ${lnk(g(''), x.n[0] + ' sequences')} &middot; COI ${lnk(g('(COI[All Fields] OR COX1[All Fields] OR CO1[All Fields])'), x.n[1])} &middot; 16S ${lnk(g('16S[All Fields]'), x.n[2])} &middot; EF-1a ${lnk(g('"elongation factor 1 alpha"[All Fields]'), x.n[3])} &middot; wingless ${lnk(g('wingless[All Fields]'), x.n[4])}`
      + `<br><b>BOLD Systems:</b> ${x.b == null ? 'not found' : x.b + ' public barcode records'} &middot; ${lnk('https://portal.boldsystems.org/result?query=' + encodeURIComponent(u[5] + '[tax]'), 'open in BOLD')}`; }
  else h += '<br><b>DNA:</b> not looked up (the name is not known at species level)';
  return h;
}
function synNow(D) {
  const u = NOWN.get(+D.key), x = D.ex; let h = `<div style="font:bold 12px var(--arial);color:#7d0000;margin-bottom:4px">Synonyms now &ndash; Catalogue of Life (2026)</div>`;
  if (!x) return h + 'The name is not known to the Catalogue of Life at species level, so it has no synonyms there.';
  h += `<div style="margin-bottom:4px"><b>Accepted name:</b> <i>${esc(u[0] || D.row[2] + ' ' + D.row[3])}</i> ${esc(u[1] || '')}</div>`;
  return h + (x.s.length ? x.s.map(([n, a, k]) => `<div>${k === 'homotypic' ? '&equiv;' : k === 'misapplied' ? '&ne;' : '='} <i>${esc(n)}</i> ${esc(a)}${k === 'misapplied' ? ' (misapplied)' : ''}</div>`).join('') + `<div style="margin-top:6px;color:#555;font-size:11px">&equiv; same type &nbsp; = different type &middot; ${x.s.length} name${x.s.length === 1 ? "" : "s"}</div>` : 'No synonyms are listed.');
}
function cmNow(D) {
  const x = D.ex; let h = `<div style="font:bold 12px var(--arial);color:#7d0000;margin-bottom:4px">Common names now &ndash; GBIF (2026)</div>`, last = '';
  if (!x || !x.c.length) return h + 'No common names in English or the languages of India are recorded there today for this butterfly.';
  for (const [l, n, src] of x.c) { if (l !== last) { h += `<div style="margin-top:4px;color:#008080;font-weight:bold">${esc(l)}</div>`; last = l; } h += `<div title="${esc(src)}">${esc(n)}</div>`; }
  return h + `<div style="margin-top:6px;color:#555;font-size:11px">${x.c.length} name${x.c.length === 1 ? "" : "s"}</div>`;
}
"""
if PB:
    R("const SHARED = /^$/,", "const SHARED = /^(data\\/(d|g)\\/|img\\/photos\\/)/,")
    R("const LABEL = t => t;", COMMON)
    R("`Digitized Inventory of ${D.name} in entire India`", "`Digitized Inventory of ${LABEL(D.name)} in entire India`")
    R("D.imgs = SB.im[r[7].toLowerCase()] || []; }", "D.imgs = SB.im[r[7].toLowerCase()] || []; await loadExtra(D); }")
    R("  v.forEach((t, i) => B.append(pos(el('div', { class: 'hval' }, esc(t)), 557, 200 + 48 * i)));\n}", "  v.forEach((t, i) => B.append(pos(el('div', { class: 'hval' }, esc(i === 5 ? LABEL(t) : t)), 557, 200 + 48 * i)));\n  B.append(v2box(300, 486, 766, 150, nowCard(D)));\n}")
    R("`${esc(nm)}&nbsp; [${STLAB[D.row[6]]}]`", "`${esc(LABEL(nm))}&nbsp; [${STLAB[D.row[6]]}]`")
    R("p.textContent = o ? '-' : '+'; };\n}", "p.textContent = o ? '-' : '+'; };\n  B.append(v2box(1058, 39, 300, 466, synNow(D)));\n}")
    R("join(' ; '))).join('<br>'); };\n}", "join(' ; '))).join('<br>'); };\n  B.append(v2box(10, 9, 326, 530, cmNow(D)));\n}")
    R("loadJs('data/core.js').then(() => { initData(); busy(false); })", "loadJs('data/core.js').then(() => loadJs('data/updates.js')).then(() => { initData(); initUpdates(); busy(false); })")
else:
    R("const d = (dir || 'img/photos/'); img.onerror", "const d = (WEBCOPY && !dir ? REMOTE : '') + (dir || 'img/photos/'); img.onerror")
    R("img.src = REMOTE + d + encodeURIComponent(file)", "img.src = REMOTE + (dir || 'img/photos/') + encodeURIComponent(file)")
    R("// ---------- list boxes and the four-list panel ----------", COMMON + "\n// ---------- list boxes and the four-list panel ----------")
    R("""style="top:${i * RH}px">${esc(items[i])}</div>`;""", """style="top:${i * RH}px">${esc(LABEL(items[i]))}</div>`;""")
    R("loadJs('data/maps.js')]).then(initData)", "loadJs('data/maps.js')]).then(() => loadJs('data/updates.js')).then(() => { initData(); initUpdates(); })")
    R("D.hp = SB.hp[key] || []; }", "D.hp = SB.hp[key] || []; await loadExtra(D); }")
    R("in ${esc(CTX)}`;", "${NOWC.has(D.name.toLowerCase()) || NOWF.has(D.name.toLowerCase()) ? ' (' + esc(NOWC.get(D.name.toLowerCase()) || NOWF.get(D.name.toLowerCase())) + ')' : ''} in ${esc(CTX)}`;")
    R("}, esc(v)), 358, 240 + 31 * i, 233, 24)); });\n}", "}, esc(v)), 358, 240 + 31 * i, 233, 24)); });\n  B.append(v2box(120, 470, 784, 150, nowCard(D)));\n}")
    R("bar(B, list.length ? list[i][2] : D.name, 2);", "bar(B, LABEL(list.length ? list[i][2] : D.name), 2);")
    R("  t.innerHTML = h;\n}\nfunction tabCm", "  t.innerHTML = h;\n  B.append(v2box(18, 386, 530, 300, synNow(D)));\n}\nfunction tabCm")
    R("No common names</td></tr>');\n}", "No common names</td></tr>');\n  if (D.kind === 'S') B.append(v2box(10, 10, 326, 670, cmNow(D)));\n}")
R("</style>", "/* Version 2: names with the current name in brackets are longer, so the lists can also be moved sideways */\n.lb{overflow-x:auto!important}.lb .row{right:auto;min-width:100%;box-sizing:border-box;overflow:visible}\n</style>", s.count("</style>")) if s.count("</style>") == 1 else None
if s.count("Version 2: names with the current name") == 0:
    i = s.index("</style>"); s = s[:i] + "/* Version 2: names with the current name in brackets are longer, so the lists can also be moved sideways */\n.lb{overflow-x:auto!important}.lb .row{right:auto;min-width:100%;box-sizing:border-box;overflow:visible}\n" + s[i:]
R("a.map(x => `<option>${esc(x)}</option>`)", "a.map(x => `<option value=\"${esc(x)}\">${esc(LABEL(x))}</option>`)")
open(B + '/index.html', 'w', encoding='utf-8').write(s)
