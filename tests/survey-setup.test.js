// Full feature test of Survey Setup, run before every release.
// usage: node tests/survey-setup.test.js survey-setup [desktop|phone] [live]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'survey-setup', MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(WEB, u === '/' ? 'index.html' : u); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
// personal details that must never appear on any screen (names of the team excepted)
const PRIVATE = /\b(Hindu|Muslim|Christian)\b|GPS[NSEW]?\b|Interviewer\b(?!code|date)/;
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(200); };
  const vis = s => p.$eval(s, e => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0).catch(() => false);
  const fits = s => p.$eval(s, e => { const r = e.getBoundingClientRect(); return r.left >= -1 && r.top >= -1 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1; });
  const chart = () => p.$eval('#mschart', e => ({ paths: e.querySelectorAll('path,circle').length, rects: e.querySelectorAll('rect').length, t: e.textContent }));
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 }); await p.waitForTimeout(500);
    ok('credit lines and version', /Ganeshaiah.*Updated in 2026 by Dr. Sachin A. Rosario.*Version 1/.test(await p.textContent('#credit')));
    ok('splash: title, logos and buttons of the original', /Agricultural Transition in the Indian Rural-Urban Interface/.test(await p.textContent('#splash')) && await vis('#sp_team') && await vis('#sp_next') && await vis('#sp_exit') && await fits('#splash'));
    ok('all the pictures load', await p.evaluate(async () => { const urls = [...document.querySelectorAll('.pic')].map(e => getComputedStyle(e).backgroundImage.match(/url\("?(.*?)"?\)/)?.[1]).filter(Boolean); const r = await Promise.all(urls.map(u => fetch(u).then(x => x.ok))); return r.length > 10 && r.every(Boolean); }));
    await tap('#sp_team');
    const team = await p.textContent('#team');
    ok('Team: the five team members', ['Ellen Hoffmann', 'Andreas Buerkert', 'Chinnappa B.V. Reddy', 'Ganeshaiah K.N', 'Ramakrishna Parama'].every(n => team.includes(n)) && await fits('#team'));
    await tap('#cr_back'); ok('Team: back closes it', !(await vis('#team')));
    await tap('#sp_next'); ok('Continue opens Data Recovery Modules', await vis('#first') && !(await vis('#splash')) && await fits('#first'));
    // Data Entry: the survey database without personal details
    await tap('#fi_entry'); ok('Data Entry: the tables of the survey database', (await p.$$('#tables .row')).length === 12 && await vis('#dataentry'));
    ok('Data Entry: the first table open', (await p.getAttribute('#tableview', 'data-t')) === 'full' && (await p.$$('#tableview tr')).length === 64);
    let allText = '';
    for (const t of await p.$$eval('#tables .row', e => e.map(x => x.dataset.t))) { await tap(`#tables .row[data-t="${t}"]`); allText += await p.textContent('#tableview'); }
    ok('Data Entry: every table opens', allText.length > 5000);
    ok('Data Entry: no names, addresses, GPS, religion or home towns', !PRIVATE.test(allText) && !/\bAddress\b|\bName1\b|hometown|religion/i.test(await p.$$eval('#tableview th', e => e.map(x => x.textContent).join(' '))), (allText.match(PRIVATE) || [''])[0]);
    await tap('#dataentry .cb'); ok('Data Entry: closes', !(await vis('#dataentry')));
    // Data Analysis menu → Analysis Chart
    await tap('#fi_analysis'); ok('Data Analysis: the menu of the original', /Analysis Chart/.test(await p.textContent('#menu')) && /Graphical Analysis/.test(await p.textContent('#menu')));
    await tap('#menu div:has-text("Analysis Chart")');
    const g = await p.textContent('#grid');
    ok('Analysis Chart: the summary table, Urban, Peri urban and Rural', (await p.$$('#sumgrid tr')).length === 28 && /Peri urban/.test(g) && /Particulars/.test(g) && await fits('#grid'));
    await tap('#grid .cb'); ok('Analysis Chart: closing goes back to the modules', await vis('#first') && !(await vis('#grid')));
    await tap('#fi_analysis'); await tap('#menu div:has-text("Graphical Analysis")');
    ok('Graphical Analysis: opens, Urban and Pie Chart chosen, chart empty', await vis('#chart') && (await chart()).paths === 0 && await fits('#chart'));
    const items = await p.$$eval('#chart .opt2[id^="i_"]', e => e.map(x => x.id)); let allOk = true, bars = true;
    for (const id of items) for (const a of ['a_u', 'a_p', 'a_r']) { await tap('#' + a); await tap('#' + id); const c = await chart(); if (!(c.paths > 0 || /No data/.test(c.t))) allOk = false; }
    ok('Graphical Analysis: all 13 items × 3 areas draw a pie chart', items.length === 13 && allOk);
    await tap('#t_bar');
    for (const id of items) { await tap('#' + id); const c = await chart(); if (!(c.rects > 0 || /No data/.test(c.t))) bars = false; }
    ok('Graphical Analysis: all 13 items draw a bar chart', bars);
    await tap('#a_u'); await tap('#i_0'); ok('Livestock count, Urban: the counts of the original (Cattle 51)', /Cattle/.test((await chart()).t) && /51/.test((await chart()).t));
    await tap('#monthly'); ok('Monthly Income Statement picture', await vis('#statement') && (await p.getAttribute('#statement .pic', 'data-pic')) === 'month' && await fits('#statement')); await tap('#statement .cb');
    await tap('#annual'); ok('Annual Income Statement picture', (await p.getAttribute('#statement .pic', 'data-pic')) === 'year'); await tap('#statement .cb');
    await tap('#chart .cb'); ok('Graphical Analysis: closing goes back', await vis('#first'));
    // Data Search through Map: survey areas only
    await tap('#fi_search'); ok('Survey Points: the map of the survey areas', await vis('#mainwin') && (await p.$$('#mapframe .area')).length === 6 && await fits('#mainwin'));
    ok('the tree is empty at the start', /No Records/.test(await p.textContent('#tree')));
    await tap('#viewdetails'); ok('View Details with nothing chosen: the message', /No Places/.test(await p.textContent('#msg'))); await tap('#msgok');
    const click = async id => { const bx = await p.locator(`#mapframe .area[data-id="${id}"] circle`).boundingBox(); MODE === 'phone' ? await p.touchscreen.tap(bx.x + bx.width / 2, bx.y + bx.height / 2) : await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await p.waitForTimeout(250); };
    await click('U2'); const tr = await p.textContent('#tree');
    ok('clicking an area: Selected Places shows the area and its household codes', /U2/.test(tr) && /23 households/.test(tr) && (await p.$$('#tree .kid')).length === 23, tr.slice(0, 80));
    await tap('#viewdetails'); const dt = await p.textContent('#details');
    ok('View Details: the households of the area without personal details', (await p.getAttribute('#details .tbl', 'data-n')) === '23' && !PRIVATE.test(dt) && await fits('#details')); await tap('#details .cb');
    await tap('#tool3'); await click('R1'); const z = await p.$eval('#mapframe .area[data-id="R1"] circle', e => +e.getAttribute('cx'));
    ok('Zoom in tool', (await p.$$eval('#mapframe circle', e => e.length)) === 6);
    await tap('#entire'); ok('View Entire layer brings all areas back', (await p.$$eval('#mapframe circle', e => e.filter(c => +c.getAttribute('cx') > 0 && +c.getAttribute('cx') < 604 && +c.getAttribute('cy') > 0 && +c.getAttribute('cy') < 586).length)) === 6);
    await tap('#tool2'); const before = await p.$eval('#mapframe .area[data-id="R1"] circle', e => +e.getAttribute('cx')); const mb = await p.locator('#mapframe').boundingBox();
    if (MODE === 'phone') await p.evaluate(() => { const f = document.getElementById('mapframe'), r = f.getBoundingClientRect(); dispatchEvent(new PointerEvent('pointerdown', { clientX: r.left + 100, clientY: r.top + 100, bubbles: true })); f.dispatchEvent(new PointerEvent('pointerdown', { clientX: r.left + 100, clientY: r.top + 100, bubbles: true })); dispatchEvent(new PointerEvent('pointerup', { clientX: r.left + 180, clientY: r.top + 100 })); });
    else { await p.mouse.move(mb.x + 100, mb.y + 100); await p.mouse.down(); await p.mouse.move(mb.x + 180, mb.y + 100, { steps: 4 }); await p.mouse.up(); }
    await p.waitForTimeout(200); ok('Pan tool moves the map', Math.abs((await p.$eval('#mapframe .area[data-id="R1"] circle', e => +e.getAttribute('cx'))) - before) > 30);
    await tap('#tool0'); await tap('#entire'); await click('R3'); ok('another area: R3 with 6 households', /6 households/.test(await p.textContent('#tree')));
    ok('the map shows no household points', (await p.$$('#mapframe circle')).length === 6);
    await tap('#mapback'); ok('Back returns to the modules', await vis('#first') && !(await vis('#mainwin')));
    await tap('#fi_quit'); ok('Quit closes the program', /closed/.test(await p.textContent('body')));
    ok('no errors on the page', !errors.length, errors.join('; ')); ok('no missing files', !bad.length, bad.join('; '));
  } catch (e) { ok('test ran to the end', false, e.message.split('\n')[0]); }
  await b.close(); srv.close(); console.log(`Survey Setup ${MODE}\n` + results.join('\n') + `\n${results.length - failed}/${results.length} passed`); process.exit(failed ? 1 : 0);
})();
