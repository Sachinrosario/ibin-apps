#!/usr/bin/env python3
"""Desktop parts (Tauri for Mac/Ubuntu, Go launcher and installer for Windows) of a NEW app, copied from an existing one.
usage: python3 .github/tools/scaffold_app.py <from folder> <"From Title"> <FromBase> <new folder> <"New Title"> <NewBase> <port> <version> <icon.png>"""
import sys, os, shutil, re, subprocess
from PIL import Image
a, at, ab, b, bt, bb, port, ver, icon = sys.argv[1:10]; A, B = f'apps/{a}', f'apps/{b}'; os.makedirs(B, exist_ok=True)
for d in ('src-tauri', 'windows'): shutil.rmtree(f'{B}/{d}', ignore_errors=True); shutil.copytree(f'{A}/{d}', f'{B}/{d}')
shutil.copy(f'{A}/package.json', B); v = ','.join(ver.split('.')) + ',0'
for root, _, fs in list(os.walk(f'{B}/src-tauri')) + list(os.walk(f'{B}/windows')) + [(B, [], ['package.json'])]:
    for f in fs:
        p = os.path.join(root, f)
        try: s = open(p, encoding='utf-8').read()
        except UnicodeDecodeError: continue
        n = s.replace(at, bt).replace(ab, bb).replace(a, b).replace(ab.lower(), bb.lower())
        n = re.sub(r'"version": "[\d.]+"', f'"version": "{ver}"', n); n = re.sub(r'(?m)^version = "[\d.]+"', f'version = "{ver}"', n)
        n = re.sub(r'(FILEVERSION|PRODUCTVERSION) [\d,]+', rf'\1 {v}', n); n = re.sub(r'("(?:File|Product)Version", ")[\d.]+"', rf'\g<1>{ver}"', n)
        n = re.sub(r'const port = "\d+"', f'const port = "{port}"', n)
        if n != s: open(p, 'w', encoding='utf-8').write(n)
im = Image.open(icon).convert('RGBA'); im = im.resize((512, 512), Image.LANCZOS); im.save(f'{B}/app-icon.png'); im.resize((256, 256), Image.LANCZOS).save(f'apps/{b}.png')
im.save(f'{B}/windows/app.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
for f in os.listdir(f'{B}/src-tauri/icons') if os.path.isdir(f'{B}/src-tauri/icons') else []:
    p = f'{B}/src-tauri/icons/{f}'
    if f.endswith('.png'): im.resize(Image.open(p).size, Image.LANCZOS).save(p)
    elif f.endswith('.ico'): im.save(p, sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    elif f.endswith('.icns'): im.save(p)
print(B, 'desktop parts ready')
