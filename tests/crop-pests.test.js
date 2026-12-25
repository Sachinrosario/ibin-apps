// Full feature test of Crop Pests, Natural Enemies & Pollinators, run before every release.
// usage: node tests/crop-pests.test.js crop-pests [desktop|phone] [small|live]   (small = pictures come from Jeeva Sampada's web copy)
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'crop-pests', MODE = process.argv[3] || 'desktop', SMALL = process.argv[4] === 'small', LIVE = process.argv[4] === 'live';
const ROOT = path.join(__dirname, '..', 'apps'), JS = path.join(ROOT, 'jeeva-sampada', 'web', 'croppest');
const MIME = { '.html': 'text/html', '.htm': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp' };
const BIGF = ['Documents/', 'Pollinators/', 'natural enemies images/', 'pest images/', 'pollinator images/', 'vector images/'];
// Windows does not mind upper and lower case in file names, the web does: files are looked up exactly
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]); let f = null;
  if (u.startsWith('/app/')) { const rel = u.slice(5) || 'index.html'; f = BIGF.some(b => rel.startsWith(b)) ? (SMALL ? null : path.join(JS, rel)) : path.join(ROOT, APP, 'web', rel); }
  if (!f || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0);
const results = []; let failed = 0;
const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  const p = await ctx.newPage(), errors = [], bad = [], dialogs = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('dialog', d => { dialogs.push(d.message()); d.dismiss(); });
  p.on('response', r => { const u = r.url(); if (r.status() >= 400 && !(SMALL && /\/app\//.test(u) && BIGF.some(x => decodeURIComponent(u).includes('/app/' + x)))) bad.push(r.status() + ' ' + u); });
  if (!LIVE) await ctx.route('https://sachinrosario.github.io/ibin-apps/jeeva-sampada/croppest/**', rt => { const f = path.join(JS, decodeURIComponent(rt.request().url().split('/croppest/')[1])); fs.existsSync(f) ? rt.fulfill({ path: f, contentType: MIME[path.extname(f).toLowerCase()] }) : rt.fulfill({ status: 404, body: '' }); });
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/app/index.html`);
    await p.waitForFunction(() => typeof status === 'object' && LAY && document.querySelectorAll('#stage img').length > 2, null, { timeout: 90000 }); await p.waitForTimeout(500);
    const S = await p.evaluate(() => { const r = document.getElementById('stage').getBoundingClientRect(); return { x: r.left, y: r.top, k: r.width / 1024, fits: document.documentElement.scrollWidth <= innerWidth + 1 }; });
    const tap = async (x, y) => { const X = S.x + x * S.k, Y = S.y + y * S.k; if (MODE === 'phone') await p.touchscreen.tap(X, Y); else await p.mouse.click(X, Y); await p.waitForTimeout(200); };
    ok('the opening screen shows with both credit lines and the version', /Ganeshaiah.*Sachin A\. Rosario.*Version [12]/.test(await p.evaluate(() => document.getElementById('stage').textContent)));
    ok('the page fits the screen', S.fits);
    const G4 = await p.evaluate(() => Object.fromEntries(Object.entries(G).map(([k, g]) => [k, g.master.length])));
    ok('four databases are loaded', Object.values(G4).every(n => n > 50), JSON.stringify(G4));
    // the menus, by clicking them
    for (const [k, x, n] of [['pest', 30, 3], ['vec', 78, 3], ['ne', 148, 3], ['poll', 228, 2]]) {
      await tap(x, 28); ok(`menu "${k}" opens`, await p.evaluate(() => !!menu)); await tap(x, 28); ok(`menu "${k}" closes`, await p.evaluate(() => !menu));
      await tap(x, 28); await tap(x + 10, 49); ok(`${k}: Scientific Name opens its dialog`, await p.evaluate(() => !!child && child.querySelector('img') !== null && grp !== null)); await p.evaluate(() => child.close());
    }
    await tap(277, 28); ok('Links opens', await p.evaluate(() => !!child));
    for (const [i, x] of [[0, 60], [1, 130], [2, 230], [3, 330], [4, 415]]) { const r = await p.evaluate(() => { const [a, b] = [child.offsetLeft, child.offsetTop]; return [a, b]; }); await tap(r[0] + x, r[1] + 44); ok('Links view ' + (i + 1) + ' opens', await p.evaluate(() => !!child)); }
    await tap(318, 28); ok('Credits opens', await p.evaluate(() => !!child)); await p.evaluate(() => child.close());
    // dialogs and searches, through the program's own functions
    const dlg = await p.evaluate(() => { const out = []; for (const g of ['pest', 'vec', 'ne', 'poll']) { try { dlgSci(g); child.close(); } catch (e) { out.push(g + ' sci ' + e.message); } if (g !== 'poll') try { dlgCommon(g); child.close(); } catch (e) { out.push(g + ' cm ' + e.message); } } return out; });
    ok('all name dialogs open', !dlg.length, dlg.join('; '));
    const srch = await p.evaluate(() => [['pest', 'host'], ['pest', 'level'], ['pest', 'stage'], ['vec', 'dis'], ['vec', 'crop'], ['ne', 'host'], ['ne', 'stage'], ['ne', 'pest'], ['poll', 'cm'], ['poll', 'sci']].map(([g, k]) => { const m = searchData(g, k); let miss = 0, n = 0; for (const s of m.values()) for (const id of s) { n++; if (!G[g].by.has(id)) miss++; } search(g, k); const w = !!child; child.close(); return [g + '/' + k, m.size, n, miss, w]; }));
    for (const [k, n, r, miss, w] of srch) ok('search ' + k, n > 0 && r > miss && w, `${n} choices, ${r} matches`);
    // every species of every group: all its buttons, its pictures and its web page
    const names = await p.evaluate(() => PD && 1);
    for (const g of ['pest', 'vec', 'ne', 'poll']) {
      const r = { n: G4[g], err: [], opened: 0, pics: [], pages: [] };
      for (let from = 0; from < G4[g]; from += 120) { const c = await p.evaluate(([g, from]) => { const err = [], pics = new Set(), pages = new Set(); let opened = 0; showToolbar(g);
        const open = window.open; window.open = () => null;
        for (const m of G[g].master.slice(from, from + 120)) { try { setSpecies(m.id); C().btns.forEach((k, i) => { if (!enabled(i)) return; if (k === 'html') { pages.add(htmlOf(m.id)); return; } if (k === 'img') imgs(m.id).forEach(x => pics.add(x)); else { press(i); ACT[k](); opened++; } }); } catch (e) { err.push(m.n + ': ' + e.message); } }
        window.open = open; if (child) child.close(); return { err, opened, pics: [...pics], pages: [...pages] }; }, [g, from]);
        r.err.push(...c.err); r.opened += c.opened; r.pics.push(...c.pics); r.pages.push(...c.pages); await p.waitForTimeout(40); }
      ok(`${g}: all ${r.n} species open with every button`, !r.err.length, r.err.length ? r.err.slice(0, 3).join('; ') : r.opened + ' windows');
      if (!LIVE) { const no = f => !fs.existsSync(path.join(JS, f)); const mp = r.pics.filter(no), mh = r.pages.filter(no); ok(`${g}: every picture is there`, !mp.length, mp.length ? mp.length + ' missing: ' + mp.slice(0, 3).join(', ') : r.pics.length + ' pictures'); ok(`${g}: every web page is there`, !mh.length, mh.length ? mh.length + ' missing: ' + mh.slice(0, 3).join(', ') : r.pages.length + ' pages'); }
      if (r.pics.length) { const w = await p.evaluate(async g => { showToolbar(g); const m = G[g].master.find(m => (grp = g, imgs(m.id).length)); setSpecies(m.id); ACT.img(); const im = child.querySelectorAll('img'); await new Promise(r => setTimeout(r, 2500)); return [...im].map(i => i.naturalWidth); }, g); ok(`${g}: a picture is shown in the picture window`, w.length > 1 && w.every(x => x > 0), w.join(',')); }
      if (r.pages.length) { const u = await p.evaluate(x => new URL(BIG(x), location.href).href, r.pages[0]); const q = await p.evaluate(async u => { try { const r = await fetch(u); return [r.status, (await r.text()).length]; } catch (e) { return [0, 0]; } }, u).catch(() => [0, 0]); ok(`${g}: a web page opens`, q[0] === 200 && q[1] > 200, q.join(' ')); }
    }
    if (/-2$/.test(APP)) {   // Version 2: the names of 2026
      ok('Version 2: the screen says so', await p.evaluate(() => /^2\./.test(VERSION)));
      const c = await p.evaluate(() => { const o = { n: 0, known: 0, ch: 0, err: [], pick: null }; for (const g of ['pest', 'vec', 'ne', 'poll']) { showToolbar(g); for (const m of G[g].master) { o.n++; const w = (m.g + ' ' + m.s).replace(/\s+/g, ' ').trim(); try { setSpecies(m.id); } catch (e) { o.err.push(w); continue; } const r = NOW2026[w]; if (r) o.known++; if (nowName(w)) { o.ch++; if (!o.pick && r && r[5] && g === 'pest') o.pick = [g, m.id, w]; } } } return o; });
      ok('Version 2: every species opens with its current name looked up', !c.err.length && c.known > 5000 && c.ch > 1000, `${c.n} entries, ${c.known} looked up, ${c.ch} with another name today`);
      await p.evaluate(([g, id]) => { showToolbar(g); setSpecies(id); }, c.pick); await p.waitForTimeout(300);
      const br = await p.evaluate(n => [...document.querySelectorAll('[data-now]')].filter(e => e.dataset.sci === n).map(e => e.textContent + ' (' + e.dataset.now + ')')[0], c.pick[2]); ok('Version 2: current name in brackets', !!br, br);
      const press = s => p.locator(s)[MODE === 'phone' ? 'tap' : 'click'](); await press('#nowbtn'); await p.waitForFunction(() => /BOLD Systems/.test((document.querySelector('#nowcard .more') || {}).textContent || ''), null, { timeout: 30000 }); const t = await p.textContent('#nowcard');
      ok('Version 2: the "Names today" card', /Catalogue of Life \(2026\)/.test(t) && /Family now/.test(t) && /IUCN Red List now/.test(t) && /DNA \(GenBank/.test(t) && /Synonyms now/.test(t) && /Common names now/.test(t) && !/undefined|\[object/.test(t), t.slice(0, 220)); await press('#nowcard .x'); ok('Version 2: the card closes', await p.locator('#nowcard').count() === 0);
    }
    await p.evaluate(() => { if (child) child.close(); window.close = () => {}; }); await tap(1014, 11); await p.waitForTimeout(500); ok('Close ends the program with a way back', /Open it again/.test(await p.evaluate(() => document.body.textContent)));
    if (LIVE) await require('./retry-busy.js')(bad);
    ok('no page errors', !errors.length, errors.slice(0, 3).join(' | ')); ok('no failed downloads', !bad.length, bad.slice(0, 4).join(' | ')); ok('no unexpected messages', !dialogs.length, dialogs.slice(0, 2).join(' | '));
  } catch (e) { results.push('CRASH ' + e.message.split('\n')[0]); failed++; }
  console.log(results.join('\n')); console.log(failed ? `\n${failed} FAILED` : `\nALL PASSED (${results.length} checks)`);
  await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
