// Windows ignores upper/lower case and a full stop at the end of a folder name; the web does not. This rewrites the picture and
// document names in a data file so they match the files exactly.  usage: node .github/tools/fix_file_names.js   (Crop Pests module)
const vm = require('vm'), fs = require('fs'); process.chdir('apps/jeeva-sampada/web/croppest');
const c = {}; c.window = c; vm.createContext(c); const src = fs.readFileSync('data.js', 'utf8'); vm.runInContext(src, c);
const all = []; (function w(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = d + '/' + e.name; e.isDirectory() ? w(p) : all.push(p.slice(2)); } })('.');
const norm = f => f.toLowerCase().split('/').map((x, i, a) => i < a.length - 1 ? x.replace(/[. ]+$/, '').trim() : x.trim()).join('/').replace(/\s+/g, ' ');
const idx = new Map(all.map(f => [norm(f), f])); let fixed = 0; const lost = [];
const fix = (t, dir) => { for (const r of c.PD[t].r) { const f = dir + r[1].replace(/\\/g, '/'); if (fs.existsSync(f)) continue; const g = idx.get(norm(f)); if (g) { r[1] = g.slice(dir.length); fixed++; } else lost.push(f); } };
fix('poll_images', ''); fix('pest_images', 'pest images/'); fix('vector_images', 'vector images/'); fix('natural_images', 'natural enemies images/');
const DOC = { 'Nephopteryx eugraphella.doc': 'Nephopterix eugraphella.doc', 'Calacoris angustatus.doc': 'Calocoris angustatus.doc' }; // the program's own list misspells these two
for (const r of c.PD.pest_doc.r) if (DOC[r[1]]) { r[1] = DOC[r[1]]; fixed++; }
const m = /^(window\.PD\s*=\s*)/.exec(src); if (!m) throw 'format'; fs.writeFileSync('data.js', m[1] + JSON.stringify(c.PD) + ';\n');
console.log(fixed, 'names corrected;', lost.length, 'without a file', lost.slice(0, 10));
