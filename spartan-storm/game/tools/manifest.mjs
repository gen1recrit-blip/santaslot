// raw sheets -> public/a (webp) + src/manifest.json (sizes and tables, bundled with the code so nothing extra is fetched)
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
const Q = { ui: '90', hd: '86', sd: '84' }; const files = {}, json = {};
const only = process.argv.slice(2); fs.mkdirSync('public/a', { recursive: true });
for (const d of (only.length ? only : ['ui', 'hd', 'sd'])) {
  if (!fs.existsSync('raw/' + d)) continue; process.stdout.write(execFileSync('node', ['tools/enc.mjs', 'raw/' + d, 'public/a/' + d, Q[d]])); json[d] = {};
  for (const f of fs.readdirSync('public/a/' + d)) { const p = path.join('public/a', d, f); if (f.endsWith('.json')) { json[d][f.slice(0, -5)] = JSON.parse(fs.readFileSync('raw/' + d + '/' + f)); fs.unlinkSync(p); } else if (f.endsWith('.mp4') || fs.existsSync(`raw_fight/webp_${d}/${f}`)) continue; else if (!fs.existsSync(path.join('raw', d, f.replace('.webp', '.png')))) fs.unlinkSync(p); else files[d + '/' + f] = fs.statSync(p).size; }
  for (const f of fs.readdirSync('raw/' + d)) if (f.endsWith('.json')) json[d][f.slice(0, -5)] = JSON.parse(fs.readFileSync('raw/' + d + '/' + f));
}
if (fs.existsSync('raw/info')) { fs.mkdirSync('public/a/info', { recursive: true }); for (const f of fs.readdirSync('raw/info')) { fs.copyFileSync('raw/info/' + f, 'public/a/info/' + f); files['info/' + f] = fs.statSync('raw/info/' + f).size; } }
if (fs.existsSync('public/a/snd')) for (const f of fs.readdirSync('public/a/snd')) files['snd/' + f] = fs.statSync('public/a/snd/' + f).size;          // made by tools/ex_sound.py
if (fs.existsSync('public/a/intro')) for (const f of fs.readdirSync('public/a/intro')) files['intro/' + f] = fs.statSync('public/a/intro/' + f).size;          // the studio intro, tools/ex_load.mjs
fs.writeFileSync('src/manifest.json', JSON.stringify({ files, json })); for (const d in json) console.log(d, Object.keys(files).filter(f => f.startsWith(d)).length, 'pictures', (Object.entries(files).filter(([f]) => f.startsWith(d)).reduce((a, [, s]) => a + s, 0) / 1048576).toFixed(2), 'MB'); console.log('tables', (fs.statSync('src/manifest.json').size / 1024).toFixed(0), 'KB');
if (fs.existsSync('raw_fight/extra.json')) process.stdout.write(execFileSync('node', ['tools/fight_files.mjs']).toString().split('\n').slice(-2).join('\n'));          // the fights and the ways in have their own list
if (fs.existsSync('raw/hd/load.json')) process.stdout.write(execFileSync('node', ['tools/ex_load.mjs']).toString().split('\n').slice(-2).join('\n'));          // the loading screen and the intro
if (fs.existsSync('tools/cf.mjs') && fs.existsSync('raw/hd/cf.json')) execFileSync('node', ['tools/cf.mjs']);          // the full screen question of the buy screen
if (fs.existsSync('tools/flood.mjs') && fs.existsSync('raw/hd/flood.json')) execFileSync('node', ['tools/flood.mjs']);          // the flooded arena
{ const m = JSON.parse(fs.readFileSync('src/manifest.json')); for (const d of ['hd', 'sd']) if (fs.existsSync('public/a/' + d)) for (const f of fs.readdirSync('public/a/' + d)) if (/^storm.*\.mp4$/.test(f)) m.files[d + '/' + f] = fs.statSync(`public/a/${d}/${f}`).size; fs.writeFileSync('src/manifest.json', JSON.stringify(m)); }          // MAX WIN: the film of the storm, tools/storm_film.py and storm_pack.sh
