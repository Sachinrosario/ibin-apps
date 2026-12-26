// Full feature test of Ficus Keys (Version 1 and Version 2), run before every release.
// usage: node tests/ficus-keys.test.js <ficus-keys|ficus-keys-2> [desktop|phone] [live]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'ficus-keys', V2 = /-2$/.test(APP), MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(WEB, u === '/' ? 'index.html' : u); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
const COLS = ['Habitat', 'Habit', 'Latex', 'Aerial Roots', 'Leaf Tip', 'Fruit', 'Leaf Texture', 'Leaf Base', 'Fruit Colour', 'Leaf Arrangement', 'Leaf Shape', 'Leaf Margin', 'Fruit Arrangement', 'Fruit Shape'];
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(80); };
  // the list texts without the names of 2026 that Version 2 adds in brackets
  const rows = s => p.evaluate(s => [...document.querySelectorAll(s)].map(e => (e.firstChild && e.firstChild.nodeType === 3 && e.childNodes.length === 1 ? e.textContent : [...e.childNodes].filter(n => !(n.nodeType === 1 && n.classList.contains('nowtag'))).map(n => n.textContent).join('')).trim()), s);
  const drop = async () => { await tap('#cb i'); const t = await rows('#drop .opt'); await tap('#cb i'); return t; };
  const pick = async v => { await tap('#cb i'); const o = p.locator(`#drop .opt:text-is("${v}")`); if (!await o.count()) { await tap('#cb i'); return false; } await o.evaluate(e => e.scrollIntoView({ block: 'center' })); await p.waitForTimeout(100); await tap(`#drop .opt:text-is("${v}")`); return true; };
  const option = i => tap(`#o${i}`), msg = async re => { if (!await p.locator('#msg').count()) return false; const t = await p.textContent('#msg'); await tap('#msgok'); return re.test(t); };
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    ok('credit lines and version', new RegExp('Ganeshaiah.*Updated in 2026 by Dr. Sachin A. Rosario.*Version ' + (V2 ? 2 : 1)).test(await p.textContent('#credit')));
    ok('the page fits the screen', await p.evaluate(() => { const r = document.getElementById('win').getBoundingClientRect(); return r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && document.documentElement.scrollWidth <= innerWidth; }));
    ok('the window of the original', /Identification Keys/.test(await p.textContent('#win .cap')) && (await rows('.opt1 span')).join('|') === COLS.join('|'));
    ok('18 species, 14 characters', await p.evaluate(() => FK.rows.length === 18 && FK.cols.length === 15 && FK.rows.every(r => r.length === 15)));
    ok('every state written into the program is one the database has', await p.evaluate(() => Object.entries(HARD).every(([c, a]) => { const i = FK.cols.indexOf(c), s = new Set(FK.rows.map(r => r[i])); return a.length === s.size && a.every(x => s.has(x)); })));
    // start: Habitat is on and the combo box is empty, as in the original
    ok('at the start Habitat is on and the combo box is empty', await p.evaluate(() => sel === 0) && (await drop()).length === 0);
    await option(0); ok('clicking Habitat again changes nothing (the button is already on)', (await drop()).length === 0);
    await option(1); ok('Habit: Tree and Shrubs, in the order of the program', (await drop()).join('|') === 'Tree|Shrubs');
    await pick('Tree'); let l1 = await rows('#l1 .row'), l2 = await rows('#l2 .row');
    ok('Tree: the chosen state is listed', l1.join('|') === 'Habit: Tree', l1.join('|'));
    ok('Tree: the 13 trees, sorted', l2.length === 13 && l2.join('|') === [...l2].sort((a, b) => a.toLowerCase() < b.toLowerCase() ? -1 : 1).join('|') && l2.includes('Ficus religiosa') && !l2.includes('Ficus hispida'), l2.length);
    await option(0); ok('Habitat now offers only the habitats of the trees', (await drop()).join('|') === 'Hemiphytes|Soil - Ground');
    await pick('Hemiphytes'); l1 = await rows('#l1 .row'); l2 = await rows('#l2 .row');
    ok('two states listed in the order of table temp', l1.join('|') === 'Habitat: Hemiphytes|Habit: Tree', l1.join('|'));
    ok('trees of Hemiphytes', l2.join('|') === 'Ficus religiosa|Ficus rumphii|Ficus talboti|Ficus tomentosa|Ficus virens', l2.join('|'));
    await option(8); ok('Fruit Colour narrows to those five', (await drop()).join('|') === 'Green|Grey|Purple|White', (await drop()).join('|'));
    await pick('White'); l2 = await rows('#l2 .row'); ok('White fruits: two species', l2.join('|') === 'Ficus rumphii|Ficus virens', l2.join('|'));
    await option(8); await pick('Purple'); ok('changing a chosen state: the message of the original', await msg(/This Combination doesn't exists/));
    ok('and the lists stay as the original leaves them', (await rows('#l1 .row')).join('|') === 'Habitat: Hemiphytes|Habit: Tree|Fruit Colour: Purple' && (await rows('#l2 .row')).length === 0);
    await option(3); ok('after an empty result a character offers nothing', (await drop()).length === 0);
    await tap('#clear'); ok('Clear empties both lists and turns Habitat on', (await rows('#l1 .row')).length === 0 && (await rows('#l2 .row')).length === 0 && await p.evaluate(() => sel === 0 && clause.length === 0 && Object.values(temp).every(v => v === ' ')));
    await option(2); ok('after Clear the full lists come back', (await drop()).join('|') === 'Absent|Present'); await pick('Absent'); l2 = await rows('#l2 .row'); ok('Latex absent: 6 species', l2.length === 6, l2.join('|'));
    await tap('#clear');
    // every species is reached by choosing its 14 states one after the other
    let reach = 0; const all = await p.evaluate(() => FK.rows);
    for (const r of all.slice(0, MODE === 'phone' ? 3 : 18)) { for (let i = 0; i < 14; i++) { await option(i === 0 ? 13 : i); if (i === 0) await option(0); if (!await pick(r[i + 1])) break; } if ((await rows('#l2 .row')).includes(r[0])) reach++; await tap('#clear'); }
    ok('every species is found by its own 14 states', reach === (MODE === 'phone' ? 3 : 18), reach);
    if (V2) {
      const NOW = JSON.parse(fs.readFileSync(path.join(WEB, 'now', 'names.js'), 'utf8').replace(/^window\.NOW2026=/, '').replace(/;\s*$/, ''));
      ok('Version 2: every name of the program was looked up', all.every(r => r[0] in NOW), Object.keys(NOW).length);
      const ch = all.map(r => r[0]).find(n => NOW[n] && NOW[n][0] && NOW[n][2] !== 'possible');
      if (ch) { const r = all.find(x => x[0] === ch); await option(1); await pick(r[2]); await p.waitForTimeout(500);
        const tag = await p.evaluate(n => { const e = [...document.querySelectorAll('#l2 .row')].find(x => x.textContent.startsWith(n)); return e ? (e.getAttribute('data-now') || e.querySelector('.nowtag')?.textContent || e.textContent) : ''; }, ch);
        ok('a changed name: its name of 2026 in brackets', tag.includes(NOW[ch][0]), ch + ' -> ' + NOW[ch][0] + ' / ' + tag);
        await tap('#nowbtn'); await p.waitForTimeout(400); ok('Names today: the names on the screen, with their names of 2026', (await p.textContent('#nowcard')).includes(ch + ' (' + NOW[ch][0] + ')'));
        await tap(`#nowcard .pick:has-text("${ch}")`); await p.waitForTimeout(400); const card = await p.textContent('#nowcard'); ok('Names today: the card of a name', /Catalogue of Life/.test(card) && /Family now/.test(card) && /IUCN Red List now/.test(card) && /DNA/.test(card), card.slice(0, 80)); await tap('#nowcard .x'); await tap('#clear'); }
      else ok('Version 2: a changed name to show', false);
    }
    await tap('#close'); await p.waitForTimeout(500); ok('Close ends the program with a way back', /is closed/.test(await p.textContent('body')));
  } catch (e) { ok('the test ran to the end', false, e.message.slice(0, 400)); }
  if (LIVE) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
