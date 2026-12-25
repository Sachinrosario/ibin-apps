// Full feature test of Cyber Taxonomy, run before every release.
// usage: node tests/cyber-taxonomy.test.js cyber-taxonomy [desktop|phone] [live]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'cyber-taxonomy', MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live';
const WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg' };
// Windows does not mind upper and lower case in file names, the web does: files are looked up exactly
const srv = http.createServer((q, r) => { const f = path.join(WEB, decodeURIComponent(q.url.split('?')[0]) === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0]));
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0;
const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  const URL0 = LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`;
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(60); };
  const S = () => p.evaluate(() => { const h = H[cur]; return { n: h.n, st: h.st, F: h.F, box: W.nm.value, pub: W.pub.style.display === 'none' ? null : W.pub.value, c: W.cnt.textContent, on: [...document.querySelectorAll('#floras .row')].filter(r => r.style.color === '').map(r => +r.dataset.f).sort((a, b) => a - b).join(), all: document.querySelectorAll('#floras .row').length, l: W.bL.textContent, lo: W.bL.classList.contains('off'), ro: W.bR.classList.contains('off'), so: W.bSub.classList.contains('off'), top: W.stxt.textContent }; });
  const side = () => p.evaluate(() => [...document.querySelectorAll('#side .row')].map(r => r.textContent));
  const pick = async (g, n, st) => { await tap('#genus'); await p.locator('#glist .row', { hasText: new RegExp('^' + g + '$') }).evaluate(e => e.scrollIntoView({ block: 'center' })); await tap(`#glist .row:text-is("${g}")`); await tap('#species'); await p.locator(`#slist .row.${st}:text-is("${n}")`).first().evaluate(e => e.scrollIntoView({ block: 'center' })); await tap(`#slist .row.${st}:text-is("${n}")`); };
  try {
    await p.goto(URL0); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    ok('opening screen: credit lines and version', /Ganeshaiah.*Sachin A\. Rosario.*Version [12]/s.test(await p.textContent('#credit')));
    ok('the page fits the screen', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    const n = await p.evaluate(() => [GENERA.length, MASTER.length, SP.size, SYN.size, CT.distribution_data.r.length, FLO.size]);
    ok('the tables are complete', n[1] === 610 && n[4] === 1221 && n[5] === 20, n.join(', '));
    await tap('#view'); ok('"view" opens the names window', await p.locator('#form3').count() === 1);
    await tap('#genus'); ok('all genera are in the list', await p.locator('#glist .row').count() === n[0], n[0]); await tap('#genus'); ok('the list closes again', await p.locator('#glist').count() === 0);
    // the screens recorded from the original program
    await pick('Adina', 'Adina cordifolia', 'valid'); let s = await S();
    ok('Adina cordifolia as in the original: name, 4 of 11 floras, no synonyms, basionym', s.n === 'Adina cordifolia (Roxb.) Hook.f. ex Brandis' && s.on === '7,10,19,20' && s.all === 11 && s.lo && !s.ro && s.so && s.pub === null && s.c === '[1 / 1]', JSON.stringify(s));
    await tap('#floras .row[data-f="4"]'); s = await S(); ok('a flora that treats it as a synonym: red name and its publication', s.st === 'synonym' && s.pub === 'For. Fl. 263, t.33, 1874' && s.l === 'Valid name' && s.c === '[2 / 2]', s.pub);
    await tap('#bleft'); ok('Valid name lists Haldina cordifolia', (await side()).join() === 'Haldina cordifolia (Roxb.) Ridsd.'); await tap('#side .row'); s = await S();
    ok('the valid name opens, in the same flora', s.n === 'Haldina cordifolia (Roxb.) Ridsd.' && s.st === 'valid' && s.pub === 'in Blumea 24:361  1978' && s.top === 'Haldina cordifolia' && s.c === '[3 / 3]', s.pub);
    ok('the history shows it under the name it came from', await p.evaluate(() => document.querySelectorAll('#history .row').length === 3 && H[2].from === 1));
    await tap('#bright'); ok('Basionym lists Nauclea cordifolia', (await side()).join() === 'Nauclea cordifolia  Roxb.'); await tap('#side .row'); s = await S(); ok('the basionym opens: blue, "Transfered to"', s.st === 'basionym' && s.l === 'Transfered to' && s.ro && s.pub === 'Pl. Cor. 1:40, t.53.  1796', s.pub);
    for (const [i, w] of [[0, 1], [2, 2], [3, 4], [1, 3]]) { await tap('#nav' + i); s = await S(); ok('history button ' + (i + 1), s.c === `[${w} / 4]`, s.c); }
    await tap('#history span[data-i="0"]'); s = await S(); ok('a click in the history goes back to that name', s.c === '[1 / 4]' && s.F === 0);
    await tap('#floras .row[data-f="4"]');
    await tap('#bright'); await tap('#side .row'); s = await S(); ok('the basionym opened from the synonym: citation as in the original', s.st === 'synbasionym' && s.l === 'Transfered to' && s.pub === 'Pl.Cor. 1:40,t.53.  1796', s.pub); await tap('#nav1');
    for (const [id, want] of [['images', '[1/5 ]']]) { await tap('#' + id); ok('Images opens', (await p.textContent('#pcount')) === want); for (const k of [2, 3, 1, 0]) { await tap('#pnav' + k); await p.waitForFunction(() => { const i = document.getElementById('picture'); return i.complete && i.naturalWidth > 0; }, null, { timeout: 30000 }); } ok('picture buttons work', (await p.textContent('#pcount')) === want); await tap('#back'); }
    await tap('#pdf'); await p.waitForFunction(() => { const i = document.getElementById('picture'); return i && i.complete && i.naturalWidth > 0; }, null, { timeout: 30000 }); ok('PDF shows the scanned page', true); await tap('#back'); ok('Back closes it', await p.locator('#sheet').count() === 0);
    await tap('#dist'); ok('no distribution: the original message', /No Distribution Available/.test(await p.textContent('#dialog'))); await tap('#dialog .btn');
    await tap('#clear'); ok('Clear empties the window', await p.evaluate(() => W.body.style.display === 'none' && !H.length && !W.gtxt.textContent));
    await pick('Borreria', 'Borreria articularis', 'valid'); s = await S(); ok('Borreria articularis: 12 of 14 floras, as in the original', s.on.split(',').length === 12 && s.all === 14);
    await tap('#floras .row[data-f="1"]'); await tap('#dist'); const d = await p.evaluate(() => [document.querySelectorAll('.dt tr').length, document.querySelector('.dt td').rowSpan, document.querySelector('.dt').textContent]); ok('distribution table: 10 places, India joined over all, no "None"', d[0] === 11 && d[1] === 10 && /Somayajulapalli/.test(d[2]) && !/None/.test(d[2]), d.slice(0, 2).join()); await tap('#back');
    await pick('Canthium', 'Canthium dicoccum', 'valid'); await tap('#bsub'); ok('Sub Sp & Variety list', (await side()).join() === 'Canthium dicoccum var. umbellatum'); await tap('#side .row'); s = await S(); ok('the variety opens: 4 of 5 floras', s.on === '2,4,19,20' && s.all === 5 && s.c === '[2 / 2]');
    await tap('#bspecies'); const sl = await side(); ok('Species list gives the genus', sl.length > 10 && sl[0] === 'Canthium angustifolium', sl.length); await tap('#side .row'); s = await S(); ok('a species opens from it: Synonyms, no basionym', s.top === 'Canthium angustifolium' && !s.lo && s.ro);
    await pick('Canthium', 'Canthium dicoccos', 'basionym'); s = await S(); ok('a name in one flora opens with its publication', s.pub === 'Fruct. 1:125, t.26.  1788' && s.c === '[1 / 1]');
    for (const [id, m] of [['images', 'No Images Available'], ['pdf', 'No Publication Available']]) { await tap('#' + id); ok('message: ' + m, (await p.textContent('#dialog')).includes(m)); await tap('#dialog .btn'); }
    // every name, every flora, every link
    const all = await p.evaluate(() => { const e = [], o = { names: 0, flora: 0, links: 0, dist: 0 }; const chk = (h, w) => { if (!h.n || /undefined|null|^0$/.test(h.n)) e.push(w + ' no name'); };
      for (const m of MASTER) { try { clearAll(); setGenus(m.g); go({ st: m.st, sp: m.id, F: 0, first: true }); o.names++; chk(H[cur], m.n); if (!floras(m.id).length) e.push(m.n + ': no flora');
        for (const f of floras(m.id)) { H = []; cur = -1; go({ st: m.st, sp: m.id, F: 0 }); if (H[cur].F !== f) pickFlora(f); o.flora++; const h = H[cur]; chk(h, m.n + ' ' + f); if (h.F !== f) e.push(m.n + ' flora ' + f); if (distRows(m.id, f).length) { showDist(); if (!document.querySelector('.dt')) e.push('dist ' + m.n); closeSheet(); o.dist++; } const [L, R] = links(h); for (const x of [...L, ...R]) { o.links++; if (!NAME.has(x.sp) || !x.n) e.push(m.n + ' link ' + x.sp); else { go({ st: x.st, sp: x.sp, F: f, n: x.n, from: cur, root: h.root }); chk(H[cur], x.n); if (!uses(x.st, x.sp, f).length) e.push(m.n + '->' + x.n + ' not in flora'); } }  } } catch (x) { e.push(m.n + ': ' + x.message); } }
      clearAll(); return [o, e]; });
    ok('every name opens in every flora with working links', all[1].length === 0, JSON.stringify(all[0]) + ' ' + all[1].length + ' ' + all[1].slice(0, 6).join('; '));
    const miss = await p.evaluate(async () => { const out = []; for (const u of [...CT.images.r.map(r => 'Images/' + r[2]), ...CT.scan.r.map(r => 'scanimages/' + r[1])]) { const i = new Image(); i.src = path(u); try { await i.decode(); } catch (e) { out.push(u); } } return out; });
    ok('all 30 pictures and 7 scanned pages load', miss.length === 0, miss.join());
    // editing, and the question on Exit
    await pick('Adina', 'Adina cordifolia', 'valid'); await p.fill('#name', 'Adina cordifolia TEST'); await tap('#exit'); ok('a changed name: Exit asks whether to save', /Want to save all the changes you made/.test(await p.textContent('#dialog'))); await tap('#dialog .btn:text-is("OK")'); await p.waitForTimeout(500);
    ok('the program closes and can be opened again', /is closed/.test(await p.textContent('body'))); await p.goto(URL0); await p.waitForFunction(() => typeof READY !== 'undefined'); await tap('#view'); await pick('Adina', 'Adina cordifolia', 'valid'); ok('the saved change is still there', (await S()).n === 'Adina cordifolia TEST');
    await p.evaluate(() => localStorage.clear()); await p.goto(URL0); await p.waitForFunction(() => typeof READY !== 'undefined'); await tap('#view'); await pick('Adina', 'Adina cordifolia', 'valid'); await p.fill('#name', 'X y'); await tap('#exit'); await tap('#dialog .btn:text-is("Cancel")'); await p.waitForTimeout(500); await p.goto(URL0); await p.waitForFunction(() => typeof READY !== 'undefined'); await tap('#view'); await pick('Adina', 'Adina cordifolia', 'valid'); ok('Cancel does not keep the change', (await S()).n === 'Adina cordifolia (Roxb.) Hook.f. ex Brandis');
    if (/-2$/.test(APP)) {   // Version 2: the names of 2026
      await p.evaluate(() => localStorage.clear()); await p.goto(URL0); await p.waitForFunction(() => typeof READY !== 'undefined'); ok('Version 2: the screen says so', await p.evaluate(() => /Version 2 \(2\./.test(document.body.textContent)));
      await tap('#view'); await pick('Adina', 'Adina cordifolia', 'valid'); await p.waitForTimeout(400);
      const tag = () => p.evaluate(() => { const t = document.querySelector('.nowtag'); return t ? t.textContent : null; }); let t = await tag(); ok('Version 2: a name still accepted today has no brackets', t === '', t); await pick('Haldina', 'Haldina cordifolia', 'valid'); await p.waitForTimeout(400); t = await tag(); ok('Version 2: the current name stands beside the name', t === '(Adina cordifolia)', t);
      ok('Version 2: it stands inside the name box', await p.evaluate(() => { const a = document.getElementById('name').getBoundingClientRect(), b = document.querySelector('.nowtag').getBoundingClientRect(); return b.left >= a.left && b.right <= a.right && b.top >= a.top - 1 && b.bottom <= a.bottom + 1; }));
      const press = s => p.locator(s)[MODE === 'phone' ? 'tap' : 'click'](); await press('#nowbtn'); await p.waitForFunction(() => /BOLD Systems/.test((document.querySelector('#nowcard .more') || {}).textContent || ''), null, { timeout: 30000 }); t = await p.textContent('#nowcard');
      ok('Version 2: the "Names today" card', /Haldina cordifolia/.test(t) && /Family now/.test(t) && /IUCN Red List now/.test(t) && /DNA \(GenBank/.test(t) && /Synonyms now/.test(t) && !/undefined|\[object/.test(t), t.slice(0, 200)); await press('#nowcard .x'); ok('Version 2: the card closes', await p.locator('#nowcard').count() === 0);
      const c = await p.evaluate(async () => { const o = { n: 0, known: 0, ch: 0, bad: [], wide: [] }; for (const m of MASTER) { clearAll(); setGenus(m.g); go({ st: m.st, sp: m.id, F: 0, first: true }); o.n++; await new Promise(r => setTimeout(r, 0)); window.nowRefresh(); const g = document.querySelector('.nowtag'), i = document.getElementById('name'); if (g.dataset.sci) o.known++; if (g.textContent) o.ch++; const c = document.createElement('canvas').getContext('2d'), f = getComputedStyle(i); c.font = f.fontSize + ' ' + f.fontFamily; const a = c.measureText(i.value).width; c.font = '13px Arial'; if (g.textContent && (getComputedStyle(i).textAlign === 'center' ? a / 2 + i.offsetWidth / 2 : a) + c.measureText(g.textContent).width > i.offsetWidth - 8) o.wide.push(m.n); } clearAll(); return o; });
      ok('Version 2: every name is looked up', c.known > c.n * .9 && c.ch > 150, `${c.n} names, ${c.known} looked up, ${c.ch} with another name today`); ok('Version 2: no name is covered', !c.wide.length, c.wide.length + ' ' + c.wide.slice(0, 4).join(' | '));
    }
    await tap('#form3 .cb'); ok('the names window closes to the opening screen', await p.locator('#form3').count() === 0);
  } catch (e) { ok('the test ran to the end', false, e.message.slice(0, 300)); }
  if (LIVE) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
