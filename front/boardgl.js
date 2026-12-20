// The board's symbols, drawn in one WebGL canvas (perf, 2026-11-04).
//
// Every symbol used to be a 2D canvas of its own inside its cell - 49 of them, each redrawn at 30 fps and
// each its own compositor layer - and on a phone the browser spent most of every frame committing those
// layers (owner: "not running well enough for mobile devices"). Now one Pixi canvas, laid in the board
// between the multiplier values and the reels, draws them all from per-clip atlases (each clip's Blender
// frames, resized once to the size the screen shows them). The cells stay in the page exactly as they
// were - every drop, tumble, burst, pop, spotlight and camera move is still the same CSS on the same
// elements, firing the same events the game waits on - they simply hold no picture any more: this canvas
// reads where each cell is (its layout, plus its animated transform and opacity while it is moving) and
// draws the symbol there. A resting board reads nothing and only redraws when an idle steps a frame.
// What a cell still shows itself (a Multi's value on its brick, the flat icons of the first seconds or of
// reduced motion) stays in the cell, over this canvas, as before.
//
//   BoardGL.init()                     -> Promise<boolean>   (false: the 2D path carries on)
//   BoardGL.atlas(id, clip, url, k, dens)    -> Promise<{ frames }>   (dens: the density url's sheet is at)
//   BoardGL.touch()                    the board needs drawing
(function () {
  "use strict";
  const PAD = 72;        // css px the canvas reaches past the board: the reels clip 60 px out at the sides; pops and bursts swell past the edge
  // device px per css px at most (a 3x phone draws its board at 2x: a third of the pixels to fill); the low quality tier
  // 1.5 (quality.js: older phones and tablets fill half the pixels again, and get the smaller symbol sheets with it)
  const maxRes = () => Math.min(2, window.GAME_QUALITY ? GAME_QUALITY.boardRes : 2);
  const TOP_CLIP = { spinning: 0, tumbling: 24 }, SIDE_CLIP = 60;
  const FIT = typeof SYM_FIT === "number" ? SYM_FIT : .92;   // a symbol's share of its tile (index.html SYM_FIT)   // the reels' clip-paths (.reel.spinning / .reel.tumbling)

  let app = null, board = null, root = null, tried = null;
  let dirty = true, geoDirty = true, res = 1, W = 0, H = 0;
  // A safety net (owner, 2026-11-17: "the symbols can be invisable sometimes ... it just happened to me like 5 times"):
  // a cell is only re-read while it animates or when its class changes, so a missed animation event could leave it
  // drawn from a stale opacity or place - a column of icons gone. Every SWEEP_MS each resting cell is read again in
  // full, and the board redrawn only if something it shows actually changed.
  const SWEEP_MS = 250;
  let lastSweep = 0;
  const seen = c => `${c.op}|${c.ico}|${c.z}|${c.smop}|${c.m ? [c.m.a, c.m.b, c.m.c, c.m.d, c.m.e, c.m.f].join() : ""}`;
  const C = [];          // C[r][y]: per cell { cell, box, cont, spr, sm, cls, m, op, z, act, reread, at }
  const R = [];          // per reel { el, x, y, w, h, clip, cont, mask }
  const smearTex = new Map();
  const id3 = () => new DOMMatrix();

  function resolution() {
    const fit = board && board.offsetWidth ? board.getBoundingClientRect().width / board.offsetWidth : 1;
    return Math.max(.5, Math.min(maxRes(), window.devicePixelRatio || 1) * (fit > 0 ? fit : 1));
  }

  async function init() {
    if (tried) return tried;
    tried = (async () => {
      if (/[?&]boardgl=0\b/.test(location.search) || typeof PIXI === "undefined") return false;
      board = document.getElementById("board");
      if (!board) return false;
      try {
        app = new PIXI.Application();
        await app.init({ backgroundAlpha: 0, antialias: false, autoDensity: true, resolution: resolution(), width: 4, height: 4, preference: "webgl",
          // (perf, 2026-12-20) Pixi's idle GC off: it dropped any texture not drawn for a minute from the GPU and uploaded it
          // again the moment it was next needed - an effect's first frame after a quiet minute
          gcActive: false, textureGCActive: false, renderableGCActive: false });
      } catch (e) { console.warn("board canvas unavailable:", e.message); app = null; return false; }
      app.ticker.remove(app.render, app);
      app.ticker.stop();   // the board runs its own frame loop (below): nothing of ours rides Pixi's ticker
      app.canvas.addEventListener("webglcontextlost", onLost, false);
      app.canvas.addEventListener("webglcontextrestored", onRestored, false);
      app.canvas.className = "boardgl";
      app.canvas.setAttribute("aria-hidden", "true");
      const ml = document.getElementById("multLayer");
      board.insertBefore(app.canvas, ml ? ml.nextSibling : board.firstChild);
      root = new PIXI.Container();
      root.sortableChildren = true;
      app.stage.addChild(root);
      board.classList.add("gl");
      // what moves a cell: its own animations and transitions, and its icon box's (the spotlight's fade)
      // which part of the cell moves: the cell (its transform, opacity), its icon box (the spotlight's fade)
      // or its motion blur - only that part is read while it does (the Multi's value and the rest draw themselves)
      const part = (c, t) => t === c.cell ? "aCell" : t === c.cell.ico ? "aIco" : t === c.cell.smear ? "aSm" : null;
      const on = e => { const c = cellOf(e.target), k = c && part(c, e.target); if (k) { c[k]++; c.act++; c.at = performance.now(); dirty = true; } };
      const off = e => { const c = cellOf(e.target), k = c && part(c, e.target); if (k) { c[k] = Math.max(0, c[k] - 1); c.act = Math.max(0, c.act - 1); c.reread = true; dirty = true; } };
      for (const t of ["animationstart", "transitionrun"]) board.addEventListener(t, on, true);
      for (const t of ["animationend", "animationcancel", "transitionend", "transitioncancel"]) board.addEventListener(t, off, true);
      addEventListener("resize", () => { geoDirty = true; });
      if (typeof ResizeObserver === "function") new ResizeObserver(() => { geoDirty = true; }).observe(board);
      // Its own frame loop, not Pixi's ticker (bug, 2026-11-17): with maxFPS set, the ticker could stall from the
      // start and never call tick - no layout, no cells, a board of empty tiles ("the symbols dont load correctly",
      // "the symbols can be invisable sometimes"). An error in one frame never stops the next.
      // (owner, 2026-12-02, on a computer: "the symbols ... stutter or jerk", "on turbo it lags") The loop used to skip any
      // frame that came under 15 ms after the last one drawn. That is every other frame on a 120 Hz screen, as meant - but
      // on a 75, 90, 100 or 144 Hz monitor it drew every second or third frame (37-50 a second), and on a screen whose
      // frames are not evenly spaced it dropped one now and then: fast moves (a turbo spin above all) looked choppy.
      // Now every frame the screen gives is drawn; only a phone / tablet or the light tier on a fast screen (over ~100 Hz)
      // draws every other one, counted, so its pace is even too.
      const coarse = (() => { try { return matchMedia("(pointer: coarse)").matches; } catch (e) { return false; } })();
      let lastT = 0, frameMs = 16.7, odd = false;
      const loop = now => {
        requestAnimationFrame(loop);
        const d = now - lastT; lastT = now;
        if (d > 2 && d < 60) frameMs += (d - frameMs) * .08;   // the screen's own frame time, smoothed
        const half = frameMs < 10.5 && (coarse || !!(window.GAME_QUALITY && GAME_QUALITY.low));
        if (half) { odd = !odd; if (odd) return; }
        try { tick(); } catch (e) { console.warn("board canvas frame:", e); }
      };
      requestAnimationFrame(loop);
      document.addEventListener("visibilitychange", () => { dirty = true; geoDirty = true; });
      BoardGL.on = true;
      return true;
    })();
    return tried;
  }

  function cellOf(t) {
    const el = t && t.closest ? t.closest(".cell") : null;
    return el && el._gl;
  }

  // ---------------------------------------------------------------- atlases
  // One clip's frames as one texture: the sheet decoded off the main thread and resized as a whole, on a
  // whole-pixel grid, to k of its size; each frame a rectangle of it. Built a couple at a time.
  // Once the texture is on the GPU its decoded pixels are let go (perf, 2026-11-09: every atlas was held
  // twice over, 100-180 MB of ImageBitmaps behind the GPU's own copy). So the texture is kept on the GPU
  // for good - never handed to Pixi's idle-texture GC, which would want those pixels to upload it again -
  // and if the GPU context is lost, every atlas is built afresh from its file (rebuild) once it is back.
  let busy = 0;
  const waiting = [];
  const slot = () => busy < 2 ? (busy++, Promise.resolve()) : new Promise(r => waiting.push(r));
  const free = () => { const n = waiting.shift(); if (n) n(); else busy--; };
  const NO_SHIFT = [0, 0];
  const built = new Set();   // every atlas handed out: { id, clip, url, k, frames, source }
  // A picture decoded at w x h. createImageBitmap with resize options does it in one go off the main thread (Chrome,
  // Firefox, Safari 17+); an older Safari (iOS 15/16) ignores the options - or has no createImageBitmap at all before
  // 15 - so whatever comes back at another size is drawn down onto a canvas of the size wanted (compatibility,
  // 2026-11-23). Returns an ImageBitmap or a canvas; releasePic lets either go.
  async function decodeSized(blob, w, h) {
    let pic = null;
    if (typeof createImageBitmap === "function") {
      try { pic = await createImageBitmap(blob, { resizeWidth: w, resizeHeight: h, resizeQuality: "high" }); }
      catch (e) { try { pic = await createImageBitmap(blob); } catch (e2) { pic = null; } }
    }
    if (!pic) {
      const url = URL.createObjectURL(blob), im = new Image();
      im.src = url;
      try { await (im.decode ? im.decode() : new Promise((ok, no) => { im.onload = ok; im.onerror = no; })); }
      finally { URL.revokeObjectURL(url); }
      pic = im;
    }
    const pw = pic.naturalWidth || pic.width, ph = pic.naturalHeight || pic.height;
    if (pw === w && ph === h) return pic;
    const cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    const g = cv.getContext("2d");
    g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high";
    g.drawImage(pic, 0, 0, w, h);
    releasePic(pic);
    return cv;
  }
  function releasePic(p) {
    if (!p) return;
    if (typeof p.close === "function") p.close();
    else if (p instanceof HTMLCanvasElement) { p.width = p.height = 0; }
  }
  window.decodeSized = decodeSized;

  async function build(id, clip, url, k, dens) {   // dens: the sheet density url is at (default SYMF.density)
    // (2026-11-24) the downloads start at once, every page of every clip side by side: only the decoding and the
    // GPU upload go two at a time (slot). Fetched inside the slot, the sheets came down two at a time too.
    const D = dens || SYMF.density, sh0 = SYMF.man.symbols[id].sheets[D][clip];
    const npg = sh0.rects ? (sh0.pages || [0]).length : 1;
    const blobs = Array.from({ length: npg }, (_, p) => { const u = p ? url.replace(/\.webp$/, "_p" + p + ".webp") : url;
      return fetch(u).then(r => r.ok ? r.blob() : Promise.reject(new Error(u + " -> HTTP " + r.status))); });
    blobs.forEach(b => b.catch(() => {}));   // (a failure is thrown where it is awaited, below)
    await slot();
    try {
      const m = SYMF.man.symbols[id], sh = m.sheets[D][clip], n = m.clips[clip].frames;
      // a packed sheet (tools/haydayhaul/symsheet.py, perf 2026-11-23): each frame cropped to what it shows,
      // sh.rects[f] = [x, y, w, h, ox, oy] on an sw x sh sheet - about half the pixels of the old grid of whole
      // boxes (cols), which is still taken
      // (2026-11-23) a clip too big for one 2048 px page is on several (symsheet.py): sh.pages = [[w, h], ...], each
      // rect's 7th number its page, the pages <ID>_<clip>.webp, <ID>_<clip>_p1.webp, ... - one texture each
      const rects = sh.rects, cols = sh.cols || 1, rows = Math.ceil(n / cols);
      const fw = k < 1 ? Math.max(1, Math.round(sh.w * k)) : sh.w, fh = k < 1 ? Math.max(1, Math.round(sh.h * k)) : sh.h;
      const dims = rects ? (sh.pages || [[sh.sw, sh.sh]]) : [[cols * sh.w, rows * sh.h]];
      const sources = [], scale = [];
      for (let p = 0; p < dims.length; p++) {
        const [SW, SH] = dims[p], u = p ? url.replace(/\.webp$/, "_p" + p + ".webp") : url;
        const kw = rects ? Math.max(1, Math.round(SW * Math.min(1, k))) : cols * fw, kh = rects ? Math.max(1, Math.round(SH * Math.min(1, k))) : rows * fh;
        const blob = await (blobs[p] || fetch(u).then(r => r.ok ? r.blob() : Promise.reject(new Error(u + " -> HTTP " + r.status))));
        // decoded straight to the size it is drawn at, off the main thread where the browser can (decodeSized)
        const bmp = await decodeSized(blob, kw, kh);
        scale.push([bmp.width / SW, bmp.height / SH]);   // what it really came out at
        const base = PIXI.Texture.from(bmp);
        base.source.scaleMode = "linear";
        base.source.autoGarbageCollect = false;
        let up = false;
        try { app.renderer.texture.initSource(base.source); up = !lost; } catch (e) { /* uploaded on first draw instead */ }
        if (up) releasePic(bmp);   // the GPU has it
        sources.push(base.source);
      }
      const frames = [];
      for (let f = 0; f < n; f++) {
        if (rects) {   // the crop, trimmed out of the whole box (orig): a sprite sized to the box draws it where it sits
          const [x, y, w, h, ox, oy, pg = 0] = rects[f], [kx, ky] = scale[pg];
          frames.push(new PIXI.Texture({ source: sources[pg], frame: new PIXI.Rectangle(x * kx, y * ky, w * kx, h * ky),
            orig: new PIXI.Rectangle(0, 0, fw, fh), trim: new PIXI.Rectangle(ox * fw / sh.w, oy * fh / sh.h, w * fw / sh.w, h * fh / sh.h) }));
        } else frames.push(new PIXI.Texture({ source: sources[0], frame: new PIXI.Rectangle((f % cols) * fw, Math.floor(f / cols) * fh, fw, fh) }));
      }
      return { frames, fw, fh, k, sources };
    } finally { free(); }
  }
  async function atlas(id, clip, url, k, dens) {
    const a = await build(id, clip, url, k, dens);
    const rec = { id, clip, url, k, dens, frames: a.frames, sources: a.sources };
    built.add(rec);
    return { frames: rec.frames, fw: a.fw, fh: a.fh, k };   // the same array the rebuild refills
  }
  // the GPU context gone: its textures with it. Nothing is drawn from them until each is built again.
  let lost = false;
  function onLost(e) {
    e.preventDefault();   // ask for it back
    lost = true;
    for (const r of built) { r.frames.length = 0; for (const s of r.sources) { try { s.destroy(); } catch (err) { /* already gone */ } } }
    dirty = true;
  }
  async function onRestored() {
    lost = false;
    for (const r of built) {
      build(r.id, r.clip, r.url, r.k, r.dens).then(a => { r.sources = a.sources; r.frames.push(...a.frames); dirty = true; },
        err => console.warn("board atlas not rebuilt:", r.id, r.clip, err.message));
    }
  }

  // A radial glow behind a winning symbol (owner, 2026-11-12): one soft disc (white core, orange, a blue edge), made once, drawn additively
  // behind the symbol while it plays its win ("hit") clip, swelling up and fading with it.
  let glowTex = null;
  function glowTexture() {
    if (glowTex) return glowTex;
    const N = 256, cv = document.createElement("canvas");
    cv.width = cv.height = N;
    const g = cv.getContext("2d"), rg = g.createRadialGradient(N / 2, N / 2, 0, N / 2, N / 2, N / 2);
    rg.addColorStop(0, "rgba(255, 246, 236, 1)");      // white core,
    rg.addColorStop(.28, "rgba(255, 150, 50, .75)");   // orange,
    rg.addColorStop(.62, "rgba(70, 130, 255, .22)");   // a blue edge (the palette: white, orange, blue)
    rg.addColorStop(1, "rgba(50, 100, 255, 0)");
    g.fillStyle = rg; g.fillRect(0, 0, N, N);
    return (glowTex = PIXI.Texture.from(cv));
  }
  function winGlow(c, rig, b) {
    const cl = rig._gclip === "hit" && rig._m.clips.hit;
    if (!cl) { if (c.gw.visible) c.gw.visible = false; return; }
    const p = cl.frames > 1 ? rig._gf / (cl.frames - 1) : 0;
    c.gw.x = b.w / 2; c.gw.y = b.h / 2;
    c.gw.width = c.gw.height = Math.max(b.cw, b.ch) * (1.25 + .3 * Math.sin(Math.PI * p));
    c.gw.alpha = Math.sin(Math.PI * Math.min(1, p * 1.15)) * .85 * c.op * c.ico;
    c.gw.visible = true;
  }

  function smearTexture(cell) {
    const bg = cell.smear && cell.smear.style.backgroundImage;
    const u = bg && /url\("?([^")]+)"?\)/.exec(bg);
    if (!u) return null;
    let t = smearTex.get(u[1]);
    if (t === undefined) {
      smearTex.set(u[1], null);
      const im = new Image();
      im.onload = () => { smearTex.set(u[1], PIXI.Texture.from(im)); dirty = true; };
      im.src = u[1];
      return null;
    }
    return t;
  }

  // ---------------------------------------------------------------- layout
  // where each cell and reel sits inside the board (offsets walked up to it, like cellCentre: #app is
  // scaled to fit, so a rect would not be a layout length)
  function offsetIn(el) {
    let x = 0, y = 0, e = el;
    while (e && e !== board) {
      x += e.offsetLeft; y += e.offsetTop;
      e = e.offsetParent;
      if (e && e !== board) { x += e.clientLeft; y += e.clientTop; }
    }
    return { x, y };
  }
  // A layout that cannot run yet (the board hidden or not built: offsetWidth 0, no cells) is retried every frame.
  // (bug, 2026-11-17: it used to mark itself done before that check, so a board laid out a moment after the
  // canvas came up - the first play, a replay - never had its cells registered and drew no symbols at all,
  // or a column short: "the symbols can be invisable sometimes", "the symbols dont load correctly")
  const cellsMissing = () => C.length < cellEls.length || cellEls.some((col, r) => !C[r] || C[r].length < col.length);
  function layout() {
    if (!board.offsetWidth || !cellEls.length || cellEls.some(col => !col.length)) return;   // geoDirty stays: next frame
    geoDirty = false;
    W = board.offsetWidth + 2 * PAD; H = board.offsetHeight + 2 * PAD;
    const r2 = resolution();
    if (r2 !== res || app.renderer.width !== Math.round(W * r2) || app.renderer.height !== Math.round(H * r2)) {
      res = r2;
      app.renderer.resolution = res;
      app.renderer.resize(W, H);
    }
    Object.assign(app.canvas.style, { left: -PAD - board.clientLeft + "px", top: -PAD - board.clientTop + "px", width: W + "px", height: H + "px" });
    for (let r = 0; r < cellEls.length; r++) {
      const reel = reelEls[r];
      if (!R[r]) {
        const cont = new PIXI.Container(); cont.sortableChildren = true;
        const mask = new PIXI.Graphics();
        R[r] = { el: reel, clip: "", cont, mask };
        root.addChild(cont); root.addChild(mask); mask.visible = false;
      }
      const p = offsetIn(reel);
      Object.assign(R[r], { x: p.x, y: p.y, w: reel.offsetWidth, h: reel.offsetHeight, clip: "?" });
      for (let y = 0; y < cellEls[r].length; y++) {
        const cell = cellEls[r][y];
        if (!C[r]) C[r] = [];
        let c = C[r][y];
        if (!c) {
          const cont = new PIXI.Container(), sm = new PIXI.Sprite(), spr = new PIXI.Sprite(), sh = new PIXI.Sprite(), rim = new PIXI.Sprite();
          const gw = new PIXI.Sprite(glowTexture());
          sm.visible = false; spr.visible = false; sh.visible = false; gw.visible = false; rim.visible = false;
          rim.tint = 0xFFF4DC;   // (2026-11-24 final pass, "rim light") the symbol's own silhouette in warm white, a hair up-left behind it
          sh.tint = 0x000000;   // the symbol's soft drop shadow: its own frame in black, a little down and right (same batch)
          gw.anchor.set(.5); gw.blendMode = "add";   // the win's radial glow behind the symbol (winGlow)
          cont.addChild(sm, gw, sh, rim, spr);
          c = C[r][y] = { cell, cont, spr, sh, rim, sm, gw, cls: null, m: null, op: 1, ico: 1, z: 0, act: 0, aCell: 0, aIco: 0, aSm: 0, reread: true, at: 0, order: r * 100 + y, smop: 0, smm: null, tex: null };
          cell._gl = c;
          root.addChild(cont);
        }
        const q = offsetIn(cell);
        c.box = { x: q.x, y: q.y, w: cell.offsetWidth, h: cell.offsetHeight, cw: cell.clientWidth, ch: cell.clientHeight, bl: cell.clientLeft, bt: cell.clientTop };
        c.reread = true;
      }
    }
    dirty = true;
  }

  // ---------------------------------------------------------------- what CSS is doing to a cell now
  function matrixOf(cs) {
    const o = cs.transformOrigin.split(" ").map(parseFloat);
    let m = id3().translate(o[0] || 0, o[1] || 0);
    if (cs.translate && cs.translate !== "none") { const t = cs.translate.split(" ").map(parseFloat); m = m.translate(t[0] || 0, t[1] || 0); }
    if (cs.rotate && cs.rotate !== "none") m = m.rotate(parseFloat(cs.rotate.split(" ").pop()) || 0);
    if (cs.scale && cs.scale !== "none") { const s = cs.scale.split(" ").map(parseFloat); m = m.scale(s[0], s.length > 1 ? s[1] : s[0]); }
    if (cs.transform && cs.transform !== "none") m = m.multiply(new DOMMatrix(cs.transform));
    return m.translate(-(o[0] || 0), -(o[1] || 0));
  }
  // a 2D matrix about the element's own top left; the common case (only `transform`, a matrix) without DOMMatrix
  function mat(cs) {
    const tf = cs.transform, tr = cs.translate, ro = cs.rotate, sc = cs.scale;
    const plain = (!sc || sc === "none") && (!tr || tr === "none") && (!ro || ro === "none");
    if (plain && tf === "none") return null;
    if (plain && tf.startsWith("matrix(")) {
      const v = tf.slice(7, -1).split(","), a = +v[0], b = +v[1], c = +v[2], d = +v[3];
      const o = cs.transformOrigin, i = o.indexOf(" "), ox = parseFloat(o) || 0, oy = parseFloat(o.slice(i + 1)) || 0;
      return { a, b, c, d, e: +v[4] + ox - (a * ox + c * oy), f: +v[5] + oy - (b * ox + d * oy) };
    }
    const M = matrixOf(cs);
    return { a: M.a, b: M.b, c: M.c, d: M.d, e: M.e, f: M.f };
  }
  function read(c, all) {
    if (all || c.aCell) {
      const cs = getComputedStyle(c.cell);
      c.m = mat(cs);
      c.op = parseFloat(cs.opacity);
      c.z = parseInt(cs.zIndex, 10) || 0;
    }
    if (all || c.aIco) c.ico = c.cell.ico ? parseFloat(getComputedStyle(c.cell.ico).opacity) : 1;
    const s = c.cell.smear;
    if (s && (all || c.aSm)) {
      const ss = getComputedStyle(s);
      c.smop = parseFloat(ss.opacity);
      c.smm = c.smop > .005 ? mat(ss) : null;
    } else if (!s) c.smop = 0;
  }

  // ---------------------------------------------------------------- the frame
  function tick() {
    if (document.hidden || !board) return;
    if (geoDirty || cellsMissing()) layout();
    if (!C.length) return;
    const now = performance.now();
    const sweep = now - lastSweep > SWEEP_MS;
    if (sweep) lastSweep = now;
    // the reels' clips while tiles are on the move
    for (const rr of R) {
      if (!rr) continue;
      const cl = rr.el.classList, clip = cl.contains("spinning") ? "spinning" : cl.contains("tumbling") ? "tumbling" : "";
      if (clip === rr.clip) continue;
      rr.clip = clip; dirty = true; rr.cont.zIndex = 0;
      if (clip) {
        const t = TOP_CLIP[clip];
        rr.mask.clear().rect(PAD + rr.x - SIDE_CLIP, PAD + rr.y - t, rr.w + 2 * SIDE_CLIP, rr.h + 2 * t).fill(0xffffff);
        rr.mask.visible = true; rr.cont.mask = rr.mask;
      } else { rr.cont.mask = null; rr.mask.visible = false; }
    }
    for (let r = 0; r < C.length; r++) {
      const rr = R[r], hiddenReel = rr && rr.clip === "spinning";
      for (const c of C[r]) {
        if (!c) continue;
        const cell = c.cell;
        if (cell.className !== c.cls) { c.cls = cell.className; c.reread = true; }
        if (c.act > 0 && now - c.at > 4000 && !(cell.getAnimations ? cell.getAnimations({ subtree: true }).length : 0)) { c.act = c.aCell = c.aIco = c.aSm = 0; c.reread = true; }
        if (c.act > 0 || c.reread) { read(c, c.reread); c.reread = false; dirty = true; }
        else if (sweep) { const was = seen(c); read(c, true); if (seen(c) !== was) dirty = true; }
        // the symbol: the frame its rig is showing (symDraw), on the clip's box inside the rig
        const ico = cell.ico, rig = ico && ico.firstElementChild;
        const g = rig && rig._gclip ? SYMF.sheets.get(rig._name + "_" + rig._gclip) : null;
        const tex = g && g.atlas ? g.atlas.frames[rig._gf] : null;
        const show = !!tex && !hiddenReel && c.op * c.ico > .003;
        if (tex !== c.tex) { c.tex = tex; dirty = true; }
        if (!show) { if (c.spr.visible || c.sm.visible) { c.spr.visible = false; c.sh.visible = false; c.rim.visible = false; c.sm.visible = false; c.gw.visible = false; dirty = true; } continue; }
        // the cell in the board, as CSS has it now
        const b = c.box, mm = new PIXI.Matrix();
        // (2026-11-24, "the symbols don't look clear") a cell that is only moved, not scaled or turned - every resting
        // one - sits on whole canvas pixels, and its picture too (below): no half-pixel blur from the filtering
        const flat = !c.m || (c.m.a === 1 && c.m.b === 0 && c.m.c === 0 && c.m.d === 1);
        const snap = v => flat ? Math.round(v * res) / res : v;
        if (c.m) mm.set(c.m.a, c.m.b, c.m.c, c.m.d, snap(c.m.e + PAD + b.x), snap(c.m.f + PAD + b.y));
        else mm.set(1, 0, 0, 1, snap(PAD + b.x), snap(PAD + b.y));
        c.cont.setFromMatrix(mm);
        const parent = rr && rr.clip ? rr.cont : root;
        if (c.cont.parent !== parent) parent.addChild(c.cont);
        c.cont.zIndex = c.z * 1000 + c.order;
        if (rr && rr.clip) rr.cont.zIndex = Math.max(rr.cont.zIndex || 0, c.cont.zIndex);
        // the rig: the icon's footprint scaled into the cell's FIT box, centred; the clip's box inside it
        const m = rig._m, rw = m.icon[0] * 10, rh = m.icon[1] * 10, bx = m.clips[rig._gclip].box;
        const sR = Math.min(b.cw * FIT / rw, b.ch * FIT / rh) * (window.symScaleOf ? window.symScaleOf(rig._name) : 1);
        c.spr.texture = tex;
        const ctr = m.centre || NO_SHIFT;   // the picture's own centre on the cell's (tools/falcos/centre_symbols.py)
        c.spr.x = snap(b.w / 2 + ((bx[0] + m.icon[0] / 2) * 10 - rw / 2 + ctr[0]) * sR);
        c.spr.y = snap(b.h / 2 + ((bx[1] + m.icon[1] / 2) * 10 - rh / 2 + ctr[1]) * sR);
        c.spr.width = bx[2] * 10 * sR; c.spr.height = bx[3] * 10 * sR;
        c.spr.alpha = c.op * c.ico;
        c.spr.visible = true;
        c.sh.texture = tex;
        c.sh.x = c.spr.x + b.w * .025; c.sh.y = c.spr.y + b.h * .035;
        c.sh.width = c.spr.width; c.sh.height = c.spr.height;
        c.sh.alpha = .38 * c.spr.alpha;
        c.sh.visible = true;
        c.rim.texture = tex;
        c.rim.x = c.spr.x - b.w * .012; c.rim.y = c.spr.y - b.h * .016;
        c.rim.width = c.spr.width; c.rim.height = c.spr.height;
        c.rim.alpha = .3 * c.spr.alpha;
        c.rim.visible = !(window.GAME_QUALITY && GAME_QUALITY.low);   // (the low tier: one sprite fewer a cell)
        winGlow(c, rig, b);
        // the motion blur behind a falling tile (.smear: left 6%, 88% wide, its foot 6% up, 1.7 boxes tall: 1 + SMEAR.trail)
        const st = c.smop > .005 ? smearTexture(cell) : null;
        if (st) {
          const sw = b.cw * FIT, sh = b.ch * FIT * 1.7, sx = b.bl + b.cw * (1 - FIT) / 2, sy = b.bt + b.ch * (1 + FIT) / 2 - sh;
          // its own transform (the stretch) is about its own box: then the box is moved to where it sits
          const sm = c.smm ? new PIXI.Matrix(c.smm.a, c.smm.b, c.smm.c, c.smm.d, c.smm.e, c.smm.f) : new PIXI.Matrix();
          sm.translate(sx, sy);
          c.sm.texture = st;
          c.sm.setFromMatrix(sm);
          c.sm.scale.set(c.sm.scale.x * sw / st.width, c.sm.scale.y * sh / st.height);
          c.sm.alpha = c.smop * c.op * c.ico;
          c.sm.visible = true;
        } else if (c.sm.visible) c.sm.visible = false;
      }
    }
    if (dirty) { dirty = false; app.render(); }
  }

  // a quality tier stepping down (quality.js) changes how many device px the board is drawn at: lay it out again
  if (window.GAME_QUALITY) GAME_QUALITY.on(() => { geoDirty = true; dirty = true; });
  window.BoardGL = { on: false, init, atlas, touch: () => { dirty = true; }, get MAX_RES() { return maxRes(); }, get app() { return app; }, get cells() { return C; } };   // cells: read-only, for QA
})();
