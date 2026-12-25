import json,subprocess,sys
c=json.load(open('catalog.json'))
for spec in sys.argv[1:]:
    eid,tag=spec.split('=')
    e=[e for a in c['apps'] for e in a['editions'] if e['id']==eid][0]
    out=subprocess.check_output(['gh','api',f'repos/Sachinrosario/ibin-apps/releases/tags/{tag}','--jq','.assets[]|"\\(.name) \\(.size)"']).decode()
    sz=dict(l.rsplit(' ',1) for l in out.strip().split('\n'))
    for d in e['downloads']:
        b=int(sz[d['file']])/1048576; d['size']=('%.1f MB'%b) if b<10 else '%d MB'%round(b)
    e['published']=True
    print(eid,[(d['file'],d['size']) for d in e['downloads']], e.get('released'))
c['updated']='2026-12-25'
json.dump(c,open('catalog.json','w'),indent=2,ensure_ascii=False)
