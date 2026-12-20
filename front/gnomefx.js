// Garden Stash: the big blue gnome - the main character standing beside the board.
// He is rigged and animated in Blender (blender/rig2_build.py: a Rigify rig with IK legs, his pictures cut into meshes
// with automatic weights; blender/rig2_anim.py: keyed body + spring physics on hat, beard, moustache, coat and arms).
// The bake (assets/gnome/gnome_anim2.json) holds one small matrix per bone per frame; this file skins the same meshes
// live, so the game shows exactly the Blender animation: sharp at any size, 60 fps, no video and no frame sheets.
//
//   GnomeFX.start(hostElement)   once, with #gnome
//   GnomeFX.react(kind)          the game's character hooks: "win" | "big_win" | "bonus" | "bonus_end" | "anticipation" | "lose" | "spin"
//   GnomeFX.mood(scene)          the scene he stands in: each bonus has its own resting habits (moods below)
//   GnomeFX.play(name)           any of his moves by name (testing)
// A stronger reaction is never cut short by a weaker one. Nothing runs while the tab is hidden or he is off screen.
// Nothing here is random: the same round always plays the same moves (replays must look identical).
(function () {
  "use strict";
  const GNOME_CONFIG = {
    dir: "assets/gnome/", file: "gnome_anim2.json",
    idleEvery: [6, 8, 5, 9, 7], // s between his small idle habits, in turn
    blendMs: 190,               // how long one move melts into the next
    tint: 0xe6ebff,             // a touch of moonlight so he sits in the night garden
    // his own version of every job: [moves (taken in turn), how long it holds the stage (ms), rank]
    reacts: {
      spin:         [["watchSpin"], 900, .2],
      win:          [["nod", "hop", "wiggle"], 1700, 1],
      big_win:      [["celebrate", "laugh", "dance"], 3300, 2],
      bonus:        [["celebrate"], 3300, 3],
      bonus_end:    [["bow"], 2100, 1],
      anticipation: [["lean"], 2600, .5],
      lose:         [["slump", "sigh", "shake"], 2000, .4],
    },
    // what he does between reactions in each scene
    moods: {
      base:     ["lookAround", "footTap", "yawn", "rock"],
      fillup:   ["lookAround", "footTap", "rock"],     // Pot of Gold: keeping an eye on the coins
      zombie:   ["dance", "wiggle", "rock"],           // Garden Party: dancing
      midnight: ["lookAround", "yawn"],                // Moonlight Garden: sleepy, watching the night
      nitro:    ["hop", "wiggle", "dance"],            // Full Bloom: thrilled
    },
  };
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let host = null, app = null, g = null, D = null, P = [], NB = 0, B = null, SNAP = null, SW = {}, mood = "base", busyUntil = 0, rank = 0, nextIdle = 0, last = 0, seen = true, live = false;
  let cur = null, curT = 0, blend = 1, speed = 1; const turn = {};
  const next = (key, list) => { turn[key] = (turn[key] || 0) + 1; return list[(turn[key] - 1) % list.length]; };
  const UNITS_H = 2170, UNITS_W = 1500, FEET = 110;   // the room his canvas gives him (hat tip, a jump, arms out, shadow)
  const lin = v => { v = Math.max(0, Math.min(1, v)); return Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055)); };

  function layout() {
    if (!app || !host || !g) return;
    const h = host.clientHeight || 300; let dpr = Math.min(window.devicePixelRatio || 1, 2);
    // he stands a little taller than his box, feet on the same spot (hat tip to boots is ~1830 units). Owner, 2026-12-02:
    // "make the gnome taller" (h / 2060); 2026-12-03: "make th gnome taller" (h / 1790, 15 % more), then "to tall remove 8% og
    // his hight" (h / 1946) and, shown the two side by side, "i like the left one better": the 15 % one stays
    const s = h / 1790;
    const cw = Math.round(UNITS_W * s), ch = Math.round(UNITS_H * s);
    // (owner, 2026-12-03: "the game feels a bit laggy") he is drawn afresh on every frame, and 15 % taller is a third more
    // pixels. His canvas now holds exactly the pixels the screen shows of him (the page is usually drawn smaller than its
    // own units - k0 - and he was being painted at full size and then shrunk), and never more than 2 million: what he was
    // before he grew, at most. Nothing anyone can see; less for the graphics card to fill, sixty times a second.
    const k0 = host.getBoundingClientRect().height / h || 1;
    dpr *= Math.min(1, k0);
    const px = cw * ch * dpr * dpr;
    if (px > 2e6) dpr *= Math.sqrt(2e6 / px);
    dpr = Math.max(.75, dpr);
    app.renderer.resolution = dpr; app.renderer.resize(cw, ch);
    Object.assign(app.canvas.style, { width: cw + "px", height: ch + "px", left: ((host.clientWidth - cw) / 2).toFixed(1) + "px", top: (h - ch + FEET * s).toFixed(1) + "px" });
    g.scale.set(s); g.position.set(cw / 2, ch - FEET * s);
  }
  // ---- playback of the Blender bake ----
  const M = new (window.PIXI ? PIXI.Matrix : Object)();
  function pose() {                                       // every bone's matrix at this moment, melted from the last move
    const C = D.clips[cur], n = C.n, fpos = Math.min(n - 1, curT * D.fps), f0 = Math.floor(fpos), f1 = Math.min(n - 1, f0 + 1), k = fpos - f0, tr = C.tr;
    for (let j = 0; j < NB; j++) {
      const t = tr[j], a = t.length === 1 ? t[0] : t[f0], b = t.length === 1 ? t[0] : t[f1], o = j * 6;
      for (let i = 0; i < 6; i++) { const v = a[i] + (b[i] - a[i]) * k; B[o + i] = blend < 1 ? SNAP[o + i] + (v - SNAP[o + i]) * blend : v; }
    }
    const fn = k >= .5 ? f1 : f0;
    for (const key in C.sw) { const s = C.sw[key]; SW[key] = s.length === 1 ? s[0] : s[fn]; }
  }
  function show() {
    pose();
    for (const p of P) {
      const vis = p.group === undefined || SW[p.group] === p.gi;
      if (p.type === "ell") {
        const o = p.bone * 6, det = B[o] * B[o + 3] - B[o + 1] * B[o + 2]; p.o.visible = vis && Math.abs(det) > 1e-6;
        if (p.o.visible) { M.set(B[o], B[o + 1], B[o + 2], B[o + 3], B[o + 4], B[o + 5]); p.o.setFromMatrix(M); }
        continue;
      }
      p.o.visible = vis; if (!vis) continue;
      const v = p.v, vb = p.vb, vw = p.vw, out = p.out;
      for (let i = 0, n = v.length / 2; i < n; i++) {    // skin: each point follows up to three bones
        const x = v[2 * i], y = v[2 * i + 1]; let X = 0, Y = 0;
        for (let q = 0; q < 3; q++) { const w = vw[3 * i + q]; if (w === 0) continue; const o = vb[3 * i + q] * 6; X += w * (B[o] * x + B[o + 2] * y + B[o + 4]); Y += w * (B[o + 1] * x + B[o + 3] * y + B[o + 5]); }
        out[2 * i] = X; out[2 * i + 1] = Y;
      }
      p.o.vertices = out;
    }
  }
  function play(name) {
    if (!D || !D.clips[name]) return false;
    SNAP.set(B); blend = cur ? 0 : 1; cur = name; curT = 0; return true;
  }
  function react(kind) {
    const R = GNOME_CONFIG.reacts[kind]; if (!R || !g) return;
    const now = performance.now();
    if (now < busyUntil && R[2] < rank) return;          // a stronger reaction is playing
    rank = R[2]; busyUntil = now + R[1]; nextIdle = busyUntil + next("idleGap", GNOME_CONFIG.idleEvery) * 1000;
    play(next(kind, R[0]));
  }
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(.05, (now - last) / 1000 || 0); last = now;
    if (document.hidden || !seen || host.hidden || !cur) return;
    if (now >= busyUntil) {
      rank = 0;
      if (now >= nextIdle && !RM && cur === "idle" && GNOME_CONFIG.idleHabits !== false) { nextIdle = now + next("idleGap", GNOME_CONFIG.idleEvery) * 1000; play(next("mood_" + mood, GNOME_CONFIG.moods[mood] || GNOME_CONFIG.moods.base)); }
    }
    step(dt * speed);
  }
  function step(dt) {                                    // move him on by dt seconds and draw
    curT += dt; blend = Math.min(1, blend + dt * 1000 / GNOME_CONFIG.blendMs);
    const C = D.clips[cur], len = (C.n - 1) / D.fps;
    if (curT >= len) { if (C.loop) curT -= len; else { SNAP.set(B); blend = 0; cur = "idle"; curT = 0; } }
    show(); app.render();
  }
  // the wrist: the cuff end of a sleeve, and how far the base of the showing hand is from it (rig units)
  const at = (bone, x, y) => { const o = bone * 6; return [B[o] * x + B[o + 2] * y + B[o + 4], B[o + 1] * x + B[o + 3] * y + B[o + 5]]; };
  function wrist(side) {
    const sl = P.find(p => p.name === "sleeve" + side), w = at(sl.wb, sl.wrist[0], sl.wrist[1]); let gap = 0, shape = "";
    for (const p of P) if (p.group === "hand" + side && p.o.visible) { const b = at(p.vb[0], p.pivot[0], p.pivot[1]); gap = Math.hypot(b[0] - w[0], b[1] - w[1]); shape = p.name; }
    return { x: w[0] * g.scale.x + g.position.x + parseFloat(app.canvas.style.left), y: w[1] * g.scale.y + g.position.y + parseFloat(app.canvas.style.top), gap, shape };
  }
  async function start(el) {
    if (live || typeof PIXI === "undefined") return; live = true; host = el;
    try {
      app = new PIXI.Application();
      await app.init({ backgroundAlpha: 0, antialias: true, autoDensity: false, resolution: 1, width: 4, height: 4, preference: "webgl",
          // (perf, 2026-12-20) Pixi's idle GC off: it dropped any texture not drawn for a minute from the GPU and uploaded it
          // again the moment it was next needed - an effect's first frame after a quiet minute
          gcActive: false, textureGCActive: false, renderableGCActive: false });
      app.ticker.stop();
      Object.assign(app.canvas.style, { position: "absolute", pointerEvents: "none", display: "block" });
      host.appendChild(app.canvas);
      const IN = window.GNOME_INLINE;                      // (the one-file test page carries everything inside it)
      D = IN ? IN.json : await (await fetch(GNOME_CONFIG.dir + GNOME_CONFIG.file)).json();
      const names = [...new Set(D.parts.filter(p => p.img).map(p => p.img))], tex = {};
      await Promise.all(names.map(async n => { if (IN) { const im = new Image(); im.src = IN.img[n]; await im.decode(); tex[n] = PIXI.Texture.from(im); } else tex[n] = await PIXI.Assets.load(GNOME_CONFIG.dir + n + ".webp"); }));
      NB = D.bones.length; B = new Float32Array(NB * 6); SNAP = new Float32Array(NB * 6);
      g = new PIXI.Container(); g.tint = GNOME_CONFIG.tint; app.stage.addChild(g);
      P = D.parts.map(p => {                                // (the bake lists his pieces back to front)
        const q = { type: p.type, name: p.name, group: p.group, gi: p.gi, pivot: p.pivot, wrist: p.wrist };
        if (p.type === "ell") { q.bone = p.bone; q.o = new PIXI.Graphics().ellipse(p.cx, p.cy, p.rx, p.ry).fill({ color: (lin(p.color[0]) << 16) | (lin(p.color[1]) << 8) | lin(p.color[2]), alpha: p.alpha }); }
        else {
          q.v = new Float32Array(p.v); q.vb = new Uint16Array(p.vb); q.vw = new Float32Array(p.vw); q.out = new Float32Array(p.v.length);
          q.o = new PIXI.MeshSimple({ texture: tex[p.img], vertices: q.out, uvs: new Float32Array(p.uv), indices: new Uint32Array(p.idx) });
          if (p.wrist) { let best = 0, bd = 1e9; for (let i = 0; i < p.v.length / 2; i++) { const d = (p.v[2 * i] - p.wrist[0]) ** 2 + (p.v[2 * i + 1] - p.wrist[1]) ** 2; if (d < bd) { bd = d; best = i; } } q.wb = p.vb[best * 3]; }
        }
        g.addChild(q.o); return q;
      });
      cur = "idle"; curT = 0; blend = 1; show();
      layout(); nextIdle = performance.now() + 3000;
      new ResizeObserver(layout).observe(host);
      let rz = 0; addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(layout, 150); });   // (the page's own scale changes with the window: his canvas keeps to the screen's pixels)
      if (window.IntersectionObserver) new IntersectionObserver(es => { seen = es[0].isIntersecting; }).observe(host);
      requestAnimationFrame(frame);
    } catch (e) { console.warn("the gnome is unavailable:", e.message); window.GNOME_ERROR = e.message; }
  }
  window.GnomeFX = { start, react, play, prefetch() {}, mood(scene) { mood = GNOME_CONFIG.moods[scene] ? scene : "base"; nextIdle = performance.now() + 1500; }, config: GNOME_CONFIG,
    get clips() { return D ? Object.keys(D.clips) : []; }, get now() { return cur; }, get time() { return curT; }, get blend() { return blend; }, get fps() { return D.fps; }, frames(name) { return D.clips[name].n; }, set speed(v) { speed = v; }, get speed() { return speed; }, step, wrist,
    seek(name, t) { cur = name; curT = t; blend = 1; show(); app.render(); } };
})();
