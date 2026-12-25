"""Data and pages of the three one-window programs: Bird Search, Cluster, Biological Diversity.
usage: python3 .github/tools/mini_apps.py <folder with 'bird search', cluster, 'Av Index'> <xlsx.full.min.js>"""
import csv, io, json, os, re, struct, subprocess, sys, shutil
S, X = sys.argv[1:3]; J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
def mdb(f, t): return list(csv.DictReader(io.StringIO(subprocess.run(['mdb-export', f'{S}/{f}', t], capture_output=True, text=True).stdout)))
def page(app, title, data, code, extra=''):
    W = f'apps/{app}/web'; os.makedirs(W + '/ui', exist_ok=True)
    for f in ('mini.css', 'mini.js'): shutil.copy(f'.github/tools/mini/{f}', W)
    shutil.copy('apps/cyber-taxonomy/web/classic.js', W)
    if data is not None: open(W + '/data.js', 'w', encoding='utf-8').write(data)
    v = json.load(open(f'apps/{app}/release.json'))['version']
    open(W + '/index.html', 'w', encoding='utf-8').write(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n<link rel="icon" href="ui/icon16.png">\n<link rel="stylesheet" href="mini.css">\n</head>\n<body>\n<script src="classic.js"></script>\n<script src="data.js"></script>\n{extra}<script src="mini.js"></script>\n<script>\nconst VERSION = \'{v}\';\n{code.strip()}\nconst READY = true;\n</script>\n</body></html>\n')
# ---------------------------------------------------------------- Bird Search
F = 'bird search/db1.mdb'; d = open(f'{S}/bird search/Form1.frx', 'rb').read(); b = open(f'{S}/bird search/Form1.frm', encoding='latin1').read()
n1 = lambda s: re.sub(r'\s+', ' ', s.lower().replace('color', 'colour').replace('majenta', 'magenta')).strip()
att = {n1(a['attribute']): a['attribute_id'] for a in mdb(F, 'm_attribute')}; st = {(s['attribute_id'], n1(s['attribute_state'])): s['attribute_state_id'] for s in mdb(F, 'm_attribute_states')}
lab = {int(i): c for c, i in re.findall(r'Begin VB\.Label Label1\s+Caption\s+=\s+"([^"]*)".*?Index\s+=\s+(\d+)', b, re.S)}; pos = {}; box = [None] * 20
for m in re.finditer(r'Begin VB\.(Label Label1|ComboBox Combo1)(.*?)\n   End', b, re.S): g = lambda k: int(re.search(k + r'\s+=\s+(\d+)', m[2])[1]); pos[m[1][:5], g('Index')] = [round(g(k) / 15) for k in ('Left', 'Top', 'Width')]
for m in re.finditer(r'Begin VB\.ComboBox Combo1(.*?)\n   End', b, re.S):
    i = int(re.search(r'Index\s+=\s+(\d+)', m[1])[1]); p = int(re.search(r'\bList\s+=\s+"Form1\.frx":([0-9A-F]+)', m[1])[1], 16); n = struct.unpack('<H', d[p:p + 2])[0]; p += 4; L = []
    for _ in range(n): k = struct.unpack('<H', d[p:p + 2])[0]; L.append(d[p + 2:p + 2 + k].decode('latin1')); p += 2 + k
    a = att[n1(lab[i])]; box[i] = [lab[i], *pos['Label', i], *pos['Combo', i], L, [0] + [int(st[a, n1(x)]) for x in L[1:]]]
sp = {s['sp_id']: s['sci name'] for s in mdb(F, 'sp_details')}; ids = sorted(sp, key=int); key = {}
for k in mdb(F, 'sp_key'):
    if k['sp_id'] in sp and k['val']: key.setdefault(int(k['attribute_state_id']), []).append([ids.index(k['sp_id']), float(k['val'])])
