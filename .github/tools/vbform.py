"""Layout of Visual Basic 6 forms (.frm) as JSON: every control with its kind, position in pixels, caption, font and colours.
usage: python3 vbform.py <form.frm>... > layout.json"""
import re, sys, json
def colour(v):
    v = int(v.rstrip('&').replace('&H', ''), 16)
    if v & 0x80000000: return {0x0F: '#d4d0c8', 0x05: '#ffffff', 0x08: '#000000', 0x12: '#000000', 0x0B: '#d4d0c8', 0x01: '#3a6ea5', 0x0D: '#0a246a', 0x0E: '#ffffff', 0x11: '#808080'}.get(v & 0xFF, '#d4d0c8')
    return '#%02x%02x%02x' % (v & 255, v >> 8 & 255, v >> 16 & 255)
def parse(path):
    t = open(path, encoding='latin1').read().replace('\r', ''); lines = t.split('\n'); stack = []; root = None; i = 0
    while i < len(lines):
        s = lines[i].strip(); i += 1
        m = re.match(r'Begin (\S+) (\S+)', s)
        if m:
            c = {'type': m[1].split('.')[-1], 'name': m[2], 'kids': [], 'p': {}}; (stack[-1]['kids'].append(c) if stack else None); root = root or c; stack.append(c); continue
        if s.startswith('BeginProperty Font'):
            f = {}
            while not lines[i].strip().startswith('EndProperty'):
                k = re.match(r'(\w+)\s*=\s*(.*)', re.sub(r"\s+'.*$", '', lines[i].strip())); i += 1
                if k: f[k[1]] = k[2].strip('"')
            i += 1; stack[-1]['p']['font'] = f; continue
        if s.startswith('BeginProperty'):
            d = 1
            while d: d += lines[i].strip().startswith('BeginProperty') - lines[i].strip().startswith('EndProperty'); i += 1
            continue
        if s == 'End' and stack: stack.pop(); continue
        if not stack: continue
        k = re.match(r'([\w()]+)\s*=\s*(.*)', s)
        if k:
            v = k[2]; v = re.sub(r"\s+'.*$", '', v) if not v.startswith('"') else v
            stack[-1]['p'][k[1]] = v
    def conv(c):
        p = c['p']; g = lambda k, d=0: int(float(p.get(k, d)))
        o = {'t': c['type'], 'n': c['name'], 'i': p.get('Index')}
        for k in ('Left', 'Top', 'Width', 'Height', 'ClientWidth', 'ClientHeight', 'X1', 'X2', 'Y1', 'Y2'):
            if k in p: o[k[0].lower() + k[1:]] = round(g(k) / 15)
        if 'Caption' in p: o['cap'] = p['Caption'].strip('"') if p['Caption'].startswith('"') else ''
        if 'Text' in p and p['Text'].startswith('"'): o['text'] = p['Text'].strip('"')
        for k, n in (('BackColor', 'bg'), ('ForeColor', 'fg'), ('BorderColor', 'bc')):
            if k in p: o[n] = colour(p[k])
        for k in ('Alignment', 'Visible', 'Enabled', 'BorderStyle', 'MultiLine', 'ScrollBars', 'Style', 'Stretch', 'Locked', 'WindowState', 'MDIChild', 'Align', 'BorderWidth', 'Appearance'):
            if k in p: o[k.lower()] = int(p[k].split()[0])
        if c['type'] in ('Form', 'MDIForm', 'PictureBox', 'Image') and re.match(r'"\w+\.frx":[0-9A-F]+', p.get('Picture', '')): o['pic'] = p['Picture'].split(':')[1].zfill(4)
        if 'ToolTipText' in p: o['tip'] = p['ToolTipText'].strip('"')
        if 'font' in p: f = p['font']; o['font'] = [f.get('Name', 'MS Sans Serif'), float(f.get('Size', 8.25)), int(f.get('Weight', 400)), f.get('Italic', '0') not in ('0', 'False')]
        o['kids'] = [conv(k) for k in c['kids'] if k['type'] not in ('Menu',)]
        if c['type'] == 'MDIForm' or any(k['type'] == 'Menu' for k in c['kids']): o['menus'] = [menu(k) for k in c['kids'] if k['type'] == 'Menu']
        return o
    def menu(c): return {'n': c['name'], 'cap': c['p'].get('Caption', '').strip('"'), 'vis': c['p'].get('Visible', '-1').split()[0] != '0', 'kids': [menu(k) for k in c['kids'] if k['type'] == 'Menu']}
    return conv(root)
if __name__ == '__main__':
    print(json.dumps({re.sub(r'.*/|\.frm$', '', f): parse(f) for f in sys.argv[1:]}, ensure_ascii=False, separators=(',', ':')))
