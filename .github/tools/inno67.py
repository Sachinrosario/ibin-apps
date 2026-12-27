"""Minimal extractor for Inno Setup 6.7 setups whose manifest lists each file's SHA-256.
Reads the setup header to get each file's size, chunk and offset by matching the SHA-256 digests,
then decompresses the data chunks and writes the files. usage: inno67.py setup.exe manifest.json outdir"""
import sys,os,re,lzma,struct,json,hashlib,zlib
sys.path.insert(0,os.path.dirname(__file__)); from unfilter import dec
def lzma_raw(c,limit=None):
    try: return _l1(c,limit)
    except Exception:
        dp=c[0]; ds=(2|(dp&1))<<(dp//2+11)
        return lzma.LZMADecompressor(lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA2,'dict_size':ds}]).decompress(c[1:],max_length=limit or -1)
def _l1(c,limit=None):
    props=c[:5]; pb=props[0]; lc=pb%9; pb//=9; lp=pb%5; pb//=5; ds=int.from_bytes(props[1:5],'little')
    d=lzma.LZMADecompressor(lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA1,'lc':lc,'lp':lp,'pb':pb,'dict_size':ds}])
    return d.decompress(c[5:],max_length=limit or -1)
def blocks(d,pos):
    crc,size,comp=struct.unpack_from('<IQB',d,pos); pos+=13; out=b''; raw=d[pos:pos+size]; data=b''
    i=0
    while i<len(raw):
        n=min(4096,len(raw)-i-4); data+=raw[i+4:i+4+n]; i+=4+n
    return (lzma_raw(data) if comp else data), pos+size
def header(d):
    v=d.rfind(b'Inno Setup Setup Data (')
    h1,p=blocks(d,v+64+53); h2,p=blocks(d,p); return h1,h2
def main(setup,manifest,out):
    d=open(setup,'rb').read(); files=json.load(open(manifest))['files']
    h1,h2=header(d)
    locs={}
    for name,hx in files.items():
        hb=bytes.fromhex(hx); i=h2.find(hb)
        if i<0: continue
        locs[name]=i
    if not locs: print('no hashes found in header'); return
    # find record layout: record start = hash pos - K; fields before hash: FirstSlice,LastSlice(u32),StartOffset(u32),ChunkSubOffset(u64),OriginalSize(u64),ChunkCompressedSize(u64)
    K=4+4+4+8+8+8
    recs={}
    for n,i in locs.items():
        fs,ls,so,sub,osz,csz=struct.unpack_from('<IIIQQQ',h2,i-K); 
        # flags after hash+timestamp... read u16 flags guess later
        recs[n]=(so,sub,osz,csz)
    # data starts at offset of first zlb chunk region: StartOffset is relative to data start (setup-1 inside exe after loader)
    zl=[m.start() for m in re.finditer(rb'zlb\x1a',d)]
    base=min(zl)-min(r[0] for r in recs.values())
    cache={}; ok=0
    for n,(so,sub,osz,csz) in sorted(recs.items(),key=lambda x:(x[1][0],x[1][1])):
        if so not in cache:
            cache.clear(); c=d[base+so+4:base+so+4+csz]; cache[so]=lzma_raw(c)
        blob=cache[so][sub:sub+osz]
        if hashlib.sha256(blob).hexdigest()!=files[n]:
            b2=dec(blob)
            if hashlib.sha256(b2).hexdigest()==files[n]: blob=b2
            else: print('HASH MISMATCH',n); continue
        p=os.path.join(out,n); os.makedirs(os.path.dirname(p) or out,exist_ok=True); open(p,'wb').write(blob); ok+=1
    print(f'extracted {ok}/{len(files)} files; not found in header: {len(files)-len(locs)}')
if __name__=='__main__': main(*sys.argv[1:4])
