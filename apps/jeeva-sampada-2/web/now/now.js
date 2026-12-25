// Jeeva Sampada Version 2: the names of 2026 on the original screens.
// 1. pictures, films and web pages come from Version 1's copy when this copy does not hold them
// 2. a scientific name that has another current name shows it in brackets  3. the "Names today" card
"use strict";
(() => {
  const {db = '', media = [], inputs = []} = window.JS2, HERE = document.currentScript.src.replace(/now\.js.*$/, ''), WEB = 'https://sachinrosario.github.io/ibin-apps/jeeva-sampada/' + db + '/';
  const site = /github\.io$/.test(location.hostname); if (!site && media.length) document.write('<script src="../media/here.js"><\/script>');
  document.write('<script src="' + HERE + 'names.js"><\/script>');
  const map = u => { if (typeof u !== 'string' || /^([a-z]+:|\/|\.\.|#)/i.test(u) || window.MEDIA_HERE) return u; let f = u.replace(/^\.\//, '').split('/')[0]; try { f = decodeURIComponent(f); } catch (e) {} return media.includes(f) ? WEB + u.replace(/^\.\//, '') : u; };
  window.mediaUrl = map;
  const open0 = window.open; window.open = (u, ...a) => open0.call(window, map(u), ...a);
  const fetch0 = window.fetch; window.fetch = (u, ...a) => fetch0.call(window, map(u), ...a);
  for (const [C, p] of [[HTMLImageElement, 'src'], [HTMLIFrameElement, 'src'], [HTMLMediaElement, 'src'], [HTMLSourceElement, 'src'], [HTMLAnchorElement, 'href'], [HTMLScriptElement, 'src']]) { const d = Object.getOwnPropertyDescriptor(C.prototype, p); Object.defineProperty(C.prototype, p, {...d, set(v) { d.set.call(this, map(v)); }}); }
  const inner = Object.getOwnPropertyDescriptor(Element.prototype, 'innerHTML');
  Object.defineProperty(Element.prototype, 'innerHTML', {...inner, set(v) { inner.set.call(this, typeof v === 'string' && !window.MEDIA_HERE ? v.replace(/((?:src|href)=")([^"]+)"/g, (m, a, u) => a + map(u) + '"') : v); }});
  const css = document.createElement('style'); css.textContent = `[data-now]::after{content:" (" attr(data-now) ")";font-weight:400;opacity:.95}.lst{overflow-x:auto!important}
#nowbtn{position:absolute;right:6px;bottom:30px;z-index:150000;background:#ffffe1;border:2px outset #fff;box-shadow:1px 1px 0 #404040;font:bold 13px Arial,Helvetica,sans-serif;color:#7d0000;padding:6px 10px;cursor:pointer}
#nowcard{position:absolute;right:6px;bottom:66px;width:430px;max-height:600px;overflow:auto;z-index:150001;background:#fffff4;border:2px outset #fff;box-shadow:2px 2px 0 #404040;font:13px/19px Arial,Helvetica,sans-serif;color:#202020;padding:8px 12px;box-sizing:border-box;user-select:text;-webkit-user-select:text}
#nowcard a{color:#00e}#nowcard .x{float:right;cursor:pointer;border:1px outset #fff;background:#d4d0c8;padding:0 7px;font-weight:bold}#nowcard .h{font-weight:bold;color:#7d0000;margin-top:7px}#nowcard .pick{cursor:pointer;padding:3px 0;border-bottom:1px solid #ddd}`; document.head.append(css);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  let LOW = null; const low = () => LOW || (LOW = new Map(Object.keys(window.NOW2026 || {}).map(k => [k.toLowerCase(), k])));
  // the name in a text: the text itself, or its beginning (author or sub-species may follow)
  function find(t) { t = (t || '').replace(/\s+/g, ' ').trim(); if (t.length < 5 || t.length > 160 || !/^[A-Z]/.test(t)) return null; const w = t.replace(/ \([^)]*\)/, '').split(' '); if (w.length < 2) return null; if (w[2] === 'sensu') return null; if (/^(var|subsp|ssp|f)\.$/.test(w[2] || '')) return low().get(w.slice(0, 4).join(' ').toLowerCase()) || null; return low().get(w.slice(0, 3).join(' ').toLowerCase()) || low().get(w.slice(0, 2).join(' ').toLowerCase().replace(/[.,;:]$/, '')) || null; }
  const now = n => { const r = n && window.NOW2026[n]; return r && r[0] && r[2] !== 'possible' ? r[0] : ''; };
  window.nowName = t => now(find(t));
  const seen = new Set(); let last = null;
  function mark(e) {
    if (e.nodeType !== 1 || e.closest('#nowcard,#nowbtn,.nowtag,style,script')) return;
    if (e.childElementCount === 0) { const n = /^(OPTION|INPUT|TEXTAREA|SELECT)$/.test(e.tagName) ? null : find(e.textContent);
      if (n) { e.dataset.sci = n; const a = now(n); if (a) e.dataset.now = a; else delete e.dataset.now; seen.add(e); } else if (e.dataset.sci) { delete e.dataset.sci; delete e.dataset.now; seen.delete(e); } }
    else for (const c of e.children) mark(c);
  }
  // a name in a text box: the current name stands at the right end of the box
  function boxes() { for (const id of inputs) { const i = document.getElementById(id); if (!i) continue; let t = i.nextElementSibling; if (!t || !t.classList.contains('nowtag')) { t = document.createElement('span'); t.className = 'nowtag'; t.style.cssText = `position:absolute;text-align:right;pointer-events:none;font:13px/17px Arial,Helvetica,sans-serif;color:#404040;white-space:nowrap`; i.after(t); } t.style.left = i.offsetLeft + 4 + 'px'; t.style.top = i.offsetTop + 3 + 'px'; t.style.width = i.offsetWidth - (i.parentNode.classList.contains('combo') ? 28 : 10) + 'px';
    const n = find(i.value), a = now(n), v = a ? '(' + a + ')' : ''; if (t.textContent !== v) t.textContent = v; if (n) { if (t.dataset.box !== n) last = n; t.dataset.box = n; t.dataset.sci = n; seen.add(t); } else { delete t.dataset.sci; delete t.dataset.box; seen.delete(t); } } }
  let btn = null, card = null;
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.height > 0 || e.classList.contains('nowtag')) && r.right > 0 && r.bottom > 0 && r.top < innerHeight && r.left < innerWidth && getComputedStyle(e).visibility !== 'hidden'; };
  function onScreen() { const out = []; for (const e of seen) { if (!e.isConnected) { seen.delete(e); continue; } if (vis(e) && !out.includes(e.dataset.sci)) out.push(e.dataset.sci); } if (last && out.includes(last)) out.unshift(...out.splice(out.indexOf(last), 1)); return out; }
  window.namesOnScreen = onScreen;
  let due = 0; function refresh() { due = 0; boxes(); if (!btn) { if (typeof CL === 'undefined') return; btn = document.createElement('div'); btn.id = 'nowbtn'; btn.textContent = 'Names today'; btn.title = 'Current name, IUCN status, synonyms, common names and DNA records'; btn.addEventListener('click', e => { e.stopPropagation(); card ? close() : show(); }); CL.stage.append(btn); } btn.style.display = onScreen().length ? '' : 'none'; }
  window.nowRefresh = refresh; const later = () => { if (!due) due = setTimeout(refresh, 60); };
  function close() { if (card) { card.remove(); card = null; } }
  const crcT = Array.from({length: 256}, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = s => { let c = ~0; for (const b of new TextEncoder().encode(s)) c = crcT[(c ^ b) & 255] ^ (c >>> 8); return ~c >>> 0; };
  const loaded = {}; const part = i => loaded[i] || (loaded[i] = new Promise((ok, no) => { const s = document.createElement('script'); s.src = HERE + 'u' + i + '.js'; s.onload = () => ok(window.NOWX[i]); s.onerror = () => { delete loaded[i]; no(new Error('not loaded')); }; document.head.append(s); }));
  function show(n) {
    close(); card = document.createElement('div'); card.id = 'nowcard'; card.className = 'lst'; card.addEventListener('click', e => e.stopPropagation()); CL.stage.append(card);
    const all = onScreen(), x = '<span class="x" title="Close">\u00d7</span>'; const wire = () => card.querySelector('.x').addEventListener('click', close);
    if (!n && all.length === 1) n = all[0]; if (!n && last && all.includes(last)) n = last;
    if (!n) { card.innerHTML = x + '<div class="h" style="margin-top:0">Names on this screen</div>' + all.slice(0, 200).map(k => `<div class="pick" data-n="${esc(k)}"><i>${esc(k)}</i>${now(k) ? ' (' + esc(now(k)) + ')' : ''}</div>`).join(''); wire(); card.querySelectorAll('.pick').forEach(d => d.addEventListener('click', () => show(d.dataset.n))); return; }
    last = n; const r = window.NOW2026[n], cur = r[0] || n; let h = x + (all.length > 1 ? '<a href="#" class="all" style="float:right;margin-right:10px">all names here</a>' : '') + `<b>Name in the program:</b> <i>${esc(n)}</i><br>`;
    if (r[2] === 'not found') h += 'The Catalogue of Life (2026) does not know this name as a species' + (r[3] ? ` (family ${esc(r[3])})` : '') + '.';
    else if (r[2] === 'the name of several species') h += 'This name was given to more than one species, so no current name is chosen.<br>' + esc(r[6]).replace(/; /g, '<br>');
    else if (r[2] === 'possible') h += `<b>Possible match (the spelling differs):</b> <i>${esc(r[6] || cur)}</i>${r[6] && r[6] !== cur ? ', now <i>' + esc(cur) + '</i>' : ''}. Please check before using it.`;
    else h += `<b>Catalogue of Life (2026):</b> <i>${esc(cur)}</i> ${esc(r[1])} [${r[0] ? (r[2] === 'accepted' ? 'accepted; the program\u2019s spelling differs' : 'the program\u2019s name is ' + (/^[aeiou]/.test(r[2]) ? 'an ' : 'a ') + esc(r[2])) : 'accepted'}]` + (r[3] ? `<br><b>Family now:</b> ${esc(r[3])}` : '') + `<br><b>IUCN Red List now:</b> ${esc(r[4] || 'not assessed / not found')}`;
    card.innerHTML = h + '<div class="more"></div>'; wire(); const al = card.querySelector('.all'); if (al) al.addEventListener('click', e => { e.preventDefault(); last = null; show(); });
    const more = card.querySelector('.more'); if (!r[5]) return; more.textContent = 'Loading\u2026';
    const mine = card; part(crc(r[5].toLowerCase()) % 40).then(p => { if (card !== mine) return; const e = p[r[5]]; if (!e) { more.textContent = ''; return; }
      const g = t => 'https://www.ncbi.nlm.nih.gov/nuccore/?term=' + encodeURIComponent('"' + e.nn + '"[Organism]' + (t ? ' AND ' + t + '[All Fields]' : '')), a = (u, t) => `<a href="${u}" target="_blank" rel="noopener">${t}</a>`;
      let m = `<b>DNA</b> (GenBank${e.nn !== cur ? ', filed as <i>' + esc(e.nn) + '</i>' : ''}; checked ${esc(e.d || '')}): ${a(g(''), (e.n.all || 0) + ' sequences')}` + Object.keys(e.n).filter(k => k !== 'all').map(k => ` &middot; ${esc(k)} ${a(g(k), e.n[k])}`).join('') + `<br><b>BOLD Systems:</b> ${e.b == null ? 'not found' : e.b + ' public barcode record' + (e.b === 1 ? '' : 's')} &middot; ${a('https://portal.boldsystems.org/result?query=' + encodeURIComponent(r[5] + '[tax]'), 'open in BOLD')}`;
      m += `<div class="h">Synonyms now (${e.s.length})</div>` + (e.s.length ? e.s.map(([s, au, k]) => `<div>${k === 'homotypic' ? '&equiv;' : k === 'misapplied' ? '&ne;' : '='} <i>${esc(s)}</i> ${esc(au)}${k === 'misapplied' ? ' (misapplied)' : ''}</div>`).join('') : 'None listed.');
      let l0 = ''; m += `<div class="h">Common names now (${e.c.length})</div>` + (e.c.length ? e.c.map(([l, v]) => (l !== l0 ? ((l0 = l), `<div style="color:#008080;font-weight:bold">${esc(l)}</div>`) : '') + `<div>${esc(v)}</div>`).join('') : 'None recorded in English or the languages of India.'); more.innerHTML = m;
    }).catch(() => { more.textContent = 'The details could not be loaded. Please check the internet connection and try again.'; });
  }
  window.showNow = show;
  addEventListener('DOMContentLoaded', () => { mark(document.body); later();
    new MutationObserver(ms => { const done = new Set(); for (const m of ms) { if (m.target.closest && m.target.closest('#nowcard,#nowbtn')) continue; if (m.type === 'childList') { for (const a of m.addedNodes) { const e = a.nodeType === 1 ? a : a.parentElement; if (e && !done.has(e)) { done.add(e); mark(e); } } if (m.target.nodeType === 1 && m.target.childElementCount === 0) mark(m.target); } else if (m.type === 'characterData' && m.target.parentElement) mark(m.target.parentElement); } later(); }).observe(document.body, {childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['style']}); });
  addEventListener('click', e => { const s = e.target.closest && e.target.closest('[data-sci]'); if (s && !s.closest('#nowcard')) last = s.dataset.sci; if (card && !e.target.closest('#nowcard,#nowbtn')) close(); later(); }, true);
  addEventListener('scroll', later, true); addEventListener('input', later, true);
})();
