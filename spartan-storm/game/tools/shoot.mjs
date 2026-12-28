// Opens the built game in the real Chrome with its clock in our hands and takes pictures at exact moments.
//   node tools/shoot.mjs <out prefix> <WxH[@dpr][m]> <url query> <what>      what: a list like  spin,0.5,1.2,...  (seconds of the game after the press)
import http from 'http'; import fs from 'fs'; import path from 'path'; import puppeteer from 'puppeteer-core';
export const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.json': 'application/json', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.webm': 'audio/webm', '.woff2': 'font/woff2' };
export function serve(root) { return new Promise(r => { const s = http.createServer((q, a) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(root, u === '/' ? 'index.html' : u); if (!f.startsWith(path.resolve(root)) || !fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); fs.createReadStream(f).pipe(a); }); s.listen(0, '127.0.0.1', () => r({ s, port: s.address().port })); }); }
export async function open(size, query, root = 'dist', extra = []) {
  const m = /^(\d+)x(\d+)(?:@([\d.]+))?(m)?$/.exec(size), W = +m[1], H = +m[2], D = +(m[3] || 1), mob = !!m[4]; const { s, port } = await serve(path.resolve(root));
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: true, protocolTimeout: 600000, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio', '--disable-dev-shm-usage', ...extra] }); const p = await b.newPage(); const log = [];
  p.on('console', c => log.push(c.type() + ': ' + c.text())); p.on('pageerror', e => log.push('PAGE ERROR ' + e.message + '\n' + (e.stack || '').slice(0, 600))); p.on('requestfailed', q => log.push('FAILED ' + q.url())); p.on('response', q => { if (q.status() >= 400) log.push(q.status() + ' ' + q.url()); });
  if (mob) await p.setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1'); await p.setViewport({ width: W, height: H, deviceScaleFactor: D, isMobile: mob, hasTouch: mob }); p.setDefaultTimeout(300000); await p.goto(`http://127.0.0.1:${port}/?${query}`, { timeout: 300000, waitUntil: 'domcontentloaded' }); return { p, b, s, log, close: async () => { await b.close(); s.close(); } };
}
export const grab = async (p, dt, n, f) => { const u = await p.evaluate(([dt, n]) => SS.tick(dt, n), [dt, n]); if (f) fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); };
if (process.argv[1].endsWith('shoot.mjs')) {
  const [, , out, size, query, what] = process.argv, g = await open(size, 'step=1&' + query); const t0 = Date.now();
  try {
    await g.p.waitForFunction('window.SS&&window.SS.all', { timeout: 240000, polling: 300 }); console.log('open after', ((Date.now() - t0) / 1000).toFixed(1), 's', await g.p.evaluate('({tier:SS.tier,phone:SS.phone,ready:Math.round(SS.ready),mb:+SS.gpuMB().toFixed(1),kind:SS.pl().kind})')); let t = 0;
    for (const w of what.split(',')) { if (w === 'spin') { await g.p.evaluate('SS.game.press()'); t = 0; } else if (w.startsWith('js:')) console.log(await g.p.evaluate(w.slice(3))); else { const T = +w, n = Math.max(1, Math.round((T - t) * 60)); await grab(g.p, 1 / 60, n, `${out}_${w}.jpg`); t = T; } }
  } catch (e) { console.log('ERR', e.message); } for (const l of g.log) console.log(l); await g.close(); process.exit(0);
}
