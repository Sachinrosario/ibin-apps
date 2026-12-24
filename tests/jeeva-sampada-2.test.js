// Full feature test of Jeeva Sampada Version 2, run before every release.
// usage: node tests/jeeva-sampada-2.test.js jeeva-sampada-2 [desktop|phone] [small|live]   (pictures and web pages come from Version 1's web copy)
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = 'jeeva-sampada-2', MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', R = path.join(__dirname, '..', 'apps') + '/';
const M = { '.html': 'text/html', '.htm': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.json': 'application/json', '.gif': 'image/gif', '.mp4': 'video/mp4' };
const file = f => fs.existsSync(f) && !fs.statSync(f).isDirectory();
const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html'; const f = u.startsWith('/app/sasya/') ? R + 'sasya-sampada-2/web/' + u.slice(11) : R + APP + '/web/' + u.slice(5);
  if (!file(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': M[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + String(x).slice(0, 400) + ')' : ''}`); if (!c) failed++; };
const onDisk = u => { const d = decodeURIComponent(u.split('?')[0].split('#')[0]), m = d.match(/\/ibin-apps\/([^/]+)\/(.*)$/) || (d.match(/localhost:\d+\/app\/(.*)$/) ? [0, APP, d.match(/localhost:\d+\/app\/(.*)$/)[1]] : null); return m && file(R + m[1] + '/web/' + m[2]); };   // Version 1's copy, or this copy when it holds the files (offline zip)
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  await ctx.addInitScript(() => { window.OPENED = []; window.open = u => { window.OPENED.push(String(u)); return null; }; });
  if (!LIVE) await ctx.route('https://sachinrosario.github.io/ibin-apps/**', rt => { const [, a, f] = decodeURIComponent(rt.request().url().split('?')[0]).match(/\/ibin-apps\/([^/]+)\/(.*)$/); const p = R + a + '/web/' + (f || 'index.html'); file(p) ? rt.fulfill({ path: p, contentType: M[path.extname(p).toLowerCase()], headers: { 'access-control-allow-origin': '*' } }) : rt.fulfill({ status: 404, body: '' }); });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(p.url().split('/').slice(-2).join('/') + ' ' + e.message)); p.on('dialog', d => d.dismiss().catch(() => {}));
  p.on('response', r => { if (r.status() >= 400 && !/media\/here\.js|localhost.*\/sasya\/Images\//.test(r.url())) bad.push(r.status() + ' ' + r.url()); });
  const B = LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/` : `http://localhost:${srv.address().port}/app/`;
  const at = async (x, y) => { const s = await p.evaluate(() => { const r = document.getElementById('stage').getBoundingClientRect(); return [r.left, r.top, r.width / 1024]; }); const X = s[0] + x * s[2], Y = s[1] + y * s[2]; MODE === 'phone' ? await p.touchscreen.tap(X, Y) : await p.mouse.click(X, Y); await p.waitForTimeout(150); };
  const go = async u => { await p.goto(B + u, { waitUntil: 'load' }); await p.waitForFunction(() => typeof CL !== 'undefined' && document.querySelectorAll('#stage img').length, null, { timeout: 90000 }); await p.waitForTimeout(250); };
  const allOpened = [];
  try {
    await go('index.html'); ok('main screen: credit lines and Version 2', /Ganeshaiah.*Sachin A\. Rosario.*Version 2/.test(await p.textContent('#credit')));
    ok('the page fits the screen', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await at(60, 28); ok('Animal Resources menu opens', await p.evaluate(() => !!menu)); await at(100, 53 + 0); await p.waitForTimeout(900); ok('its first line opens Amphibia, Reptilia & Mammals', /amr/.test(p.url()), p.url().split('/').slice(-2).join('/'));
    await at(1014, 11); await p.waitForTimeout(700); ok('Close returns to the main screen', /(app|jeeva-sampada-2)\/(index\.html)?(\?.*)?$/.test(p.url()), p.url());
    await at(470, 28); ok('Links window opens', await p.evaluate(() => !!links)); await go('index.html');
    await at(165, 28); await p.waitForTimeout(1500); ok('Plant Resources opens Sasya Sampada Version 2', /sasya/.test(p.url()) && /Version 2/.test(await p.textContent('#stage')), p.url().split('/').slice(-2).join('/'));
    await p.evaluate(() => quitApp()); await p.waitForTimeout(900); ok('closing it returns to Jeeva Sampada Version 2', /(app|jeeva-sampada-2)\/(index\.html)?$/.test(p.url()), p.url());
    const L = { birds: ['Object.entries(BD.sp).map(([i, r]) => [i, r[0] + " " + r[1]])', 1303], fish: ['["fin","crab","mol","prawn"].flatMap(g => FD[g].sp.map(r => [r[0], r[1] + " " + r[2], g]))', 1849], amr: ['Object.keys(G).flatMap(g => AD[G[g].master].r.map(r => [r[0], r[G[g].g] + " " + r[G[g].s], g]))', 783],
      insects: ['["pred","para"].flatMap(g => ID[G[g].t].r.map(r => [r[0], r[1] + " " + r[2], g]))', 526], croppest: ['["pest","vec","ne","poll"].flatMap(g => G[g].master.map(m => [m.id, m.g + " " + m.s, g]))', 6000], marine: ['MD.species_master.r.map(r => [r[0], r[1] + " " + r[2]])', 4350] };
    for (const [d, [js, min]] of Object.entries(L)) {
      await go(d + '/index.html');
      const c = await p.evaluate(async js => { const l = eval(js), o = { n: l.length, known: 0, changed: 0, err: [], miss: [], samp: [] }; let g0 = null;
        for (const [id, nm, g] of l) { try { if (g && g !== g0) { showToolbar(g); g0 = g; } setSpecies(id); } catch (e) { o.err.push(nm + ': ' + e.message); continue; }
          const w = nm.replace(/\s+/g, ' ').trim(), k = nowName(w), two = w.split(' '); const known = Object.prototype.hasOwnProperty.call(NOW2026, two.slice(0, 2).join(' ')) || Object.prototype.hasOwnProperty.call(NOW2026, two.slice(0, 3).join(' ')); if (known) o.known++; else o.miss.push(w); if (k) o.changed++; }
        const pick = l.filter(([, nm]) => { const r = NOW2026[nm.trim()]; return r && r[0] && r[5] && r[2] !== 'possible'; }); for (let i = 0; i < 8; i++) o.samp.push(pick[Math.floor(i * pick.length / 8)]); return o; }, js);
      ok(`${d}: every species opens`, c.n >= min && !c.err.length, `${c.n} species; ${c.known} looked up, ${c.changed} with another name today; not looked up (no species name): ${c.n - c.known} ${c.miss.slice(0, 4).join(', ')} ${c.err.slice(0, 3).join('; ')}`);
      const s0 = c.samp[0], [g, s] = s0[1].trim().split(/\s+/); await go(`${d}/index.html?g=${encodeURIComponent(g)}&s=${encodeURIComponent(s)}`); await p.waitForTimeout(300);
      const br = await p.evaluate(n => [...document.querySelectorAll('[data-now]')].filter(e => e.dataset.sci === n).map(e => e.textContent.trim() + ' (' + e.dataset.now + ')')[0], g + ' ' + s); ok(`${d}: the current name is in brackets`, !!br, br);
      await p.locator('#nowbtn')[MODE === 'phone' ? 'tap' : 'click'](); await p.waitForFunction(() => { const m = document.querySelector('#nowcard .more'); return m && /BOLD Systems/.test(m.textContent); }, null, { timeout: 30000 }).catch(() => {});
      const t = await p.evaluate(() => (document.getElementById('nowcard') || {}).textContent || ''); ok(`${d}: the "Names today" card`, /Catalogue of Life \(2026\)/.test(t) && /Family now/.test(t) && /IUCN Red List now/.test(t) && /DNA \(GenBank/.test(t) && /Synonyms now \(\d+\)/.test(t) && /Common names now \(\d+\)/.test(t) && !/undefined|\[object/.test(t), t.slice(0, 300));
      await p.locator('#nowcard .x')[MODE === 'phone' ? 'tap' : 'click'](); ok(`${d}: the card closes`, await p.locator('#nowcard').count() === 0);
      // every toolbar button for some species, as in the original
      let shown = 0; for (const x of c.samp.slice(0, 6)) { await p.evaluate(([id, , g]) => { if (g) showToolbar(g); setSpecies(id); }, x); const hs = await p.evaluate(() => [...document.querySelectorAll('.hot')].map(h => [h.offsetLeft, h.offsetTop, h.offsetWidth, h.offsetHeight]).filter(r => r[0] < 5 && r[1] > 35 && r[2] < 90)); for (const h of hs) { await at(h[0] + h[2] / 2, h[1] + h[3] / 2); shown += await p.evaluate(() => child ? 1 : 0); } }
      ok(`${d}: the toolbar windows open`, shown > 5, shown); const op = await p.evaluate(() => OPENED); allOpened.push(...op.map(u => new URL(u, p.url()).href));
    }
    // pictures of each database that has them come through
    for (const [d, js] of [['birds', 'Object.values(BD.im).flat().map(f => "Images/" + f)'], ['croppest', 'Object.keys(IMG).flatMap(g => PD[IMG[g][0]].r.map(r => IMG[g][1] + r[1].replace(/\\\\/g, "/")))'], ['domestic', 'Object.values(DD.im).flat().map(f => "photo/" + f)']]) { await go(d + '/index.html'); const u = await p.evaluate(js => eval(js).map(f => new URL(mediaUrl(f.split('/').map(encodeURIComponent).join('/')), location.href).href), js); const miss = LIVE ? [] : u.filter(x => !onDisk(x)); ok(`${d}: all listed pictures exist`, u.length > 100 && !miss.length, u.length + ' ' + miss.slice(0, 3).join(' '));
      const im = await p.evaluate(async u => { const i = new Image(); i.src = u; try { await i.decode(); return i.naturalWidth; } catch (e) { return 0; } }, u[3]); ok(`${d}: a picture loads`, im > 0, im); }
    for (const d of ['labanimal', 'silkworm', 'domestic', 'microbial']) { await go(d + '/index.html'); await p.waitForTimeout(700); ok(`${d} opens`, await p.evaluate(() => document.querySelectorAll('#stage img').length > 0)); }
    // every page, document and picture of every species that the buttons can open
    if (!LIVE) { const E = {birds:`Object.keys(BD.sp).forEach(i=>{cur=i;showHtml()});`,
fish:`for(const g of ['fin','crab','mol','prawn']){showToolbar(g);for(const r of FD[g].sp){cur=r[0];if(FD.hx[g].includes(spName(cur)))ACT.html();for(const f of D().im[cur]||[])window.open(G[g].photo+encodeURIComponent(/\\.\\w+$/.test(f)?f:f+'.jpg'))}}`,
amr:`for(const g of Object.keys(G)){showToolbar(g);const [t,i0]=C().img;for(const r of AD[G[g].master].r){cur=r[0];ACT.html();T(t,cur).forEach(x=>window.open((AF.img[x[i0].toLowerCase()]||x[i0]).split('/').map(encodeURIComponent).join('/')))}}`,
insects:`for(const g of ['pred','para']){showToolbar(g);for(const r of ID[G[g].t].r){cur=r[0];const f=files(cur);[...f.htm,...f.img].forEach(x=>open(x))}}`,
marine:`for(const r of MD.species_master.r){cur=r[0];['Salient Features','Major Publications','Image','References','List of Indian Experts'].forEach(k=>files(cur,k).forEach(f=>window.open(f)));if(HTML.has(cur)){const f=file('icons/'+HTML.get(cur)[2]+'/'+HTML.get(cur)[1]);if(f)window.open(f)}}`,
labanimal:`LD.ref.r.forEach(r=>{cur=r[0];ACT.html()});LD.images.r.forEach(x=>window.open('Images/'+encodeURIComponent(IMGS[strip(x[1]).toLowerCase()]||strip(x[1]))))`};
      for (const [d, js] of Object.entries(E)) { await go(d + '/index.html'); const o = await p.evaluate(js => { OPENED.length = 0; (0, eval)(js); return OPENED.map(u => new URL(u, location.href).href); }, js); const u = [...new Set(o)], miss = u.filter(x => !onDisk(x)); ok(`${d}: every page, document and picture of every species exists`, u.length > 100 && !miss.length, u.length + ' files; missing ' + miss.length + ' ' + miss.slice(0, 3).join(' ')); } }
    const uo = [...new Set(allOpened)]; if (!LIVE) { const miss = uo.filter(u => /ibin-apps|\/app\//.test(u) && !onDisk(u)); ok('every web page and document the buttons opened exists', uo.length > 5 && !miss.length, uo.length + ' ' + miss.slice(0, 4).join(' ')); }
  } catch (e) { ok('the test ran to the end', false, e.message); }
  if (LIVE) await require('./retry-busy.js')(bad);
  ok('no file is missing', !bad.length, [...new Set(bad)].slice(0, 5).join(' ')); ok('no script errors', !errors.length, [...new Set(errors)].slice(0, 4).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
