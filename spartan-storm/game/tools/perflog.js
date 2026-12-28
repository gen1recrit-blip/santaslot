/* Only in the private test page: notes how fast the game runs on this computer (frame times, picture size, graphics card) in the page's own store, so that what is slow can be found. Nothing else is noted. */
(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)); while (!window.SS) await wait(200);
  const raw = [], long = []; let last = 0; const f = n => { if (last) { raw.push(n - last); if (raw.length > 900) raw.shift(); } last = n; requestAnimationFrame(f); }; requestAnimationFrame(f);
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) long.push([Math.round(e.startTime), Math.round(e.duration)]); if (long.length > 60) long.splice(0, long.length - 60); }).observe({ entryTypes: ['longtask'] }); } catch (e) { }
  const S = window.SS, r = S.app.renderer, gl = r.gl, q = (a, p) => a.length ? +a[Math.min(a.length - 1, Math.floor(a.length * p))].toFixed(1) : 0, sum = a => { const s = a.slice().sort((x, y) => x - y); return { n: s.length, p50: q(s, .5), p90: q(s, .9), p99: q(s, .99), max: q(s, 1) }; };
  let gpu = ''; try { const e = gl.getExtension('WEBGL_debug_renderer_info'); gpu = String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch (e) { }
  const cpu = [], card = []; const R = r.render.bind(r); let ext = null, wq = null, tick = 0; try { ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); } catch (e) { }
  r.render = (...a) => { const t = performance.now(); let my = null; if (ext && !wq && ++tick % 20 === 0) { my = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, my); } const o = R(...a); if (my) { gl.endQuery(ext.TIME_ELAPSED_EXT); wq = my; } else if (wq && gl.getQueryParameter(wq, gl.QUERY_RESULT_AVAILABLE)) { if (!gl.getParameter(ext.GPU_DISJOINT_EXT)) { card.push(gl.getQueryParameter(wq, gl.QUERY_RESULT) / 1e6); if (card.length > 200) card.shift(); } gl.deleteQuery(wq); wq = null; } cpu.push(performance.now() - t); if (cpu.length > 600) cpu.shift(); return o; };
  const db = window.claude && window.claude.use ? await window.claude.use('db') : null; window.SS.perfdb = !!db; if (!db) return;
  const id = 'run-' + Date.now().toString(36); let k = 0;
  const note = async () => {
    k++; const P = S.perf, d = { at: new Date().toISOString(), k, up: Math.round(performance.now() / 1000), gpu, ua: navigator.userAgent.slice(-120), dpr: devicePixelRatio, win: [innerWidth, innerHeight], canvas: [S.app.canvas.width, S.app.canvas.height], res: r.resolution, tier: S.tier, texMB: Math.round(S.gpuMB()), seen: document.visibilityState, focus: document.hasFocus(), browser: sum(raw), game: sum(P.t), late: P.late, frames: P.n, render_ms: sum(cpu), card_ms: sum(card), script_ms: +(P.js || 0).toFixed(2), long: long.slice(-12), heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, busy: !!(S.game && S.game.busy) };
    try { await db.doc('perf/' + id + '-' + String(k).padStart(2, '0')).set(d); } catch (e) { console.warn('perf note', e); }
  };
  for (const s of [6, 6, 8, 10, 15, 20, 30, 30, 60, 60, 120]) { await wait(s * 1000); if (document.visibilityState === 'visible') await note(); }
})();
