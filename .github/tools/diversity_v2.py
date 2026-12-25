"""Version 2 of Biological Diversity: simple_v2.py (names layer), and a species in the user's sheet is also found under its name of
2026 (Catalogue of Life) or one of that name's synonyms, so it counts in the Avalanche Index.
usage: python3 .github/tools/diversity_v2.py <taxa folder> <extra folder>"""
import sys, glob, json, os, subprocess, collections
TD, XD = sys.argv[1:3]; B = 'apps/biological-diversity-2/web'
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'simple_v2.py'), 'biological-diversity', TD, XD], check=True)
NOW = json.loads(open(B + '/now/names.js', encoding='utf-8').read()[len('window.NOW2026='):].rstrip().rstrip(';'))
X = {k: v for f in sorted(glob.glob(XD + '/*.json')) for k, v in json.load(open(f)).items() if isinstance(v, dict)}
master = {n.lower() for n in NOW}; to = collections.defaultdict(set)
for n, r in NOW.items():
    if r[2] in ('possible', 'not found', 'the name of several species'): continue
    acc = r[0] or n; to[acc.lower()].add(n)
    for s in (X.get(r[5]) or {}).get('syn') or []: to[s[0].lower()].add(n)
acc_of = lambda n: (NOW[n][0] or n).lower()      # several program names of one species today: any of them (same species)
alias = {a: sorted(m)[0] for a, m in to.items() if len({acc_of(n) for n in m}) == 1 and a not in master}
open(B + '/now/alias.js', 'w', encoding='utf-8').write('window.ALIAS2026=' + json.dumps(alias, ensure_ascii=False, separators=(',', ':')) + ';\n')
s = open(B + '/index.html', encoding='utf-8').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
R('<script src="now/now.js"></script>', '<script src="now/now.js"></script>\n<script src="now/alias.js"></script>')
R("const MAS = new Map(BD.sp.map(r => [r[0].toLowerCase(), r]));", "const MAS = new Map(BD.sp.map(r => [r[0].toLowerCase(), r])), ALIAS = window.ALIAS2026 || {}, look = n => MAS.get(n.toLowerCase()) || MAS.get((ALIAS[n.toLowerCase()] || '').toLowerCase());")
R("const m = MAS.get(r[0].toLowerCase()),", "const m = look(r[0]),")
R("const no = rows.filter(r => !MAS.has(r[0].toLowerCase())).map(r => r[0]); return {out, no, L}; }", "const no = rows.filter(r => !look(r[0])).map(r => r[0]), via = rows.filter(r => !MAS.has(r[0].toLowerCase()) && look(r[0])).map(r => r[0] + ' = ' + look(r[0])[0]); return {out, no, L, via}; }")
R("+ ' more' : ''}</div>` : ''); }", "+ ' more' : ''}</div>` : '') + (r.via.length ? `<div class=\"row\" id=\"vialist\" style=\"font:11px/14px Arial;white-space:normal;width:auto;color:#004000;margin-top:6px\">Found under their names of 2026 (Catalogue of Life) or a synonym: ${esc(r.via.slice(0, 30).join('; '))}${r.via.length > 30 ? ' and ' + (r.via.length - 30) + ' more' : ''}</div>` : ''); }")
open(B + '/index.html', 'w', encoding='utf-8').write(s); print('aliases', len(alias))
