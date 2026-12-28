// raw sheets (png) -> webp.  node tools/enc.mjs <raw dir> <out dir> [quality] [only names starting with ...]
import sharp from 'sharp'; import fs from 'fs'; import path from 'path';
const [,, src, out, q = '86', only = ''] = process.argv; fs.mkdirSync(out, { recursive: true }); sharp.concurrency(1);
const LOSSLESS = /^(flow|sdf|lut)/;
let sum = 0;
for (const f of fs.readdirSync(src).filter(f => f.endsWith('.png') && f.startsWith(only)).sort()) {
  const o = path.join(out, f.replace(/\.png$/, '.webp')); if (fs.existsSync(o) && fs.statSync(o).mtimeMs > fs.statSync(path.join(src, f)).mtimeMs) { sum += fs.statSync(o).size; continue; }
  const im = sharp(path.join(src, f)); const m = await im.metadata();
  await im.webp(LOSSLESS.test(f) ? { lossless: true, effort: 5 } : { quality: +q, alphaQuality: 92, smartSubsample: true, effort: 5 }).toFile(o);
  const s = fs.statSync(o).size; sum += s; console.log(o, m.width + 'x' + m.height, (s / 1024).toFixed(0) + ' KB');
}
for (const f of fs.readdirSync(src).filter(f => f.endsWith('.json') && f.startsWith(only))) fs.copyFileSync(path.join(src, f), path.join(out, f));
console.log('TOTAL', (sum / 1048576).toFixed(2), 'MB');
