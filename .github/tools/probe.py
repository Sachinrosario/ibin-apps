import urllib.request, time
X='7ddf754f-d193-4cc9-b351-99906754a03b'
U=['https://api.checklistbank.org/dataset/3LR/match/nameusage?scientificName=Papilio+demoleus&kingdom=Animalia',
'https://api.checklistbank.org/dataset/3LR/nameusage?q=Papilio+demoleus&limit=5','https://api.checklistbank.org/dataset/3LR/nameusage/search?q=Papilio+demoleus&limit=2&content=SCIENTIFIC_NAME',
f'https://api.gbif.org/v2/species/match?scientificName=Abisara+echerius&kingdom=Animalia&checklistKey={X}',f'https://api.gbif.org/v2/species/match?scientificName=Abelia+triflora&kingdom=Plantae&checklistKey={X}',f'https://api.gbif.org/v2/species/match?scientificName=Euploea+kinbergi&checklistKey={X}',
'https://api.gbif.org/v1/species/match?name=Abisara+echerius&kingdom=Animalia','https://api.gbif.org/v1/species/1935410/vernacularNames?limit=5',
'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nucleotide&term=%22Papilio+demoleus%22%5BOrganism%5D&retmode=json&retmax=0']
last=None
for u in U:
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'ibin-apps/1.0'}),timeout=40); b=r.read().decode(); s=r.status
        if 'nameusage?q' in u:
            import json; last=(json.loads(b).get('result') or [{}])[0].get('id')
    except Exception as e: b=getattr(e,'read',lambda:b'')().decode()[:200] if hasattr(e,'read') else ''; s=repr(e)
    print('##',s,round(time.time()-t,1),u,'\n',b[:1500],flush=True)
if last:
    for p in (f'taxon/{last}/synonyms',f'taxon/{last}/classification'):
        try: print('##',p,urllib.request.urlopen(f'https://api.checklistbank.org/dataset/3LR/{p}',timeout=40).read().decode()[:400])
        except Exception as e: print('##',p,repr(e))
