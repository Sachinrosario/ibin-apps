// Full feature test of Insert Folder Names, run before every release.
// A pretend folder stands in for the computer's folder picker (and, second, for a folder upload).
// usage: node tests/insert-folder-names.test.js insert-folder-names [desktop|phone] [live]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'insert-folder-names', MODE = process.argv[3] || 'desktop', LIVE = process.argv[4] === 'live', WEB = path.join(__dirname, '..', 'apps', APP, 'web');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(WEB, u === '/' ? 'index.html' : u); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
// the pretend folder: Insects with three species folders (one empty) and two loose files
const TREE = { name: 'Insects', files: ['list.xls', 'Thumbs.db'], dirs: [
  { name: 'Acanthaspis rama', files: ['b2.jpg', 'A1.jpg', 'desktop.ini'], dirs: [{ name: 'Old', files: ['x.jpg'], dirs: [] }] },
  { name: 'adalia tetraspilota', files: [], dirs: [] },
  { name: 'Ablerus delhiensis', files: ['c.JPG'], dirs: [] }] };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext({ acceptDownloads: true, ...(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } }) });
  const p = await ctx.newPage(), errors = [], bad = []; p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  await p.addInitScript(T => { const mk = d => ({ kind: 'directory', name: d.name, async *values() { for (const s of d.dirs) yield mk(s); for (const f of d.files) yield { kind: 'file', name: f }; } }); window.showDirectoryPicker = async () => mk(T); }, TREE);
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(150); };
  const dbl = async t => { const l = p.locator(`#dir .row:has-text("${t}")`).first(); if (MODE === 'phone') { await l.tap(); await p.waitForTimeout(100); await l.tap(); } else await l.dblclick(); await p.waitForTimeout(250); };
  const rows = s => p.$$eval(s, e => e.map(x => x.textContent.trim()));
  const run = async id => { const [d] = await Promise.all([p.waitForEvent('download', { timeout: 10000 }), tap('#' + id)]); const t = fs.readFileSync(await d.path(), 'latin1'); const m = await p.textContent('#msg'); await tap('#msgok'); return { name: d.suggestedFilename(), t, m }; };
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    ok('credit lines and version', /Ganeshaiah.*Updated in 2026 by Dr. Sachin A. Rosario.*Version 1/.test(await p.textContent('#credit')));
    ok('the page fits the screen', await p.evaluate(() => { const r = document.getElementById('win').getBoundingClientRect(); return r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && document.documentElement.scrollWidth <= innerWidth; }));
    const txt = await p.textContent('#win');
    ok('the window of the original', /Insert contents/.test(txt) && /Select Drive/.test(txt) && /Select Folder/.test(txt) && /To select the folder Double click on it/.test(txt) && /saved in C drive with the name folderlist/.test(txt));
    ok('the file list is hidden at the start', await p.$eval('#files', e => getComputedStyle(e).display === 'none'));
    await tap('#drive'); await p.waitForTimeout(300);
    ok('choosing a folder: its name in the drive box', (await p.textContent('#drive .v')) === 'Insects');
    ok('the folder list: the folder open, its folders inside, sorted as Windows sorts', (await rows('#dir .row')).join('|') === 'Insects|Ablerus delhiensis|Acanthaspis rama|adalia tetraspilota', (await rows('#dir .row')).join('|'));
    ok('the file list appears with the files of the folder (hidden files left out)', (await rows('#files .row')).join('|') === 'list.xls');
    let r = await run('onlyfolders');
    ok('only folder names: folderlist.txt', r.name === 'folderlist.txt' && r.t === 'Ablerus delhiensis\r\nAcanthaspis rama\r\nadalia tetraspilota\r\n', JSON.stringify(r.t));
    ok('the message of the original', r.m.includes('Data inserted'));
    r = await run('withfiles');
    ok('folder names with files: path, four spaces, file', r.t === 'Insects\\Ablerus delhiensis\\c.JPG    c.JPG\r\nInsects\\Acanthaspis rama\\A1.jpg    A1.jpg\r\nInsects\\Acanthaspis rama\\b2.jpg    b2.jpg\r\n', JSON.stringify(r.t));
    ok('and the file list shows the files of the last folder, as in the original', (await rows('#files .row')).length === 0);
    await dbl('Acanthaspis rama');
    ok('double click opens a folder', (await rows('#dir .row')).join('|') === 'Insects|Acanthaspis rama|Old' && (await rows('#files .row')).join('|') === 'A1.jpg|b2.jpg', (await rows('#dir .row')).join('|'));
    r = await run('withfiles'); ok('the lists start from the open folder', r.t === 'Insects\\Acanthaspis rama\\Old\\x.jpg    x.jpg\r\n', JSON.stringify(r.t));
    await dbl('Insects'); ok('double click on a folder above goes back up', (await rows('#dir .row')).length === 4);
    // without the folder picker (Firefox, Safari): the folder is uploaded
    ok('a folder upload builds the same folders', await p.evaluate(() => { const f = n => ({ webkitRelativePath: n, name: n.split('/').pop() }); const t = fromUpload(['Pics/b/2.jpg', 'Pics/a/1.jpg', 'Pics/top.jpg', 'Pics/a/Thumbs.db'].map(f)); return t.name === 'Pics' && t.kids.map(k => k.name).join() === 'a,b' && t.kids[0].files.map(x => x.name).join() === '1.jpg' && t.files.length === 1; }));
    await tap('#close'); await p.waitForTimeout(500); ok('Close ends the program with a way back', /is closed/.test(await p.textContent('body')));
  } catch (e) { ok('the test ran to the end', false, e.message.slice(0, 400)); }
  if (LIVE && fs.existsSync(path.join(__dirname, 'retry-busy.js'))) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
