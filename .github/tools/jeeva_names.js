const fs=require('fs');const W='apps/jeeva-sampada/web/';global.window=global;for(const d of ['amr','birds','fish','insects','marine','croppest','labanimal'])eval(fs.readFileSync(W+d+'/data.js','utf8'));
const A={},P={};const ok=n=>{n=String(n||'').replace(/\s+/g,' ').replace(/ \(.*?\)/g,'').trim();const w=n.split(' ');if(w.length<2||!/^[A-Z][a-z-]+$/.test(w[0])||!/^[a-z][a-z-]+$/.test(w[1])||/^(sp|spp|species|nov|cf|aff|var|sub|near|indet)$/.test(w[1]))return null;return w[0]+' '+w[1]+(w[2]&&/^[a-z][a-z-]+$/.test(w[2])?' '+w[2]:'')};
const cnt={};const add=(o,src,n)=>{const k=ok(n);cnt[src]=cnt[src]||[0,0];cnt[src][0]++;if(k){o[k]=(o[k]||'')||src;cnt[src][1]++}};
Object.values(BD.sp).forEach(r=>add(A,'birds',r[0]+' '+r[1]));for(const g of['fin','crab','mol','prawn'])FD[g].sp.forEach(r=>add(A,'fish-'+g,r[1]+' '+r[2]));
for(const[k,t]of Object.entries(AD)){if(t.c)console.log(k,t.r.length,JSON.stringify(t.c).slice(0,150))}
for(const[t,g,x]of[['Snake_species_master',4,5],['amp_species_master',1,2],['liz_species_master',4,5],['mam_species_master',1,2],['turtle_species_master',5,6]])AD[t].r.forEach(r=>add(A,t,String(r[g]).trim()+' '+String(r[x]).trim()));
ID.parasit.r.forEach(r=>add(A,'parasit',r[1]+' '+r[2]));ID.predator.r.forEach(r=>add(A,'predator',r[1]+' '+r[2]));
const fam=new Map(MD.Classification_master.r.map(r=>[r[0],r]));const kg={};MD.species_master.r.forEach(r=>{const f=fam.get(r[6]);const k=f?f[12]:'?';kg[k]=(kg[k]||0)+1;add(/Fauna|Animal/i.test(k)?A:P,'marine-'+k,r[1]+' '+r[2])});
PD.pest_master.r.forEach(r=>add(A,'pest',r[1]+' '+r[2]));PD.NATURAL_ENEMIES.r.forEach(r=>add(A,'ne',r[2]+' '+r[3]));PD.VECTORS.r.forEach(r=>add(A,'vec',r[1]+' '+r[2]));PD.POLLINATORS.r.forEach(r=>add(A,'poll',r[3]+' '+r[4]));LD.ref.r.forEach(r=>add(A,'lab',r[3]));
console.log(cnt,Object.keys(A).length,Object.keys(P).length,kg);fs.writeFileSync('/tmp/A.txt',Object.keys(A).sort().join('\n')+'\n');fs.writeFileSync('/tmp/P.txt',Object.keys(P).sort().join('\n')+'\n');
