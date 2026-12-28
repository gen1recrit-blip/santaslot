// every text of the small windows and the info pages as social mode shows them, against Stake's list.   node tools/social.mjs
import * as es from 'esbuild'; import fs from 'fs';
const BAD = /\b(bets?|betting|rebets?|autobets?|buy(s|ing|er)?|bought|purchas\w*|cash\w*|money|currenc\w*|credit\w*|deposit\w*|withdraw\w*|fund\w*|wager\w*|gambl\w*|stak(e|es|ed|ing)|pay(s|ing|out|outs|table|line|lines)?|paid|costs?|prices?|charged?)\b|\$/i, n = [];
await es.build({ entryPoints: ['src/words.ts'], bundle: true, format: 'esm', outfile: '/tmp/gb/words.mjs' }); const w = await import('/tmp/gb/words.mjs'); w.useSocial(true);
const walk = (o, p) => { if (typeof o === 'string') { n.push(p); if (BAD.test(o.replace(/\{\w+\}/g, '')) && !/\/(id|\d\/1)$/.test(p)) console.log('NOT ALLOWED', p, '|', o); } else if (o && typeof o === 'object') for (const k in o) walk(o[k], p + '/' + k); };
const S = fs.readFileSync('src/words.ts', 'utf8'), keys = [...S.slice(S.indexOf('const SAY'), S.indexOf('const SOCIAL')).matchAll(/(?:^|[ ,{])(\w+): (?=['"[{])/g)].map(m => m[1]).filter(k => !['title', 'text', 'keys'].includes(k)); for (const k of keys) walk(w.say(k), 'words/' + k);
const lay = (a, b) => Array.isArray(a) && Array.isArray(b) && a.length === b.length ? a.map((p, i) => lay(p, b[i])) : a && b && typeof a === 'object' && typeof b === 'object' && !Array.isArray(b) ? Object.fromEntries(Object.keys(a).map(k => [k, k in b ? lay(a[k], b[k]) : a[k]])) : b;
walk(lay(JSON.parse(fs.readFileSync('src/win/pages.json')).pages, JSON.parse(fs.readFileSync('src/win/pages_social.json')).pages), 'info');
for (const f of fs.readdirSync('src').filter(f => f.endsWith('.ts') && f !== 'words.ts')) for (const m of fs.readFileSync('src/' + f, 'utf8').replace(/\/\*[\s\S]*?\*\/|^\s*\/\/.*$/gm, '').matchAll(/'([A-Z][A-Z0-9 ]{2,}|[A-Z][a-z]+ [a-z][^']*)'/g)) { n.push(f); if (BAD.test(m[1])) console.log('NOT ALLOWED', f, '|', m[1]); }
console.log(n.length, 'texts looked at');
