// Full feature test of GIS for GKVK (Version 1 and Version 2), run before every release.
// usage: node tests/gis-for-gkvk.test.js <gis-for-gkvk|gis-for-gkvk-2> [desktop|phone] [live]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'gis-for-gkvk', V2 = /-2$/.test(APP), MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.pdf': 'application/pdf' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(WEB, u === '/' ? 'index.html' : u); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  let STEP = ''; const tap = async s => { STEP = s; const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(120); };
  const items = async id => { await tap(`#${id} i`); const t = await p.$$eval('#drop .opt', e => e.map(x => x.textContent)); await tap(`#${id} i`); return t; };
  const pick = async (id, v) => { await tap(`#${id} i`); await p.$$eval('#drop .opt', (e, v) => { const o = e.find(x => x.textContent === v); if (o) o.scrollIntoView({ block: 'center' }); }, String(v)); if (MODE === 'phone') { STEP = 'pick ' + v; await p.$$eval('#drop .opt', (e, v) => e.find(x => x.textContent === v).click(), String(v)); await p.waitForTimeout(150); } else await tap(`#drop .opt:text-is("${v}")`); };
  const vis = s => p.$eval(s, e => getComputedStyle(e).display !== 'none' && !!e.offsetParent);
  const grid = () => p.$$eval('#grid tr', t => t.map(r => [...r.children].map(c => c.textContent + (c.rowSpan > 1 ? '^' + c.rowSpan : '')).join('|')));
  const msg = async () => { const t = await p.textContent('#msg'); await tap('#msgok'); return t; };
  const popups = [];
  ctx.on('page', async pg => { await pg.waitForLoadState('commit').catch(() => {}); for (let i = 0; i < 20 && pg.url() === 'about:blank'; i++) await new Promise(r => setTimeout(r, 100)); popups.push(pg.url()); });
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForFunction(() => typeof READY !== 'undefined');
    const opened = () => p.evaluate(() => window.__opened || []); await p.evaluate(() => { window.__opened = []; window.open = u => { window.__opened.push(u); return null; }; });
    ok('credit lines and version', new RegExp('Ganeshaiah.*Updated in 2026 by Dr. Sachin A. Rosario.*Version ' + (V2 ? 2 : 1)).test(await p.textContent('#credit')));
    ok('the page fits the screen', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('.w')].every(w => { if (w.style.display === 'none') return true; const r = w.getBoundingClientRect(); return r.left >= -1 && r.top >= -1 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1; })));
    const sp = await p.textContent('#splash');
    ok('splash screen of the original', /GIS for GKVK/.test(sp) && /Land Use Management Module/.test(sp) && /School of Ecology and Conservation/.test(sp) && /Press F1 to view Help/.test(sp));
    await p.hover('#sp_next'); ok('picture buttons change under the mouse', MODE === 'phone' || /overnext/.test(await p.$eval('#sp_next', e => e.style.backgroundImage)));
    await tap('#sp_credits'); const cr = await p.textContent('#credits');
    ok('Credits: the team', /Program Advisor/.test(cr) && /GANESHAIAH/.test(cr) && /Narayani Barve/.test(cr) && /Nandita/.test(cr) && ['Anil H N', 'Karumbaiah.B.A', 'Mayur A M', 'Rajesh Gaval', 'Manu Gowda', 'Dileep Kumar'].every(n => cr.includes(n)));
    ok('Credits: nine photos load', await p.$$eval('#credits .pic', e => e.length === 9));
    await tap('#cr_about'); ok('About GIS for GKVK opens', await vis('#about')); await tap('#about .cb'); await tap('#credits .cb');
    await tap('#sp_next'); ok('Next opens the main window', await vis('#form1') && !(await vis('#splash')));
    // Thematic maps
    for (const [m, f] of [['GKVK Boundary', 'BoundaryGKVK'], ['Buildings', 'Buildings'], ['Agricultural Plots', 'AgriPlots'], ['Forest and Plantation', 'ForestAndPlantation'], ['Botanical Garden', 'BGBlocks']]) {
      await tap('#c7'); const st0 = await p.evaluate(() => { const m = document.getElementById('menu'); if (!m) return 'no menu'; const r = m.getBoundingClientRect(), d = [...m.children].map(x => x.getBoundingClientRect()); return `menu ${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}x${Math.round(r.height)} rows ${d.map(q => Math.round(q.y) + '/' + Math.round(q.height)).join(' ')}`; });
      await tap(`#menu div:text-is("${m}")`); ok('Thematic Maps: ' + m, (await p.$eval('#image1', e => e.style.backgroundImage)).includes(f + '.jpg'), st0 + ' | now ' + await p.evaluate(() => (document.getElementById('menu') ? 'menu open ' : 'menu closed ') + document.getElementById('image1').dataset.map)); }
    ok('Botanical Garden: ten block areas', await p.$$eval('.hot', e => e.filter(x => x.style.display !== 'none').length === 10));
    await tap('#blk5'); let sl = await p.$$eval('#list1 .row', e => e.map(x => x.textContent));
    ok('a block: its species, sorted', (await p.textContent('#label11')) === 'Species list of Block No. 5' && sl.length === 64 && sl.join('|') === [...sl].sort((a, b) => a.toLowerCase() < b.toLowerCase() ? -1 : 1).join('|'), sl.length);
    await tap('#blk1'); ok('block 1 has no species in the database', (await p.$$eval('#list1 .row', e => e.length)) === 0);
    await tap('#c7'); await tap('#menu div:text-is("Forest and Plantation")'); await tap('#image1'); await p.waitForTimeout(1500);
    ok('Forest and Plantation: a click opens its document', (await opened()).some(u => /BiodiveGKVK\.pdf/.test(u)), (await opened()).join(' '));
    await tap('#c2'); ok('Clear hides the map and lists', !(await vis('#image1')) && !(await vis('#list1')));
    // Data Retrieval
    await tap('#c4'); ok('Data Retrieval: the frame', await vis('#frame1'));
    const crops = await items('c7c'); ok('Crop Search: the crops, sorted', crops.length === 7 && crops[0] === 'Cereals and Millets', crops.join(','));
    await pick('c7c', 'Cereals and Millets'); const sc = await items('c8s'); ok('sub crops of a crop', sc.includes('Ragi') && sc.includes('Maize'), sc.join(','));
    await pick('c8s', 'Ragi'); let g = await grid(); ok('Ragi: block, plot, area and yield, same blocks merged', g[0] === 'Block|Plot|CropArea(ha)|CropYield(Kgs)' && g.length > 2, g.slice(0, 4).join(' / '));
    ok('MapView shows with the table', await vis('#mapview'));
    await pick('c2b', 'H'); ok('Layout Search clears the crop search', (await p.textContent('#c7c .v')) === '' && !(await vis('#grid')));
    const plots = await items('c1p'); ok('plots of block H', plots.length > 5 && plots.includes('27'), plots.length);
    await pick('c1p', '27'); g = await grid(); ok('block H plot 27: crops grown there', g[0] === 'Crop|Subcrop|CropArea(ha)|CropYield(Kgs)' && g.some(r => /Cashew nut\|0\.784\|321/.test(r)), g.join(' / '));
    // Data Entry & Updation
    await tap('#c3'); ok('Data Entry: the frame, Save and Cancel off', await vis('#frame2') && await p.$eval('#cmdsav', e => e.classList.contains('dis')));
    await tap('#cmdadd'); await pick('c3b', 'H'); await pick('c4p', '27');
    const t3 = await p.inputValue('#text3'); ok('the area limit of the plot', /Maximum allowed area for this plot is .* hectare\.Already .* hectare is covered\./.test(t3), t3);
    await tap('#cmdsav'); ok('Save with missing details: the message', /Please enter complete details/.test(await msg()));
    const free = await p.evaluate(() => GK.plotsize.find(r => r[2] > 0.2 && r[1] !== 0 && !PLOTS.some(x => x[0] === r[0] && x[1] === r[1])));
    await tap('#cmdcan'); await tap('#cmdadd'); await pick('c3b', free[0]); await pick('c4p', String(free[1]));
    ok('an empty plot: only its size', (await p.inputValue('#text3')) === `Maximum allowed area for this plot is ${Math.round(free[2] * 1000) / 1000} hectare.`, await p.inputValue('#text3'));
    await pick('c6c', 'Orchard crops'); await pick('c5s', (await items('c5s'))[0]); await p.fill('#text1', '999'); await p.fill('#text2', '10');
    await tap('#cmdsav'); ok('an area over the limit is refused', /crop area exceeds\.The maximum value you are allowed to enter is/.test(await msg()));
    await p.fill('#text1', '0.001'); await p.fill('#text2', '7'); const before = await p.evaluate(() => PLOTS.length); await tap('#cmdsav');
    ok('Add: Data Saved', /Data Saved/.test(await msg()) && await p.evaluate(n => PLOTS.length === n + 1, before));
    await p.fill('#text1', 'ab1.5'); ok('only numbers can be typed for area', MODE === 'phone' || (await p.inputValue('#text1')) === '' || !/[a-z]/.test(await p.inputValue('#text1')));
    await p.reload(); await p.waitForFunction(() => typeof READY !== 'undefined'); ok('saved records stay after the page is opened again', await p.evaluate(n => PLOTS.length === n + 1, before));
    await tap('#sp_next'); await tap('#c3'); await tap('#cmdmod'); ok('Modify: "Modifies to" and the old values', await vis('#label12') && await vis('#c9a'));
    await pick('c3b', 'H'); await pick('c4p', '27'); await pick('c6c', (await items('c6c'))[0]); await pick('c5s', (await items('c5s'))[0]);
    const areas = await items('c9a'); await pick('c9a', areas[0]); await pick('c10y', (await items('c10y'))[0]);
    await p.fill('#text1', areas[0]); await p.fill('#text2', '55'); await tap('#cmdsav'); ok('Modify: Data Modified', /Data Modified/.test(await msg()));
    await tap('#cmdadd'); await tap('#cmdcan'); ok('Cancel: Add and Modify back', !(await p.$eval('#cmdadd', e => e.classList.contains('dis'))));
    // Reports
    await tap('#c10'); await tap('#menu div:text-is("Cropwise Report")'); let rp = await p.textContent('#rep');
    ok('Cropwise Report: grouped by sub crop', /Cropwise Report/.test(rp) && /Crop Area in Hectares/.test(rp) && (await p.$$eval('#rep .tree div', e => e.length)) > 10);
    await tap('#rep .tree div'); await tap('#repclose');
    await tap('#c10'); await tap('#menu div:text-is("Plotwise Report")'); rp = await p.textContent('#rep'); ok('Plotwise Report: by block and plot', /Plotwise Report/.test(rp) && (await p.$$eval('#rep .g2', e => e.length)) > 20); await tap('#repclose');
    await tap('#c9'); await p.waitForTimeout(1500); await p.evaluate(() => { window.__opened = window.__opened || []; window.open = u => { window.__opened.push(u); return null; }; }); await tap('#c9'); ok('Help opens the Readme', (await opened()).some(u => /Readme\.pdf/.test(u)));
    if (V2) { await tap('#c7'); await tap('#menu div:text-is("Botanical Garden")'); await tap('#blk8'); await p.waitForTimeout(600);
      ok('Version 2: names of 2026 in brackets in the species list', (await p.$$eval('#list1 [data-now]', e => e.length)) > 0, await p.$$eval('#list1 [data-now]', e => e.length));
      await tap('#nowbtn'); await p.waitForTimeout(400); if (await p.locator('#nowcard .pick').count()) { await tap('#nowcard .pick'); await p.waitForTimeout(300); } ok('Version 2: Names today', /Catalogue of Life/.test(await p.textContent('#nowcard')), (await p.textContent('#nowcard')).slice(0, 80)); await p.keyboard.press('Escape'); await p.evaluate(() => document.getElementById('nowcard')?.querySelector('.x')?.click()); }
    await tap('#c6'); ok('Back returns to the first screen', await vis('#splash'));
    await tap('#sp_exit'); ok('Exit ends the program with a way back', /is closed/.test(await p.textContent('body')));
  } catch (e) { ok('the test ran to the end', false, 'at ' + STEP + ': ' + e.message.slice(0, 300) + ' | drop: ' + await p.evaluate(() => { const d = document.getElementById('drop'); if (!d) return 'none'; const r = d.getBoundingClientRect(); return `${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}x${Math.round(r.height)} ${d.children.length} rows, scroll ${d.scrollTop}`; }).catch(() => '?')); }
  if (LIVE && fs.existsSync(path.join(__dirname, 'retry-busy.js'))) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
