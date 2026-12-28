// what tools/ex_fight.py and tools/ex_ways.py made -> public/a (webp), src/fight.json (numbers of the fights) and the game's list of files (src/manifest.json). Run it after tools/manifest.mjs, as often as you like
import fs from 'fs'; import { execFileSync } from 'child_process';
const M = JSON.parse(fs.readFileSync('src/manifest.json')), F = { ...JSON.parse(fs.readFileSync('raw_fight/extra.json')), fights: {} }; let sum = 0;
for (const [d, q] of [['hd', '86'], ['sd', '84']]) {
  process.stdout.write(execFileSync('node', ['tools/enc.mjs', 'raw_fight/' + d, 'raw_fight/webp_' + d, q])); fs.mkdirSync('public/a/' + d, { recursive: true });
  for (const f of fs.readdirSync('raw_fight/webp_' + d)) if (f.endsWith('.json')) M.json[d][f.slice(0, -5)] = JSON.parse(fs.readFileSync('raw_fight/webp_' + d + '/' + f)); else { fs.copyFileSync(`raw_fight/webp_${d}/${f}`, `public/a/${d}/${f}`); M.files[d + '/' + f] = fs.statSync(`public/a/${d}/${f}`).size; }
  for (const k of ['a', 'b', 'c']) { const f = `${d}/fight_${k}.mp4`, r = `raw_fight/mp4_${d}/fight_${k}.mp4`; if (fs.existsSync(r)) fs.copyFileSync(r, 'public/a/' + f); if (fs.existsSync('public/a/' + f)) M.files[f] = fs.statSync('public/a/' + f).size; }
}
for (const k of ['A', 'B', 'C']) if (fs.existsSync(`raw_fight/${k}.json`)) F.fights[k.toLowerCase()] = JSON.parse(fs.readFileSync(`raw_fight/${k}.json`));
fs.writeFileSync('src/fight.json', JSON.stringify(F)); fs.writeFileSync('src/manifest.json', JSON.stringify(M)); for (const f in M.files) if (/fight_|title_|gate_|doors|shield_|gopen/.test(f)) { sum += M.files[f]; console.log(f, (M.files[f] / 1024).toFixed(0), 'KB'); } console.log('all', (sum / 1048576).toFixed(2), 'MB');
