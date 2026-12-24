#!/usr/bin/env python3
"""Makes or refreshes the desktop parts of an app's Version 2 (everything except web/) from its Version 1.
usage: python3 .github/tools/scaffold_v2.py <v1 folder> <"Title"> <FileBase> <port> <version>"""
import sys, os, shutil, json, re
v1, title, base, port, ver = sys.argv[1:6]; A, B = f'apps/{v1}', f'apps/{v1}-2'; low = base.lower()
for d in ('src-tauri', 'windows'):
    shutil.rmtree(f'{B}/{d}', ignore_errors=True); shutil.copytree(f'{A}/{d}', f'{B}/{d}')
for f in ('package.json', 'app-icon.png'): shutil.copy(f'{A}/{f}', f'{B}/{f}')
v = ','.join(ver.split('.')) + ',0'
for root, _, fs in list(os.walk(f'{B}/src-tauri')) + list(os.walk(f'{B}/windows')) + [(B, [], ['package.json'])]:
    for f in fs:
        p = os.path.join(root, f)
        try: s = open(p, encoding='utf-8').read()
        except UnicodeDecodeError: continue
        n = s.replace(title + ' 2', title).replace(base + '2', base)
        n = n.replace(title, title + ' 2').replace(base, base + '2').replace(v1, v1 + '-2').replace(low, low + '2')
        n = re.sub(r'"version": "[\d.]+"', f'"version": "{ver}"', n); n = re.sub(r'(?m)^version = "[\d.]+"', f'version = "{ver}"', n)
        n = re.sub(r'(FILEVERSION|PRODUCTVERSION) [\d,]+', rf'\1 {v}', n); n = re.sub(r'("(?:File|Product)Version", ")[\d.]+"', rf'\g<1>{ver}"', n)
        n = re.sub(r'const port = "\d+"', f'const port = "{port}"', n)
        if f == 'app.manifest': n = re.sub(r'(name="IBINApps[^"]+" version=")[\d.]+', r'\g<1>2.0.0.0', n)
        if f == 'tauri.conf.json': n = n.replace(f'"title": "{title} 2"', f'"title": "{title} – Version 2"')
        if n != s: open(p, 'w', encoding='utf-8').write(n)
print(B, 'desktop parts ready')
