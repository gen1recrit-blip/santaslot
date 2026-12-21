/* symfx.js - the special symbols' effects (Squawk Rock).
 *
 * The motion is authored in Blender (blender/symfx_build.py, scene "SymFX") and baked to assets/symfx/symfx.json:
 * for every clip, every moving piece's 2D matrix, opacity and "u" (travel along a line the game supplies) at 30 fps.
 * This file only plays that data back - it adds no motion of its own and nothing random, so a clip looks the same
 * every time it runs (a replay is identical).
 *
 *   const fx = SymFX.play("cannon_fire", { host, x, y, ux, uy, size, sym, symSize, to, only, flip, rate, reduced });
 *   await fx.at("stab");      // an event the clip marks (the frame it happens on)
 *   fx.finish();              // a clip with a hold waits there, its pieces staying on the board, until this
 *   await fx.done;            // everything it added has been taken away again
 *
 *   x, y      where the clip's origin goes in the host (px) - the middle of a cell
 *   ux, uy    px for one unit of travel across / down (the board's cell pitch)
 *   size      px for one unit of sprite size (a cell's width)
 *   sym       the image for the clip's symbol piece (the mower, the shovel, the mole); symSize its size in cells
 *   to        [dx, dy] px: the line "u" runs along
 *   only      tag => bool: which tagged pieces to play (the cells the shovel really covers, MAX-only flowers)
 *   rot       degrees: the whole clip turned to this angle (a shooting star falling along its line)
 *   rate      a number or a function: playback speed (the game's tempo)
 *   lite      true on a phone / the low quality tier: every other loose piece (clippings, petals, pebbles, puffs of
 *             smoke) is left out and the moving symbol casts no shadow - the motion of what remains is unchanged
 */
