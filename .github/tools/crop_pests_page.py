#!/usr/bin/env python3
"""Crop Pests, Natural Enemies & Pollinators as a program of its own, built from Jeeva Sampada's module, so a fix reaches both.
Pictures and web pages are shared with Jeeva Sampada (from the program's folder when they are there, otherwise from the IBIN site).
usage: python3 .github/tools/crop_pests_page.py"""
import os, json, shutil, glob, re
J, OUT = 'apps/jeeva-sampada/web', 'apps/crop-pests/web'; SRC = J + '/croppest'
BIGD = ['Documents', 'Pollinators', 'natural enemies images', 'pest images', 'pollinator images', 'vector images']
ver = json.load(open('apps/crop-pests/release.json'))['version']; s = open(SRC + '/index.html', encoding='utf-8').read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, ('patch point', s.count(a), a[:80]); s = s.replace(a, b)
R('href="../ui/icon.png"', 'href="ui/icon.png"'); R('src="../classic.js"', 'src="classic.js"')
R('<script src="pages.js"></script>', '<script src="pages.js"></script>\n<script src="ui/layout.js"></script>')
R("fetch(U + 'layout.json').then(r => r.json()).then(j => { LAY = j; start(); });", f"""// a program of its own, version {ver}
const VERSION = '{ver}', SHARED_WEB = 'https://sachinrosario.github.io/ibin-apps/jeeva-sampada/croppest/';   // pictures and web pages shared with Jeeva Sampada
let BIGBASE = '', CREDIT = null;
const BIG = p => BIGBASE + p.split('/').map(encodeURIComponent).join('/');
function quitApp() {{ try {{ window.close(); }} catch (e) {{}} setTimeout(() => {{ document.body.innerHTML = '<div style="position:fixed;inset:0;background:#000;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;font:20px Arial"><div>The program is closed. You can close this window.</div><button style="font:16px Arial;padding:4px 16px" onclick="location.reload()">Open it again</button></div>'; }}, 250); }}
addEventListener('DOMContentLoaded', () => {{ LAY = window.CP_LAYOUT;
  if (/github\\.io$/.test(location.hostname)) {{ BIGBASE = SHARED_WEB; start(); return; }}
  const p = new Image(); p.onload = () => start(); p.onerror = () => {{ BIGBASE = SHARED_WEB; start(); }}; p.src = BIG('pest images/' + PD.pest_images.r[0][1]); }});""")
R("() => { location.href = '../index.html'; }, 'Close')", "() => quitApp(), 'Close')")
R("p.src = pics[i].split('/').map(encodeURIComponent).join('/');", "p.src = BIG(pics[i]);")
R("window.open(p.split('/').map(encodeURIComponent).join('/'), '_blank')", "window.open(BIG(p), '_blank')")
R("'bold 15px Arial,Helvetica,sans-serif', '#000', 'left');\n  addEventListener('click', closeMenu);", "'bold 15px Arial,Helvetica,sans-serif', '#000', 'left');\n  CREDIT = label(stage, 348, 745, 670, 20, 'Proprietary right holder - Dr. K.N. Ganeshaiah  \\u00b7  Updated in 2026 by Dr. Sachin A. Rosario  \\u00b7  Version ' + VERSION, 'bold 12px Arial,Helvetica,sans-serif', '#804000', 'left');\n  addEventListener('click', closeMenu);")
R("  cur = id; status.textContent = name(id);", "  cur = id; status.textContent = name(id); if (CREDIT) CREDIT.remove(), CREDIT = null;")
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/ui'); open(OUT + '/index.html', 'w', encoding='utf-8').write(s)
shutil.copy(J + '/classic.js', OUT)
for f in ('data.js', 'map.js', 'pages.js'): shutil.copy(f'{SRC}/{f}', OUT)
for f in glob.glob(SRC + '/ui/*'):
    if f.endswith('layout.json'): open(OUT + '/ui/layout.js', 'w', encoding='utf-8').write('window.CP_LAYOUT=' + open(f, encoding='utf-8').read().strip() + ';\n')
    else: shutil.copy(f, OUT + '/ui/')
shutil.copy('apps/crop-pests/app-icon.png', OUT + '/ui/icon.png')
open(OUT + '/SHARED_FOLDERS', 'w').write(''.join(f'jeeva-sampada/web/croppest/{d}\t{d}\n' for d in BIGD))
print('Crop Pests page written')
