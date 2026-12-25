// Full feature test of the Pest Identification Kit, run before every release.
// usage: node tests/pest-identification.test.js pest-identification [desktop|phone] [live|small]
const { chromium, devices } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'pest-identification', MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(WEB, u === '/' ? 'index.html' : u); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } }), p = await ctx.newPage(), errors = [], bad = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(80); }, txt = s => p.textContent(s), rows = s => p.evaluate(s => [...document.querySelectorAll(s)].map(e => e.textContent), s);
  const imgs = s => p.waitForFunction(s => { const l = [...document.querySelectorAll(s)]; return l.length && l.every(i => i.complete && i.naturalWidth > 0); }, s, { timeout: 30000 }).then(() => true, () => false);
  const D = JSON.parse(fs.readFileSync(path.join(WEB, 'data.js'), 'utf8').replace(/^window\.PI=/, '').replace(/;\s*$/, '')), name = new Map(D.pests.map(x => [x[0], x[1]]));
  const want = ch => { let m = D.pests.map(x => x[0]); ch.forEach(([k, s]) => { const r = new Set(D.parts[k][1].find(x => x[0] === s)[1]); m = m.filter(i => r.has(i)); }); return [...new Set(m.map(i => name.get(i)))].sort((a, b) => a.toLowerCase() < b.toLowerCase() ? -1 : 1); };
  const pick = async (k, s) => { await tap(`.ch[data-s="${s}"] > div`); };
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    const V2 = /-2$/.test(APP); ok('credit lines and version', new RegExp('Ganeshaiah.*Updated in 2026 by Dr. Sachin A. Rosario.*Version ' + (V2 ? 2 : 1)).test(await txt('#credit'))); ok('the page fits the screen', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    ok('opening screen', /Pest Identification Kit/.test(await txt('#win'))); await tap('#next'); await tap('#crop_Rice'); ok('a crop without data: a message', /Only maize/.test(await txt('#msg'))); await tap('#msgok');
    await tap('#crop_Maize'); ok('11 parts of the plant with their pictures', await p.locator('.part').count() === 11 && await imgs('.part img')); ok('54 pests', /Total Pests Present : 54/.test(await txt('#total')));
    await tap('#part2'); ok('Leaves: 14 characters with pictures', await p.locator('.ch').count() === 14 && await imgs('.ch img[src]')); await tap('.ch .blue'); ok('the blue button shows the picture', await imgs('#full')); await tap('#picclose');
    await pick(2, 'Aggregations of nymphs'); let r = await rows('#found .row'); ok('Aggregations of nymphs: as in the original program', r.join() === 'Peregrinus maidis' && await txt('#nmatch') === '1', r.join()); ok('the list of characters picked', (await rows('#picked .row')).join() === 'Leaves: Aggregations of nymphs');
    await tap('#back'); await tap('#part9'); ok('Stem after it: no crash (the original stopped here)', !errors.length && await p.locator('#none').count() === 1); await tap('#back');
    await tap('#clear'); ok('Clear', !(await rows('#picked .row')).length && await txt('#nmatch') === '');
    let n = 0, m = 0; for (const [k, P] of D.parts.entries()) for (const s of P[1]) { await p.evaluate(([k, s]) => { sel = PI.parts.map(() => []); sel[k] = [s]; part(k); }, [k, s[0]]); r = await rows('#found .row'); n++; if (r.join() === want([[k, s[0]]]).join()) m++; } ok('every character gives the right pests', n === m && n === 35, `${m}/${n}`);
    const pr = (() => { for (const [k, P] of D.parts.entries()) for (const a of P[1]) for (const c of P[1]) if (a !== c && a[1].some(i => c[1].includes(i)) && P[1].some(o => o !== a && o !== c && !o[1].some(i => a[1].includes(i) && c[1].includes(i)))) return [k, a[0], c[0]]; })();
    await p.evaluate(() => { sel = PI.parts.map(() => []); overview(); }); await tap('#part' + pr[0]); await pick(pr[0], pr[1]); await pick(pr[0], pr[2]); r = await rows('#found .row'); ok('two characters of one part: pests with both', r.length > 0 && r.join() === want([[pr[0], pr[1]], [pr[0], pr[2]]]).join(), pr.join(' | ') + ': ' + r.join());
    ok('only the characters of the pests left are shown', await p.locator('.ch').count() < D.parts[pr[0]][1].length, await p.locator('.ch').count());
    await pick(pr[0], pr[2]); ok('a second tap removes a character', (await rows('#picked .row')).join() === D.parts[pr[0]][0] + ': ' + pr[1]);
    const tw = (() => { for (const [k, P] of D.parts.entries()) for (const a of P[1]) for (const [k2, Q] of D.parts.entries()) if (k2 > k) for (const c of Q[1]) if (a[1].some(i => c[1].includes(i))) return [k, a[0], k2, c[0]]; })();
    await tap('#clear'); await tap('#part' + tw[0]); await pick(tw[0], tw[1]); await tap('#back'); await tap('#part' + tw[2]); await pick(tw[2], tw[3]); r = await rows('#found .row'); ok('two parts together', r.length > 0 && r.join() === want([[tw[0], tw[1]], [tw[2], tw[3]]]).join(), tw.join(' | ') + ': ' + r.join()); await tap('#back');
    const allp = await p.evaluate(() => PI.parts.flatMap((p, k) => p[1].map((s, j) => s[2] ? `ui/c/${k}_${j}f.webp` : null)).filter(Boolean)), miss = []; for (const u of allp) if (!LIVE && !fs.existsSync(path.join(WEB, u))) miss.push(u); ok('every picture is there', !miss.length, allp.length + ' pictures');
    if (V2) { const NOW = JSON.parse(fs.readFileSync(path.join(WEB, 'now', 'names.js'), 'utf8').replace(/^window\.NOW2026=/, '').replace(/;\s*$/, ''));
      const ch = Object.keys(NOW).find(k => NOW[k][0] && NOW[k][2] !== 'possible'), hit = (() => { for (const [k, P] of D.parts.entries()) for (const s of P[1]) if (want([[k, s[0]]]).includes(ch)) return [k, s[0]]; })();
      await p.evaluate(([k, s]) => { sel = PI.parts.map(() => []); sel[k] = [s]; part(k); }, hit); await p.waitForTimeout(300);
      ok('Version 2: a changed pest name shows its name of 2026', await p.evaluate(ch => [...document.querySelectorAll('#found .row')].some(r => r.textContent === ch && r.dataset.now), ch) , ch + ' -> ' + NOW[ch][0]);
      await tap('#nowbtn'); await p.waitForTimeout(400); ok('Names today: the card', /Catalogue of Life|Names on this screen/.test(await txt('#nowcard'))); await tap('#nowcard .x'); }
    await tap('#home'); ok('Home goes back to the crops', await p.locator('#crop_Maize').count() === 1); await tap('#exit2'); await p.waitForTimeout(500); ok('Exit closes the program with a way back', /is closed/.test(await p.textContent('body')));
  } catch (e) { ok('the test ran to the end', false, e.message.slice(0, 400)); }
  if (LIVE) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
