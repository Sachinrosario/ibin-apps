// Full feature test of ITK of North East India, run before every release.
// usage: node tests/itk.test.js itk-ne-india [desktop|phone] [small|live]
//   small: the reference PDFs are left out, as in the installers; the program must fetch them from the IBIN site
const { chromium, devices } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const APP = process.argv[2] || 'itk-ne-india', MODE = process.argv[3] || 'desktop', SMALL = process.argv[4] === 'small', LIVE = process.argv[4] === 'live';
const ROOT = path.join(__dirname, '..', 'apps'), WEB = path.join(ROOT, APP, 'web'), V1 = path.join(ROOT, 'itk-ne-india', 'web'), SITE = 'https://sachinrosario.github.io/ibin-apps/itk-ne-india/';
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.pdf': 'application/pdf', '.pfb': 'application/octet-stream' };
const send = (r, f) => { if (!f || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Access-Control-Allow-Origin': '*' }); fs.createReadStream(f).pipe(r); };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); send(r, /^\/source\//.test(u) ? (SMALL ? '' : path.join(fs.existsSync(path.join(WEB, 'source')) ? WEB : V1, u)) : path.join(WEB, u === '/' ? 'index.html' : u)); }).listen(0);
const results = []; let failed = 0; const ok = (n, c, x) => { results.push(`${c ? 'PASS' : 'FAIL'}  ${n}${x !== undefined && x !== '' ? '  (' + x + ')' : ''}`); if (!c) failed++; };
const D = JSON.parse(fs.readFileSync(path.join(WEB, 'data.js'), 'utf8').replace(/^window\.ITK=/, '').replace(/;\s*$/, ''));
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext(MODE === 'phone' ? { ...devices['iPhone 13 landscape'], isMobile: true, hasTouch: true } : { viewport: { width: 1366, height: 768 } }), p = await ctx.newPage(), errors = [], bad = [], webAsked = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('response', r => { if (r.status() >= 400 && !(SMALL && /localhost.*\/source\//.test(r.url()))) bad.push(r.status() + ' ' + r.url()); });
  if (SMALL) await p.route(SITE + 'source/**', (rt) => { const u = decodeURIComponent(rt.request().url().slice(SITE.length)); webAsked.push(u); const f = path.join(V1, u); rt.fulfill(fs.existsSync(f) ? { status: 200, body: fs.readFileSync(f), headers: { 'Content-Type': 'application/pdf', 'Access-Control-Allow-Origin': '*' } } : { status: 404, body: '' }); });
  const tap = async s => { const l = p.locator(s).first(); MODE === 'phone' ? await l.tap({ timeout: 8000 }) : await l.click({ timeout: 8000 }); await p.waitForTimeout(60); };
  const txt = s => p.textContent(s), vis = s => p.locator(s).first().isVisible(), cnt = s => p.locator(s).count(), val = s => p.inputValue(s);
  const rows = s => p.evaluate(s => [...document.querySelectorAll(s)].map(e => e.textContent), s), status = () => txt('#status');
  const combo = async (id, name) => { await tap(`#${id} i`); const o = p.locator('#cdrop .opt', { hasText: new RegExp('^' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$') }).first(); await o.scrollIntoViewIfNeeded(); MODE === 'phone' ? await o.tap() : await o.click(); await p.waitForTimeout(60); };
  const menu = async (...ids) => { for (const i of ids) await tap('#m_' + i); };
  const gridRows = s => p.evaluate(s => [...document.querySelectorAll(s + ' tr[data-i]')].length, s);
  const pdfOk = () => p.waitForFunction(() => { const c = document.querySelector('#pdfbody canvas.pg'); return c && c.width > 100; }, null, { timeout: 45000 }).then(() => true, () => false);
  try {
    await p.goto(LIVE ? `https://sachinrosario.github.io/ibin-apps/${APP}/?t=${Date.now()}` : `http://localhost:${srv.address().port}/`); await p.waitForFunction(() => typeof READY !== 'undefined', null, { timeout: 60000 });
    const V2 = /-2$/.test(APP); ok('credit lines and version', new RegExp('Ganeshaiah.*Updated in 2026 by Dr\\. Sachin A\\. Rosario.*Version ' + (V2 ? 2 : 1)).test(await txt('#credit'))); ok('the page fits the screen', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    ok('opening window: title, logos and banner', /Indigenous Technical Knowledge of NE India/.test(await txt('#frmsplash')) && await p.evaluate(() => [...document.querySelectorAll('#frmsplash img')].filter(i => i.naturalWidth > 0).length) >= 5);
    // the four PDFs of the opening window
    for (const [b, n] of [['Command5', 'About Us'], ['Command2', 'Credits'], ['Command4', 'Introduction'], ['Command3', 'Data Profile']]) { await tap('#frmsplash_' + b); ok(n + ' opens its PDF', await pdfOk()); await tap('#pdfback'); }
    if (SMALL) ok('without the PDFs in the program, they come from the IBIN site', webAsked.some(u => /About Us\.pdf/.test(u)), webAsked.length + ' fetched');
    await tap('#frmsplash_Command1'); ok('NEXT opens the main window with its menus', /Traditionally Processed Food.*Edible Insects.*Therapeutic Insects.*Edible Plants.*Therapeutic Plants/.test(await txt('#menubar')) && /ITK of North East India/.test(await txt('#mdi .cap')));
    ok('the picture mosaic', await p.waitForFunction(() => document.getElementById('mosaic').naturalWidth === 1024, null, { timeout: 30000 }).then(() => true, () => false));

    // ---------------- traditionally processed food
    await menu('mnutra', 'mnuprod'); ok('Search by Product Name: every product', (await txt('#frmscientificnames_Label3')) === 'Search by Product Name' && await p.evaluate(() => OPEN.frmscientificnames.cbogenus.items.length) === Object.keys(D.food).length, Object.keys(D.food).length);
    await tap('#frmscientificnames_Command2'); ok('Search with nothing chosen: "Select from the list"', /Select from the list/.test(await txt('#msg'))); await tap('#msgok');
    for (const [m, b] of [['mnuplants', 'Plant'], ['mnumeat', 'Meat or Fish'], ['mnumilk', 'Milk'], ['mnualcohol', 'Alcoholic Beverages'], ['mnustarters', 'Starter']]) {
      await menu('mnutra', 'mnusearch', m); const n = await p.evaluate(() => OPEN.frmscientificnames.cbogenus.items.length), want = Object.values(D.food).filter(f => f.b === b).length; ok(`Foods based on ${b}: ${want}`, n === want, n); }
    const alco = Object.keys(D.food).find(k => D.food[k].b === 'Alcoholic Beverages'), plain = Object.keys(D.food).find(k => D.food[k].b === 'Milk');
    await menu('mnutra', 'mnuprod'); await combo('frmscientificnames_cbogenus', plain); await tap('#frmscientificnames_Command2');
    ok('a product: its side panel and status line', await vis('#Picthe') && (await status()) === `${plain} (Product)`); ok('Starter Used only for alcoholic beverages', await p.evaluate(() => document.getElementById('MDIForm1_Command82').classList.contains('dis')));
    await tap('#MDIForm1_Command78'); ok('Product Description', (await val('#frmadd_Text1')) === D.food[plain].d); await tap('#frmadd_Command1');
    await tap('#MDIForm1_Command6'); ok('BACK: the search window again', await vis('#frmscientificnames') && !(await vis('#Picthe')));
    await combo('frmscientificnames_cbogenus', alco); await tap('#frmscientificnames_Command2'); ok('alcoholic beverage: Starter Used on', !(await p.evaluate(() => document.getElementById('MDIForm1_Command82').classList.contains('dis'))));
    // every product, every button
    const FB = [['Command74', 'cons', 'frmdetails'], ['Command75', 'sub', 'frmdetails'], ['Command83', 'oth', 'frmdetails'], ['Command73', 'meth', 'frmflower1'], ['Command76', 'nat', 'frmflower1'], ['Command85', 'mode', 'frmflower1'], ['Command82', 'start', 'frmflower1'], ['Command84', 'nutr', 'frmflower1'], ['Command1', 'med', 'frmflower1'], ['Command86', 'info', 'frmflower1'], ['Command2', 'mic', 'frmmicro']];
    let n = 0, good = 0, bads = [];
    for (const [k, f] of Object.entries(D.food)) { await p.evaluate(k => { product = k; search = 'Product'; panel('Picthe'); }, k);
      for (const [btn, key, w] of FB) { if (btn === 'Command82' && f.b !== 'Alcoholic Beverages') continue; n++; await p.evaluate(btn => document.getElementById('MDIForm1_' + btn).click(), btn); const r = await gridRows('#' + w + '_MSHFlexGrid2'); if (r === (f[key] || []).length) good++; else bads.push(k + ' ' + key); } }
    ok('every product, every button: the right rows', good === n, `${good}/${n} ${bads.slice(0, 3).join(', ')}`);
    await p.evaluate(k => { product = k; }, plain); await tap('#MDIForm1_Command74'); if (await gridRows('#frmdetails_MSHFlexGrid2')) { await tap('#frmdetails_MSHFlexGrid2 td.ref'); ok('Click to View: the reference of that row', (await cnt('#frmsource_List1 .row')) === 1); await tap('#frmsource_Command1'); }
    await tap('#MDIForm1_Command3'); ok('References: all references of the product', (await cnt('#frmsource_List1 .row')) === D.food[plain].r.length);
    const fr = Object.entries(D.fsrc).find(([, v]) => v[1]); await p.evaluate(id => showSource([id]), fr[0]); await tap('#frmsource_List1 .row'); ok('a reference opens its PDF (the original looked in the wrong folder)', await pdfOk()); await tap('#pdfback');
    const nr = Object.entries(D.fsrc).find(([, v]) => !v[1]); if (nr) { await p.evaluate(id => showSource([id]), nr[0]); await tap('#frmsource_List1 .row'); ok('a reference without its PDF on the disc: a message', /not on the original disc/.test(await txt('#msg'))); await tap('#msgok'); }

    // ---------------- insects
    for (const [mn, s, key, word] of [['mnua', 'EDI', 'edi', 'EDIBLE'], ['mnus', 'THE', 'the', 'THERAPEUTIC']]) {
      await menu(mn === 'mnua' ? 'mnuinsects' : 'mnuinse1', mn); ok(`${word} insects: every genus`, (await p.evaluate(() => OPEN.frmscientificnames1.cbogenus.items.length)) === Object.keys(D.il[key]).length && new RegExp(word).test(await txt('#frmscientificnames1 .cap')));
      await tap('#frmscientificnames1_Command2'); ok('Search with no species: a message', /Select Species from the list/.test(await txt('#msg'))); await tap('#msgok');
      let all = 0, right = 0; for (const [g, l] of Object.entries(D.il[key])) { all++; const r = await p.evaluate(g => { const m = OPEN.frmscientificnames1; m.cbogenus.text = g; m.cbogenus.onpick(g); return m.cbospecies.items; }, g); if (r.join() === l.join()) right++; }
      ok(`${word}: every genus lists its species (the original list stayed empty)`, right === all, `${right}/${all}`);
      const g = Object.keys(D.il[key])[0], sp = D.il[key][g][0]; await combo('frmscientificnames1_cbogenus', g); await combo('frmscientificnames1_cbospecies', sp); await tap('#frmscientificnames1_Command2');
      const mod = s === 'EDI' ? 'frmmoduledi1' : 'frmmodulethe'; ok(`${word}: Choose Module, status line`, await vis('#' + mod) && (await status()) === `${sp} (${word} INSECTS)`);
      await tap(`#${mod}_Command16`); ok('General Information panel', await vis('#picedi')); await tap('#MDIForm1_Command33'); ok('Taxonomy', (await val('#frmclassification_Text7')) === sp || !(D.ins[sp].tax));
      await tap('#MDIForm1_Command24'); ok('BACK: Choose Module again', await vis('#' + mod)); await tap(`#${mod}_Command1`); ok(s === 'EDI' ? 'Consumption Details panel' : 'Therapeutic Details panel', await vis(s === 'EDI' ? '#picedi2' : '#picthe1'));
      await tap(s === 'EDI' ? '#MDIForm1_Command34' : '#MDIForm1_Command38'); ok('BACK (on therapeutic insects it did nothing in the original)', await vis('#' + mod)); await tap(`#${mod}_Command45`); ok('BACK: the search window again', await vis('#frmscientificnames1'));
    }
    // every insect, every button
    const IB = [['picedi2', [['Command54', 'place', 'frmstudy'], ['Command50', 'fby', 'frmby'], ['Command49', 'fby3', 'frmby'], ['Command56', 'fby4', 'frmby'], ['Command55', 'fby5', 'frmby'], ['Command52', 'nut', 'frmnut'], ['Command53', 'ecoc', 'frmecoc'], ['Command51', 'fby6', 'frmby']]],
      ['picthe1', [['Command44', 'place', 'frmstudy'], ['Command47', 'fthe2', 'frmby'], ['Command46', 'fthe3', 'frmby'], ['Command42', 'fthe4', 'frmby'], ['Command48', 'fthe5', 'frmby'], ['Command45', 'fthe6', 'frmby'], ['Command40', 'fthe7', 'frmby'], ['Command43', 'fthe8', 'frmby'], ['Command39', 'fby6', 'frmby']]]];
    n = 0; good = 0; bads = []; let tx = 0, txg = 0;
    for (const [key, s] of [['edi', 'EDI'], ['the', 'THE']]) for (const sp of [...new Set(Object.values(D.il[key]).flat())]) { const S = D.ins[sp];
      await p.evaluate(([sp, s]) => { product = sp; search = s; }, [sp, s]);
      for (const [pn, bl] of IB) { if ((s === 'EDI') !== (pn === 'picedi2')) continue; await p.evaluate(pn => panel(pn), pn);
        for (const [btn, k, w] of bl) { n++; await p.evaluate(btn => document.getElementById('MDIForm1_' + btn).click(), btn); const r = await gridRows('#' + w + '_MSHFlexGrid2'); if (r === (S[k] || []).length) good++; else bads.push(sp + ' ' + k + ' ' + r); } }
      await p.evaluate(() => panel('picedi'));
      tx++; let okk = true;
      await p.evaluate(() => document.getElementById('MDIForm1_Command33').click()); okk = okk && (await rows('#frmclassification_List1 .row')).length === (S.syn || []).length && (await rows('#frmclassification_List2 .row')).length === (S.cn || []).length && (!S.tax || (await val('#frmclassification_txtfamily')) === S.tax[7]);
      await p.evaluate(() => document.getElementById('MDIForm1_Command31').click()); okk = okk && (await rows('#frmdist_List2 .row')).length === (S.india || []).length && (await val('#frmdist_Text1')).trim() === (S.world || []).join('\n');
      await p.evaluate(() => document.getElementById('MDIForm1_Command28').click()); okk = okk && (await val('#frmlife_Text1')).trim() === (S.nat || []).join('\n').trim();
      await p.evaluate(() => document.getElementById('MDIForm1_Command36').click()); okk = okk && (await rows('#frmbeh_List1 .row')).length === (S.habitl || []).length;
      await p.evaluate(() => document.getElementById('MDIForm1_Command37').click()); okk = okk && (await rows('#frmother_List1 .row')).length === (S.other || []).length;
      await p.evaluate(() => document.getElementById('MDIForm1_Command35').click()); okk = okk && (await rows('#frmsource_List1 .row')).length === (S.r || []).filter(i => D.isrc[i]).length;
      if (okk) txg++; else if (bads.length < 6) bads.push(sp + ' general');
    }
    ok('every insect, every consumption / therapeutic button: the right rows', good === n, `${good}/${n} ${bads.slice(0, 3).join(', ')}`); ok('every insect: taxonomy, distribution, life cycle, behaviour, uses, references', txg === tx, `${txg}/${tx}`);
    const sp1 = Object.keys(D.ins).find(k => (D.ins[k].fby || []).length); await p.evaluate(sp => { product = sp; search = 'EDI'; panel('picedi2'); }, sp1); await tap('#MDIForm1_Command50'); await tap('#frmby_MSHFlexGrid2 tr[data-i]'); ok('a click on a row: its reference', (await cnt('#frmsource_List1 .row')) === 1); await tap('#frmsource_Command1'); await tap('#frmby_Command1'); ok('References of the window', (await cnt('#frmsource_List1 .row')) >= 1);
    await p.evaluate(() => panel('picedi')); await tap('#MDIForm1_Command32'); ok('Images: the disc has none, a message', /no pictures/.test(await txt('#msg'))); await tap('#msgok');
    const ie = Object.entries(D.isrc).find(([, v]) => v[1]); await p.evaluate(id => showSource([id]), ie[0]); await tap('#frmsource_List1 .row'); ok('an insect reference opens its PDF', await pdfOk()); await tap('#pdfback');

    // ---------------- plants
    for (const [mn, s, l, word, b2, pn2] of [['mnuwild', 'wildp', 'wild', 'Wild Edible Plants', 'Consumption Details', 'picedi1'], ['mnuhealth', 'healthp', 'health', 'Plants used in Traditional Healthcare', 'Phytotherapeutic Details', 'pictra']]) {
      await menu(mn); ok(word + ': every species', (await p.evaluate(() => OPEN.frmscientificnames.cbogenus.items.join('|'))) === D.pl[l].join('|'), D.pl[l].length);
      const sp = D.pl[l][0]; await combo('frmscientificnames_cbogenus', sp); await tap('#frmscientificnames_Command2'); ok(word + ': Choose Module', await vis('#frmmoduledi') && (await txt('#frmmoduledi_Command1')) === b2 && (await status()) === `${sp}(${word})`);
      await tap('#frmmoduledi_Command1'); ok(b2 + ' panel', await vis('#' + pn2)); await tap(s === 'wildp' ? '#MDIForm1_Command4' : '#MDIForm1_Command15'); await tap('#frmmoduledi_Command16'); ok('General Information panel', await vis('#picwild'));
      await tap('#MDIForm1_Command7'); await tap('#frmmoduledi_Command45'); ok('BACK twice: the search window again, ready for another species', await vis('#frmscientificnames') && (await val('#frmscientificnames_cbogenus input')) === '');
    }
    const PB = {picedi1: [['Command9', 'place', 'frmstudy'], ['Command5', 'fby3', 'frmby'], ['Command8', 'fby', 'frmby'], ['Command12', 'fby1', 'frmby'], ['Command13', 'fby4', 'frmby'], ['Cmdaccession', 'fby5', 'frmby'], ['Command11', 'nut', 'frmnut']],
      pictra: [['Command26', 'place', 'frmstudy'], ['Command29', 'fthe2', 'frmby'], ['Command30', 'fthe5', 'frmby'], ['Command27', 'fthe6', 'frmby'], ['Command21', 'fthe7', 'frmby'], ['Command25', 'fthe8', 'frmby']]};
    n = 0; good = 0; bads = []; tx = 0; txg = 0;
    for (const [l, s, pn] of [['wild', 'wildp', 'picedi1'], ['health', 'healthp', 'pictra']]) for (const sp of D.pl[l]) { const S = D.pla[sp]; await p.evaluate(([sp, s, pn]) => { product = sp; search = s; panel(pn); }, [sp, s, pn]);
      for (const [btn, k, w] of PB[pn]) { n++; await p.evaluate(btn => document.getElementById('MDIForm1_' + btn).click(), btn); const r = await gridRows('#' + w + '_MSHFlexGrid2'); if (r === (S[k] || []).length) good++; else bads.push(sp + ' ' + k + ' ' + r); }
      await p.evaluate(() => panel('picwild')); tx++; let okk = true;
      await p.evaluate(() => document.getElementById('MDIForm1_Command19').click()); okk = okk && (await rows('#frmclassification_List3 .row')).length === (S.ln || []).length && (await val('#frmclassification_txtgenus')) === (S.habit || '');
      await p.evaluate(() => document.getElementById('MDIForm1_Command22').click()); okk = okk && (await rows('#frmdist_List2 .row')).length === (S.india || []).length;
      await p.evaluate(() => document.getElementById('MDIForm1_Command14').click()); okk = okk && (await rows('#frmother_List1 .row')).length === (S.other || []).length;
      await p.evaluate(() => document.getElementById('MDIForm1_Command18').click()); okk = okk && (await val('#frmeco_Text1')).trim() === ((S.eco || [[]])[0] || []).join('\n');
      await p.evaluate(() => document.getElementById('MDIForm1_Command16').click()); okk = okk && (await val('#frmadd_Text1')) === (S.add || []).join('\n\n');
      await p.evaluate(() => document.getElementById('MDIForm1_Command17').click()); okk = okk && (await rows('#frmsource_List1 .row')).length === (S.r || []).filter(i => D.psrc[i]).length;
      if (okk) txg++; else if (bads.length < 6) bads.push(sp + ' general'); }
    ok('every plant, every consumption / therapeutic button: the right rows', good === n, `${good}/${n} ${bads.slice(0, 3).join(', ')}`); ok('every plant: taxonomy, distribution, uses, economics, additional information, references', txg === tx, `${txg}/${tx}`);
    const ecoSp = Object.keys(D.pla).find(k => D.pla[k].eco && D.pla[k].eco[0].length); if (ecoSp) { await p.evaluate(sp => { product = sp; search = 'wildp'; panel('picwild'); }, ecoSp); await tap('#MDIForm1_Command18'); ok('Economics shows its text (empty in the original)', (await val('#frmeco_Text1')).trim().length > 0); }
    const pe = Object.entries(D.psrc).find(([, v]) => v[1]); await p.evaluate(id => { search = 'wildp'; showSource([id]); }, pe[0]); await tap('#frmsource_List1 .row'); ok('a plant reference opens its PDF', await pdfOk()); await tap('#pdfback');
    if (V2) { // the names of 2026
      const NOW = JSON.parse(fs.readFileSync(path.join(WEB, 'now', 'names.js'), 'utf8').replace(/^window\.NOW2026=/, '').replace(/;\s*$/, ''));
      const ch = Object.keys(D.ins).find(k => k.split(' ').length === 2 && NOW[k] && NOW[k][0] && NOW[k][2] !== 'possible' && Object.values(D.il.edi).flat().includes(k));
      await menu('mnuinsects', 'mnua'); const g = Object.keys(D.il.edi).find(g => D.il.edi[g].includes(ch)); await combo('frmscientificnames1_cbogenus', g); await combo('frmscientificnames1_cbospecies', ch);
      await p.waitForTimeout(300); ok('a changed name: the name of 2026 in brackets in the box', (await txt('#frmscientificnames1 .nowtag')) === '(' + NOW[ch][0] + ')', ch + ' -> ' + NOW[ch][0]);
      await tap('#frmscientificnames1_Command2'); await p.waitForTimeout(300); ok('and in the status line', await p.evaluate(() => document.getElementById('status').dataset.now || '') === NOW[ch][0]);
      await tap('#nowbtn'); ok('Names today: the card', /Catalogue of Life \(2026\)/.test(await txt('#nowcard'))); await p.waitForFunction(() => !/Loading/.test(document.querySelector('#nowcard').textContent), null, { timeout: 15000 }).catch(() => {});
      ok('Names today: IUCN, synonyms or DNA', /IUCN|Synonyms|DNA|GenBank/.test(await txt('#nowcard'))); await tap('#nowcard .x');
      ok('every name of the program was looked up', Object.keys(NOW).length >= 290, Object.keys(NOW).length);
    }
    // windows: close button, menu switching closes the old windows
    await p.evaluate(() => panel('picwild')); await tap('#MDIForm1_Command22'); await tap('#frmdist_close'); ok('the close button of a window', !(await cnt('#frmdist')));
    await tap('#MDIForm1_Command22'); await menu('mnuhealth'); ok('a menu closes the open windows and panels', !(await cnt('#frmdist')) && !(await vis('#picwild')) && await vis('#frmscientificnames'));
    await tap('#mdiclose'); ok('closing the main window goes back to the opening window', await vis('#frmsplash'));
    await tap('#frmsplash_Command6'); await p.waitForTimeout(500); ok('Exit closes the program with a way back', /is closed/.test(await p.textContent('body')));
  } catch (e) { ok('the test ran to the end', false, e.message.slice(0, 400)); }
  if (LIVE) await require('./retry-busy.js')(bad);
  ok('no file is missing', bad.length === 0, bad.slice(0, 4).join(' ')); ok('no script errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  console.log(results.join('\n')); console.log(failed ? `${failed} FAILED (${results.length} checks)` : `ALL PASSED (${results.length} checks)`); await b.close(); srv.close(); process.exit(failed ? 1 : 0);
})();