(function () {
  "use strict";
  const DIR = "assets/symfx/";
  let data = null, ready = null;
  const keep = [];   // the decoded sprites, held so a clip's first frame never waits on the network

  function load() {
    if (ready) return ready;
    ready = fetch(DIR + "symfx.json").then(r => r.ok ? r.json() : Promise.reject(r.status)).then(j => {
      data = j;
      for (const n of Object.keys(j.sprites)) {
        const im = new Image();
        im.decoding = "async"; im.src = DIR + n + ".webp";
        if (im.decode) im.decode().catch(() => {});
        keep.push(im);
      }
      return j;
    }).catch(e => { console.warn("symfx: effects not loaded", e); data = null; return null; });
    return ready;
  }

  const css = document.createElement("style");
  css.textContent =
    ".symfx{position:absolute;width:0;height:0;pointer-events:none;z-index:9}" +
    ".symfx img{position:absolute;display:block;max-width:none;object-fit:contain;will-change:transform,opacity;user-select:none;-webkit-user-drag:none}" +
    ".symfx .sfxmask{position:absolute;overflow:hidden}" +
    ".symfx img.sfxsym{filter:drop-shadow(0 6px 4px rgba(0,0,0,.42))}" +
    ".symfx.lite img.sfxsym{filter:none}";
  document.head.appendChild(css);

  function play(name, o) {
    o = o || {};
    const clip = name && typeof name === "object" ? name : data && data.clips[name];   // a clip by name, or one the game put together itself (cannonClip)
    const waits = {}, hit = new Set();
    let ended = false, doneRes;
    const done = new Promise(r => { doneRes = r; });
    const fire = n => {
      if (hit.has(n)) return;
      hit.add(n);
      const w = waits[n];
      if (w) { waits[n] = null; for (const f of w) f(); }
    };
    const at = n => new Promise(res => { if (ended || hit.has(n)) res(); else (waits[n] || (waits[n] = [])).push(res); });
    const finishAll = () => {
      if (ended) return;
      ended = true;
      for (const n of Object.keys(waits)) { const w = waits[n]; if (w) { waits[n] = null; for (const f of w) f(); } }
      doneRes();
    };
    if (!clip || o.reduced || !o.host) {   // nothing to show: every wait is answered at once
      finishAll();
      return { at, finish() {}, remove() {}, done, frames: 0 };
    }

    const ux = o.ux || o.size || 100, uy = o.uy || ux, size = o.size || ux;
    const to = o.to || [0, 0], flip = o.flip ? -1 : 1;
    const root = document.createElement("div");
    root.className = o.lite ? "symfx lite" : "symfx";
    root.style.left = o.x + "px"; root.style.top = o.y + "px";
    if (o.z != null) root.style.zIndex = o.z;
    if (flip < 0 || o.rot) root.style.transform = (flip < 0 ? "scaleX(-1) " : "") + (o.rot ? `rotate(${o.rot}deg)` : "");
    o.host.appendChild(root);

    const tracks = [];
    let loose = 0;
    for (const t of clip.tr) {
      if (t.tag && o.only && !o.only(t.tag)) continue;
      if (o.lite && /^(lavadrop\d|smoke|sclump\d|gbits|spark)$/.test(t.s) && (loose++ & 1)) continue;
      tracks.push({ t, el: null, box: null, n: t.m.length / t.k, gone: false });
    }
    const make = tk => {
      const t = tk.t, isSym = t.s[0] === "$";
      const sp = isSym ? null : data.sprites[t.s];
      const w = (isSym ? (o.symSize || 1) : sp.w) * size, h = (isSym ? (o.symSize || 1) : sp.h) * size;
      const img = document.createElement("img");
      img.alt = ""; img.draggable = false;
      img.src = isSym ? (o.sym || "assets/flat/" + t.s.slice(1) + ".webp") : DIR + t.s + ".webp";
      if (isSym) img.className = "sfxsym";
      let left = -t.piv[0] * w, top = -t.piv[1] * h, box = img;
      if (t.mask) {
        box = document.createElement("div");
        box.className = "sfxmask";
        const m = t.mask;
        box.style.cssText = `left:${m[0] * ux}px;top:${m[1] * uy}px;width:${(m[2] - m[0]) * ux}px;height:${(m[3] - m[1]) * uy}px;z-index:${t.z}`;
        if (t.rad) box.style.borderRadius = (t.rad * size) + "px";   // (the lava's column: rounded like the cells)
        left -= m[0] * ux; top -= m[1] * uy;
        box.appendChild(img);
      } else img.style.zIndex = t.z;
      img.style.left = left + "px"; img.style.top = top + "px";
      img.style.width = w + "px"; img.style.height = h + "px";
      img.style.transformOrigin = (t.piv[0] * 100) + "% " + (t.piv[1] * 100) + "%";
      root.appendChild(box);
      tk.el = img; tk.box = box;
    };
    const drop = tk => { if (tk.box) { tk.box.remove(); tk.box = tk.el = null; } };
    const draw = f => {
      for (const tk of tracks) {
        if (tk.gone) continue;
        const t = tk.t, k = t.k, i = f - t.f0;
        if (i < 0) continue;
        if (i >= tk.n) { drop(tk); tk.gone = true; continue; }   // its part is over: taken off the board
        // (its last frame is held to the end of that frame, so a piece that hands over to another - a clod to its
        // heap, the mole in the open to the mole behind the ground line - never leaves a gap between them)
        const i0 = Math.min(tk.n - 1, Math.floor(i)), q = Math.min(1, i - i0), A = i0 * k, B = Math.min(tk.n - 1, i0 + 1) * k, m = t.m;
        const L = j => m[A + j] + (m[B + j] - m[A + j]) * q;
        const alpha = L(6);
        if (alpha <= .003) { if (tk.box) tk.box.style.display = "none"; continue; }
        if (!tk.el) make(tk);
        const u = k > 7 ? L(7) : 0;
        tk.box.style.display = "";
        tk.el.style.opacity = alpha >= .997 ? "" : alpha.toFixed(3);
        tk.el.style.transform = `matrix(${L(0).toFixed(4)},${L(1).toFixed(4)},${L(2).toFixed(4)},${L(3).toFixed(4)},${(L(4) * ux + u * to[0] * flip).toFixed(2)},${(L(5) * uy + u * to[1]).toFixed(2)})`;
      }
    };

    const evs = Object.keys(clip.ev).map(n => [n, clip.ev[n]]).sort((a, b) => a[1] - b[1]);
    const rateOf = () => Math.max(.05, typeof o.rate === "function" ? o.rate() : (o.rate || 1));
    let f = 0, last = performance.now(), released = clip.hold == null, holding = false, raf = 0;
    const end = () => {
      cancelAnimationFrame(raf); clearInterval(pulse);
      root.remove();
      finishAll();
    };
    const step = () => {
      if (ended) return;
      const now = performance.now();
      if (!holding) f += (now - last) / 1000 * data.fps * rateOf();
      last = now;
      if (!released && f >= clip.hold) { f = clip.hold; holding = true; }
      for (const [n, fr] of evs) if (f >= fr) fire(n);
      if (f >= clip.n) { end(); return; }
      draw(f);
    };
    const frame = () => { step(); if (!ended) raf = requestAnimationFrame(frame); };
    // (a hidden tab gets no animation frames: this slow pulse keeps the clip's events on time, so a round never waits on it)
    const pulse = setInterval(() => { if (performance.now() - last > 180) step(); }, 200);
    draw(0);
    raf = requestAnimationFrame(frame);

    return {
      at, done, frames: clip.n,
      finish() { if (!released) { released = true; holding = false; last = performance.now(); } },
      remove: end,
    };
  }

  window.SymFX = { load, play, ready: () => !!data, clips: () => data ? Object.keys(data.clips) : [], data: () => data };
})();
