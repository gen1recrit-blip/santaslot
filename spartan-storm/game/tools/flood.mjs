// the pictures of the FLOODED ARENA: raw/{hd,sd}/flood* -> public/a (webp) and into src/manifest.json, everything else in it stays.   node tools/flood.mjs
import sharp from 'sharp'; import fs from 'fs'; import path from 'path';
const M = JSON.parse(fs.readFileSync('src/manifest.json')), Q = { hd: 86, sd: 84 }; sharp.concurrency(1);
for (const d of ['hd', 'sd']) {
  for (const f of Object.keys(M.files)) if (new RegExp('^' + d + '/(flow_)?flood').test(f)) delete M.files[f]; for (const n of Object.keys(M.json[d])) if (/^flood/.test(n)) delete M.json[d][n];
  for (const f of fs.readdirSync('raw/' + d).filter(f => /^(flow_)?flood[_.]/.test(f)).sort()) { const p = path.join('raw', d, f); if (f.endsWith('.json')) { M.json[d][f.slice(0, -5)] = JSON.parse(fs.readFileSync(p)); continue; } if (!f.endsWith('.png')) continue; const o = 'public/a/' + d + '/' + f.replace('.png', '.webp'); await sharp(p).webp(f.startsWith('flow') ? { lossless: true, effort: 6 } : { quality: Q[d], alphaQuality: 90, smartSubsample: true, effort: 6 }).toFile(o); M.files[d + '/' + f.replace('.png', '.webp')] = fs.statSync(o).size; }
  const K = Object.entries(M.files).filter(([f]) => new RegExp('^' + d + '/(flow_)?flood').test(f)); console.log(d, K.map(([f, s]) => f.slice(3, -5) + ' ' + (s / 1024).toFixed(0)).join('  '), ' SUM', (K.reduce((a, [, s]) => a + s, 0) / 1048576).toFixed(2), 'MB');
}
fs.writeFileSync('src/manifest.json', JSON.stringify(M));