page('bird-search', 'Bird Search', 'window.BS=' + J({'box': box, 'sp': [re.sub(r'\s+', ' ', sp[i]).strip() for i in ids], 'key': key}) + ';\n', r'''
const W = mini('Bird Search', 601, 478, 1.45, 'Bird Search', VERSION), C = BS.box.map((b, i) => { T(W, b[1], b[2] + 3, b[3], 14, b[0], 'text-align:center;white-space:nowrap'); return combo(W, b[4], b[5], b[6], 'c' + i, b[7]); }); C.forEach(c => c.set('Unknown'));
const list = el('div', box(320, 296, 273, 173), W, 'sunk lst'); list.id = 'list';
// the weights of the chosen states are added up for each bird; the three highest sums are listed
function ranking() { const sum = new Map(); C.forEach((c, i) => { const k = BS.box[i][7].indexOf(c.text); if (k > 0) (BS.key[BS.box[i][8][k]] || []).forEach(([s, v]) => sum.set(s, (sum.get(s) || 0) + v)); });
  const g = new Map(); for (const [s, v] of sum) { const r = +v.toPrecision(12); (g.get(r) || g.set(r, []).get(r)).push(BS.sp[s]); } return [...g].sort((a, b) => b[0] - a[0]).slice(0, 3).map(x => [...new Set(x[1])].sort((a, b) => a.toLowerCase() < b.toLowerCase() ? -1 : 1)); }
B(W, 376, 256, 81, 33, 'Search', () => { const r = ranking(); if (!r.length) { list.textContent = ''; return msg(C.every(c => c.text === 'Unknown') ? 'Choose at least one character.' : 'No bird in the database has this character.', 'Bird Search'); } list.innerHTML = r.flat().map(n => `<div class="row">${esc(n)}</div>`).join(''); list.scrollTop = 0; }, 'search');
B(W, 464, 256, 81, 33, 'Clear', () => { C.forEach(c => c.set('Unknown')); list.textContent = ''; }, 'clear');
list.addEventListener('click', e => { const r = e.target.closest('.row'); if (r) { list.querySelectorAll('.sel').forEach(x => x.classList.remove('sel')); r.classList.add('sel'); } });
''')
print('Bird Search', len(ids), 'birds', sum(map(len, key.values())), 'weights')
# ---------------------------------------------------------------- Cluster
sp = {}
for r in mdb('cluster/cluster.mdb', 'species'): sp.setdefault(r['SpeciesName'].lower(), [r['SpeciesName'], []])[1].append([int(r['ROW_NO']), int(r['COL_NO'])])
o = [sp[k] for k in sorted(sp)]
for x in o: x[1] = [y for p in sorted(x[1]) for y in p]
page('cluster', 'Cluster', 'window.CLU=' + J(o) + ';\n', r'''
// the squares of one species, joined to clusters in the order of the original program
function clusters(flat) { let t = []; for (let i = 0; i < flat.length; i += 2) t.push([flat[i], flat[i + 1], false]); const out = [];
  while (t.length) { t[0][2] = true; let c = 1; for (;;) { const a = t.find(x => x[2]); if (!a) break; for (const x of t) if (!x[2] && (x[0] === a[0] || x[0] === a[0] + 1) && Math.abs(x[1] - a[1]) <= 1) { x[2] = true; c++; } t = t.filter(x => x !== a); } out.push(c); } return out; }
const W = mini('Cluster', 391, 283, 1.8, 'Cluster', VERSION), names = CLU.map(x => x[0]); let all = true, rows = [];
const dot = (y, t, id, on) => { const e = el('div', box(24, y, 170, 33) + 'display:flex;align-items:center;gap:4px', W, 'abs'); e.id = id; e.innerHTML = `<svg width="13" height="13"><circle cx="6.5" cy="6.5" r="5.5" fill="#fff" stroke="#606060"/><circle class="d" cx="6.5" cy="6.5" r="2.3"/></svg><span>${t}</span>`; e.addEventListener('click', () => { closeDrop(); all = on; draw(); }); return e; };
const o1 = dot(24, 'All species', 'all', true), o2 = dot(80, 'Select species', 'one', false), C = combo(W, 24, 152, 233, 'sp', names, true), note = T(W, 16, 208, 360, 33, 'Results are stored in cluster.xls', 'font:bold 13px/16px Arial;display:none'); note.id = 'note';
const draw = () => { o1.querySelector('.d').style.display = all ? '' : 'none'; o2.querySelector('.d').style.display = all ? 'none' : ''; C.e.style.display = all ? 'none' : ''; }; draw();
const avg = (a, b) => String(+(a / b).toPrecision(15));
B(W, 240, 48, 129, 41, 'Process', () => { let l = CLU; if (!all) { C.leave(); l = CLU.filter(x => x[0].toLowerCase() === C.text.trim().toLowerCase()); if (!l.length) return msg('Select a species from the list.', 'Cluster'); }
  rows = l.map(x => { const c = clusters(x[1]), t = c.reduce((a, b) => a + b, 0); return [x[0], ', ' + c.join(', '), c.length, t, avg(t, c.length)]; }); note.style.display = ''; msg('over', 'Cluster', results); }, 'process', 'font-size:16px');
const HEAD = ['speciesname', 'grid', 'num1', 'tot1', 'avg1'];
// the table that the original wrote to C:\cluster.xls
function results() { document.getElementById('res')?.remove(); const r = el('div', 'inset:0;z-index:8000;background:#d4d0c8', stage, 'abs'); r.id = 'res'; const c = el('div', 'padding-left:6px', r, 'cap'); c.textContent = `cluster.xls  –  ${rows.length} species`;
  const a = el('div', box(10, 28, 1004, 690), r, 'sunk lst'); a.innerHTML = `<table id="tab"><tr>${HEAD.map((h, i) => `<th title="${['species', 'number of squares in each cluster', 'number of clusters', 'number of squares', 'average size of a cluster'][i]}">${h}</th>`).join('')}</tr>${rows.map(x => '<tr>' + x.map(v => `<td>${esc(v)}</td>`).join('') + '</tr>').join('')}</table>`;
  B(r, 10, 728, 170, 32, 'Save cluster.xls', () => save('cluster.xls', XLSX.write((w => { XLSX.utils.book_append_sheet(w, XLSX.utils.aoa_to_sheet([HEAD, ...rows.map(x => [x[0], x[1], x[2], x[3], +x[4]])]), 'Sheet1'); return w; })(XLSX.utils.book_new()), {bookType: 'xls', type: 'array'}), 'application/vnd.ms-excel'), 'save'); B(r, 190, 728, 170, 32, 'Copy the table', async e => { const t = [HEAD, ...rows].map(x => x.join('\t')).join('\n'); try { await navigator.clipboard.writeText(t); e.textContent = 'Copied'; } catch (x) { e.textContent = 'Not allowed here'; } setTimeout(() => { e.textContent = 'Copy the table'; }, 1500); }, 'copy'); B(r, 924, 728, 90, 32, 'Close', () => r.remove(), 'resclose'); }
document.head.insertAdjacentHTML('beforeend', '<style>#tab{border-collapse:collapse;font:12px/15px Arial;user-select:text;-webkit-user-select:text}#tab th{position:sticky;top:0;background:#d4d0c8}#tab td,#tab th{border:1px solid #a0a0a0;padding:1px 5px;text-align:left;vertical-align:top}#tab td:nth-child(1){white-space:nowrap}#tab td:nth-child(2){max-width:560px;overflow-wrap:anywhere}#tab td:nth-child(n+3){text-align:right}</style>');
''', '<script src="xlsx.js"></script>\n'); shutil.copy(X, 'apps/cluster/web/xlsx.js')
print('Cluster', len(o), 'species', sum(len(x[1]) for x in o) // 2, 'squares')
# ---------------------------------------------------------------- Biological Diversity
R = ['genus', 'family', 'order', 'subclass', 'class', 'phyllum']; dic = {}; idx = lambda v: dic.setdefault(v, len(dic)); m = {}
for r in mdb('Av Index/biology.mdb', 'species master'): m.setdefault(r['species'], []).append([idx(r[c]) for c in R])
flat = [[k, *[x for v in {tuple(y) for y in m[k]} for x in v]] for k in sorted(m, key=str.lower)]
page('biological-diversity', 'Biological Diversity', 'window.BD=' + J({'w': list(dic), 'sp': flat}) + ';\n', r'''
const W = mini('Biological diversity', 707, 490, 1.4, 'Biological Diversity', VERSION); let DATA = null;
T(W, 8, 16, 690, 25, 'Inputs are considered only in excel sheet with only two columns . First being species name and second being count.', 'font:13px/16px Arial;white-space:nowrap;letter-spacing:-.1px'); T(W, 56, 40, 577, 25, ' IMP : Captions should be given as Species and Count respectively .', 'font:bold 16px/19px Arial');
const box1 = el('div', box(392, 80, 297, 33) + 'font:12px/28px Arial;padding:0 4px;overflow:hidden;white-space:nowrap;color:#404040', W, 'sunk'), list = el('div', box(120, 224, 425, 224) + 'font:15px/19px Arial;user-select:text;-webkit-user-select:text;display:none', W, 'sunk lst'), file = el('input', 'display:none', W); box1.id = 'file'; list.id = 'list'; file.type = 'file'; file.id = 'pick'; file.accept = '.xls,.xlsx,.csv,.ods';
el('div', box(290, 118, 28, 44), W, 'abs').innerHTML = '<svg width="28" height="44"><path d="M14 0v40M2 28l12 12 12-12" stroke="#000" stroke-width="3" fill="none"/></svg>';
B(W, 248, 80, 137, 41, 'Select Data', () => { list.style.display = 'none'; file.value = ''; file.click(); }, 'select', 'font:24px/28px Arial'); B(W, 248, 168, 137, 41, 'Process', process, 'process', 'font:24px/28px Arial');
file.addEventListener('change', async () => { const f = file.files[0]; if (!f) return; try { const b = XLSX.read(await f.arrayBuffer(), {raw: true}), s = b.Sheets[b.SheetNames.find(n => /^sheet1$/i.test(n)) || b.SheetNames[0]], a = XLSX.utils.sheet_to_json(s, {header: 1, blankrows: false}); const h = (a[0] || []).map(x => String(x ?? '').trim().toLowerCase()), i = h.indexOf('species'), j = h.indexOf('count'); if (i < 0 || j < 0) return msg('The first row of the sheet must have the captions Species and Count.', 'Biological diversity');
    const bad = [], rows = []; a.slice(1).forEach((r, n) => { const s = String(r[i] ?? '').trim(), c = r[j]; if (!s && (c === undefined || c === '')) return; const v = typeof c === 'number' ? c : parseFloat(String(c ?? '').replace(',', '')); if (!s || !isFinite(v) || v < 0) bad.push(n + 2); else if (v > 0) rows.push([s, v]); }); if (bad.length) return msg(`Row ${bad.slice(0, 5).join(', ')}${bad.length > 5 ? ' …' : ''}: a species name and a count are needed.`, 'Biological diversity'); if (!rows.length) return msg('The sheet has no species with a count.', 'Biological diversity'); DATA = rows; box1.textContent = f.name; } catch (e) { msg('This file could not be read. Save it as an Excel file (.xls or .xlsx) and try again.', 'Biological diversity'); } });
const MAS = new Map(BD.sp.map(r => [r[0].toLowerCase(), r]));
// how far apart two species stand: 1 same genus, 2 same family, 3 same order, 4 same subclass, 5 same class, 6 same phylum, 7 none of these
const apart = (a, b) => { let c = 7; for (let k = 6; k >= 1 && a[k] === b[k]; k--) c = k; return c; };
function indices(rows) { const N = rows.reduce((a, r) => a + r[1], 0), P = rows.map(r => r[1] / N), S = rows.length, f = x => String(+x.toPrecision(15)), sum = g => P.reduce((a, p) => a + g(p), 0), out = [];
  out.push("Margalef's diversity index = " + f((S - 1) / Math.log(N)), "Menhinick's index = " + f(S / Math.sqrt(N)), 'Ber-Park diversity index = ' + f(Math.max(...rows.map(r => r[1])) / N), "Simpson's Index = " + f(sum(p => p * p)), "Shannon's Index(natural log) = " + f(-sum(p => p * Math.log(p))), "Shannon's Index(10th base) = " + f(-sum(p => p * Math.log10(p))));
  const L = [], seen = new Set(); rows.forEach((r, i) => { const m = MAS.get(r[0].toLowerCase()), k = r[0].toLowerCase() + '|' + P[i]; if (m && !seen.has(k)) { seen.add(k); for (let q = 1; q < m.length; q += 6) L.push([m[0], ...m.slice(q, q + 6), P[i]]); } }); let A = 0; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (L[i][0] !== L[j][0]) A += apart(L[i], L[j]) * L[i][7] * L[j][7]; if (L.length) out.push('Avalanche Index = ' + f(A)); const no = rows.filter(r => !MAS.has(r[0].toLowerCase())).map(r => r[0]); return {out, no, L}; }
function process() { if (!DATA) return msg('Enter the file', 'Biological diversity'); const r = indices(DATA); list.style.display = ''; list.innerHTML = r.out.map(t => `<div class="row">${esc(t)}</div>`).join('') + (r.no.length ? `<div class="row" id="nolist" style="font:11px/14px Arial;white-space:normal;width:auto;color:#800000;margin-top:6px">Not in the list of ${BD.sp.length.toLocaleString('en')} plants of the program, so left out of the Avalanche Index: ${esc(r.no.slice(0, 30).join(', '))}${r.no.length > 30 ? ' and ' + (r.no.length - 30) + ' more' : ''}</div>` : ''); }
''', '<script src="xlsx.js"></script>\n'); shutil.copy(X, 'apps/biological-diversity/web/xlsx.js')
print('Biological Diversity', len(flat), 'species', len(dic), 'names')
