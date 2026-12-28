// the arena of Fight for Freedom (tools/ex_arena.py free, tools/arena_free.py -> raw/hd, raw/sd) -> public/a and src/manifest.json, nothing else is touched:   node tools/ex_free.mjs
import fs from 'fs'; import sharp from 'sharp'; sharp.concurrency(1);
const M = JSON.parse(fs.readFileSync('src/manifest.json')), Q = { hd: 86, sd: 84 }, J = f => JSON.parse(fs.readFileSync(f));
for (const d of ['hd', 'sd']) { let sum = 0; const L = []; for (const f of fs.readdirSync('raw/' + d).filter(f => /^(free|flow_free).*png$/.test(f))) { const o = `${d}/${f.replace('.png', '.webp')}`; await sharp(`raw/${d}/${f}`).webp(f.startsWith('flow') ? { lossless: true, effort: 5 } : { quality: Q[d], alphaQuality: 92, smartSubsample: true, effort: 5 }).toFile('public/a/' + o); const z = M.files[o] = fs.statSync('public/a/' + o).size; sum += z; L.push(f.replace('.png', '') + ' ' + (z / 1024).toFixed(0)); }
  for (const n of ['free_mv', 'free_sky', 'free_men']) M.json[d][n] = J(`raw/${d}/${n}.json`); console.log(d, (sum / 1048576).toFixed(2), 'MB:', L.join(', '), 'KB'); }
fs.writeFileSync('src/manifest.json', JSON.stringify(M));
