/* The recorder (only in tests and on the private page): every picture's length, and for the long ones what was going on in them. Runs before the game. */
(() => {
  const now = () => performance.now(), R = window.REC = { on: true, n: 0, ph: 'load', by: {}, slow: [], sync: false, notes: [] }; let ev = {}, evN = {}, mb = 0, js = 0, last = 0, what = [];
  const put = (k, ms, txt) => { ev[k] = (ev[k] || 0) + ms; evN[k] = (evN[k] || 0) + 1; if (txt && (ms > 1.5 || k === 'decoded')) what.push(txt + (ms > .05 ? ' ' + ms.toFixed(1) + ' ms' : '')); };
  const G = window.WebGL2RenderingContext && WebGL2RenderingContext.prototype;
  if (G) {
    const size = a => { const s = a[a.length - 1]; if (a.length >= 9) return [a[3], a[4]]; if (s && typeof s === 'object') return [s.width || s.videoWidth || s.displayWidth || 0, s.height || s.videoHeight || s.displayHeight || 0]; return [0, 0]; };
    for (const n of ['texImage2D', 'texSubImage2D']) { const f = G[n]; G[n] = function (...a) { const t = now(), o = f.apply(this, a), d = now() - t, src = a[a.length - 1]; let [w, h] = size(a); if (n === 'texSubImage2D' && a.length >= 9) { w = a[4]; h = a[5]; } const M = w * h * 4 / 1048576; if (src) { mb += M; put('upload', d, `to the chip ${w}x${h}`); } else put('make', d, `empty ${w}x${h}`); return o; }; }
    for (const n of ['compileShader', 'linkProgram', 'getProgramParameter', 'getShaderParameter', 'getProgramInfoLog', 'getShaderInfoLog', 'getActiveUniform', 'getUniformLocation']) { const f = G[n]; G[n] = function (...a) { const t = now(), o = f.apply(this, a); put('shader', now() - t, n); return o; }; }
    for (const n of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) { const f = G[n]; G[n] = function (...a) { if (R.nodraw) return; const t = now(); f.apply(this, a); put('draw', now() - t, 'draw'); }; }
    for (const n of ['bufferData', 'bufferSubData']) { const f = G[n]; G[n] = function (...a) { const t = now(); f.apply(this, a); put('buffer', now() - t, n); }; }
    for (const n of ['deleteTexture', 'readPixels', 'generateMipmap', 'finish']) { const f = G[n]; G[n] = function (...a) { const t = now(), o = f.apply(this, a); put(n, now() - t, n); return o; }; }
  }
  if (window.createImageBitmap) { const f = window.createImageBitmap; window.createImageBitmap = function (b, ...a) { const t = now(), p = f.call(window, b, ...a); put('decode call', now() - t, 'decode call'); p.then(i => put('decoded', 0, `picture unpacked ${i.width}x${i.height}`), () => { }); return p; }; }
  if (window.BaseAudioContext) { const f = BaseAudioContext.prototype.decodeAudioData; BaseAudioContext.prototype.decodeAudioData = function (...a) { put('sound', 0); what.push('sound unpacking starts'); const p = f.apply(this, a); if (p && p.then) p.then(b => what.push(`sound unpacked ${b.duration.toFixed(0)} s`), () => { }); return p; }; }
  if (window.VideoDecoder) { const f = VideoDecoder.prototype.configure; VideoDecoder.prototype.configure = function (...a) { const t = now(); f.apply(this, a); put('film', now() - t, 'film decoder starts'); what.push('film decoder starts'); }; }
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) R.notes.push([Math.round(e.startTime), Math.round(e.duration)]); if (R.notes.length > 400) R.notes.splice(0, 200); }).observe({ entryTypes: ['longtask'] }); } catch (e) { }
  // what the game is doing
  const hook = () => { const S = window.SS; if (!S || R.hooked) return; R.hooked = 1; let k = 0; const w = (o, n, ph) => { const f = o[n]; if (typeof f !== 'function') return; o[n] = function (...a) { const me = ++k, was = R.act; R.act = ph; const p = f.apply(this, a); if (p && p.then) p.then(() => { if (R.act === ph && me === k) R.act = ''; }, () => { }); return p; }; }; w(S.board, 'reveal', 'drop'); w(S.board, 'fall', 'drop'); w(S.board, 'depart', 'drop'); w(S.board, 'win', 'win'); w(S.board, 'burst', 'win'); w(S.board, 'beaten', 'win'); w(S.ways, 'enter', 'way'); w(S.ways, 'leave', 'way'); w(S.ways, 'gates', 'fight'); };
  const phase = () => { const S = window.SS; if (!S || (S.start && S.start())) return 'load'; hook(); if (S.big.active) return S.game.mode === 'base' ? 'big win' : 'bonus'; if (S.ways.fight.visible || R.act === 'fight' || R.act === 'way') return 'fight'; if (S.game.mode !== 'base') return 'bonus'; if (R.act) return R.act; return S.game.busy ? 'drop' : 'idle'; };
  const real = window.requestAnimationFrame.bind(window), wrap = f => t => { const a = now(); f(t); js += now() - a; }; let q = [], next = 0, sim = false;
  const turn = () => { const L = q; q = []; const t = now(); for (const f of L) f(t); if (R.sync && window.SS) { const gl = SS.app.renderer.gl, a = now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); const d = now() - a; ev.chip = (ev.chip || 0) + d; } look(now()); next = Math.max(now(), next + 1000 / 60); if (q.length || sim) setTimeout(turn, Math.max(0, next - now())); };
  window.requestAnimationFrame = f => { if (!sim) return real(wrap(f)); q.push(wrap(f)); return 1e9; };
  /** a window that is not shown gets one picture a second: our own beat of 60, and every picture is waited for on the chip */
  R.simulate = () => { if (sim) return; sim = true; R.sync = true; next = now(); setTimeout(turn, 0); };
  const look = t => {
    if (last && R.on) { const gap = t - last, ph = R.ph = phase(), b = R.by[ph] ??= { n: 0, worst: 0, o33: 0, o100: 0, h: {}, js: 0, chip: 0, mb: 0 }; b.n++; b.js += js; b.mb += mb; b.chip += ev.chip || 0; if (gap > b.worst) b.worst = gap; if (gap > 33.5) b.o33++; if (gap > 100) b.o100++; const m = Math.min(60, Math.round(gap)); b.h[m] = (b.h[m] || 0) + 1;
      if (gap > 25) { const o = { t: Math.round(t), ph, gap: +gap.toFixed(1), js: +js.toFixed(1), mb: +mb.toFixed(1) }; for (const k in ev) if (ev[k] > .8) o[k] = +ev[k].toFixed(1); if (what.length) o.what = what.slice(0, 7); R.slow.push(o); if (R.slow.length > 700) R.slow.splice(0, 200); } }
    last = t; ev = {}; evN = {}; mb = 0; js = 0; what = []; R.n++;
  };
  const loop = () => { if (!sim) { look(now()); real(loop); } }; real(loop);
  R.report = () => { const o = {}; for (const k in R.by) { const b = R.by[k]; let c = 0, mid = 0, p99 = 0; for (let i = 0; i <= 60; i++) { c += b.h[i] || 0; if (!mid && c >= b.n / 2) mid = i; if (!p99 && c >= b.n * .99) p99 = i; } o[k] = { pictures: b.n, middle: mid, p99, worst: +b.worst.toFixed(0), over33: b.o33, over100: b.o100, script: +(b.js / b.n).toFixed(2), chip: +(b.chip / b.n).toFixed(2), mb: +b.mb.toFixed(0) }; } return { sim, by: o, slow: R.slow.slice().sort((a, b) => b.gap - a.gap).slice(0, 45), long: R.notes.filter(n => n[1] > 60).slice(-60) }; };
  R.clear = () => { R.by = {}; R.slow = []; R.notes = []; };
  // ------------------------------------------------------------ plays by itself: drops, wins, a big win, the three bonuses with their fights
  R.play = async (plan, say = () => { }) => {
    const wait = ms => new Promise(r => setTimeout(r, ms)); while (!window.SS) await wait(100); const S = SS; for (let i = 0; i < 600 && S.start && S.start(); i++) { S.start().press(); await wait(150); } await wait(plan.rest ?? 1500);
    for (const [kind, seed, n] of plan.rounds) for (let i = 0; i < (n || 1); i++) { say(kind); if (seed !== null) S.bank.queue.push(new S.Maker(seed + i).make(kind === 'boost' ? 'boost' : kind)); let end = false; const p = S.game.round(kind).then(() => { end = true; }); while (!end) { await wait(120); if (S.ways.waiting) S.ways.go(); if (S.big.active && S.big.waiting) S.big.tap(); } await p; await wait(plan.gap ?? 350); } return R.report();
  };
})();
