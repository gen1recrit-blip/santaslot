// Special-symbol effects (owner, 2026-11-24: "premium animations on the special symbols ... code-driven effects only ...
// PixiJS filters, tweens and particle containers ... build one symbol first (the scatter/horseshoe), show me, then
// apply the same effects to the others after I approve").
//
// Drawn in the board's own Pixi canvas (boardgl.js): the idle glow and rays sit inside each special cell's container,
// behind its symbol, so they ride every drop, tumble and camera move with it; the shine sweeps across the symbol through
// a mask of its own picture; sparks fly in one capped particle layer over the board. Everything is display only -
// nothing here is awaited by the round, so no effect can delay a spin - and every number lives in SFX_CONFIG.
//
//   SpecialFX.land(r, y)            a special symbol just stopped: squash, gold sparks, a small shake for scatters
//   SpecialFX.anticipation(on)      a real near miss is on the board (renderReveal): the scatters pulse faster
//   SpecialFX.trigger(cells)        the bonus is won: the scatters swell and blaze, a big burst
//   SpecialFX.demo()                QA: lays a horseshoe on the board and plays every effect once
(function () {
  "use strict";

  // ------------------------------------------------------------------ every number lives in config.js (GAME_CONFIG)
  const G = window.GAME_CONFIG || {};
  const SFX_CONFIG = window.SFX_CONFIG = Object.assign({}, G.specials, { turboFactor: G.turboFactor ?? 1 / 3, particles: G.particles || { max: 180 } });
  const WINS = G.wins || {};

  const rapid = () => {
    const t = document.getElementById("turbo");
    return !!(t && t.checked) || (typeof state !== "undefined" && state.skip);
  };
  const dur = ms => ms * (rapid() ? SFX_CONFIG.turboFactor : 1);
  const low = () => window.GAME_QUALITY && GAME_QUALITY.fx < 1;
  const motionOff = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ------------------------------------------------------------------ textures, made once and shared
  let TEX = null;
  function textures() {
    if (TEX) return TEX;
    const make = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); return PIXI.Texture.from(c); };
    TEX = {
      glow: make(256, 256, (g, w) => {
        const rg = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
        rg.addColorStop(0, "rgba(255,255,255,1)"); rg.addColorStop(.35, "rgba(255,255,255,.55)"); rg.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = rg; g.fillRect(0, 0, w, w);
      }),
      rays: make(512, 512, (g, w) => {
        const n = SFX_CONFIG.idle.rayCount, c = w / 2;
        g.translate(c, c);
        for (let i = 0; i < n; i++) {
          g.rotate(2 * Math.PI / n);
          const lg = g.createLinearGradient(0, 0, 0, -c);
          lg.addColorStop(0, "rgba(255,255,255,0)"); lg.addColorStop(.25, "rgba(255,255,255,.9)"); lg.addColorStop(1, "rgba(255,255,255,0)");
          g.fillStyle = lg; g.beginPath(); g.moveTo(0, 0); g.lineTo(-c * .09, -c); g.lineTo(c * .09, -c); g.closePath(); g.fill();
        }
      }),
      streak: make(128, 256, (g, w, h) => {
        const lg = g.createLinearGradient(0, 0, w, 0);
        lg.addColorStop(0, "rgba(255,255,255,0)"); lg.addColorStop(.5, "rgba(255,255,255,1)"); lg.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = lg; g.fillRect(0, 0, w, h);
      }),
      ring: make(128, 128, (g, w) => {   // a thin glowing ring (the aliens' rings)
        const c = w / 2; g.lineWidth = 7; g.strokeStyle = "rgba(255,255,255,.95)"; g.shadowColor = "#fff"; g.shadowBlur = 8;
        g.beginPath(); g.arc(c, c, c - 10, 0, Math.PI * 2); g.stroke();
      }),
      strand: make(64, 16, (g, w, h) => {   // a short tapered strand (straw, a feather's quill)
        g.fillStyle = "#fff"; g.beginPath(); g.moveTo(0, h / 2); g.quadraticCurveTo(w * .5, 0, w, h / 2); g.quadraticCurveTo(w * .5, h, 0, h / 2); g.fill();
      }),
      feather: make(64, 32, (g, w, h) => {
        g.fillStyle = "#fff"; g.beginPath(); g.ellipse(w / 2, h / 2, w / 2 - 2, h / 2 - 3, 0, 0, Math.PI * 2); g.fill();
        g.strokeStyle = "rgba(0,0,0,.25)"; g.lineWidth = 2; g.beginPath(); g.moveTo(3, h / 2); g.lineTo(w - 3, h / 2); g.stroke();
      }),
      spark: make(64, 64, (g, w) => {   // a four-point star with a soft core
        const c = w / 2; g.translate(c, c);
        const rg = g.createRadialGradient(0, 0, 0, 0, 0, c); rg.addColorStop(0, "rgba(255,255,255,1)"); rg.addColorStop(.3, "rgba(255,255,255,.7)"); rg.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = rg; g.beginPath();
        for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? c * .22 : c; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
        g.closePath(); g.fill();
      }),
    };
    return TEX;
  }

  // ------------------------------------------------------------------ the idle: glow, rays, shine
  const live = new Map();   // board cell object (BoardGL.cells[r][y]) -> its effect sprites
  let pulseMul = 1, boost = null;   // boost: { cells:Set, until, scale } while a trigger blazes

  function attach(c) {
    const T = textures(), I = SFX_CONFIG.idle;
    const ps = SFX_CONFIG.perSymbol[c._sfxSym] || {};
    const glow = new PIXI.Sprite(T.glow); glow.anchor.set(.5); glow.blendMode = "add"; glow.tint = ps.glow ?? I.glowColour;
    const rays = new PIXI.Sprite(T.rays); rays.anchor.set(.5); rays.blendMode = "add"; rays.tint = ps.rays ?? I.rayColour;
    const hasRays = I.rays && ps.rays !== null && !low(); rays.visible = hasRays;
    const shine = new PIXI.Sprite(T.streak); shine.anchor.set(.5); shine.blendMode = "add"; shine.alpha = 0;
    const mask = new PIXI.Sprite();   // the symbol's own picture: the shine shows only where the symbol is
    shine.mask = mask;
    c.cont.addChildAt(rays, 0); c.cont.addChildAt(glow, 1);
    c.cont.addChild(mask, shine);
    const fx = { glow, rays, shine, mask, hasRays, sym: c._sfxSym, phase: Math.random() * 6.28, nextShine: performance.now() + 900 + Math.random() * 1500, shineAt: 0 };
    live.set(c, fx);
    return fx;
  }
  function detach(c) {
    const fx = live.get(c);
    if (!fx) return;
    for (const s of [fx.glow, fx.rays, fx.shine, fx.mask]) s.destroy();
    if (fx.sway) { try { fx.sway.cancel(); } catch (e) { /* already gone */ } }
    live.delete(c);
  }
  function nameAt(r, y) {
    // (the game's globals are script-level let/const: read by name, not off window)
    const s = typeof shownSym !== "undefined" && shownSym[r] && shownSym[r][y];
    return s ? (typeof artOf === "function" ? artOf(s.name) : s.name) : "";
  }
  // which cells show a special now: attach / detach (a light scan, a few times a second)
  function scan() {
    const B = window.BoardGL;
    if (!B || !B.on || !B.cells) return;
    const want = new Set();
    B.cells.forEach((col, r) => col && col.forEach((c, y) => {
      const nm = nameAt(r, y);
      if (c && live.has(c) && live.get(c).sym !== nm) detach(c);   // a different special tumbled into the cell
      if (c && SFX_CONFIG.symbols.includes(nm) && c.spr.visible && (c._sfxSym = nm) && !(typeof state !== "undefined" && state.fill)) want.add(c);
    }));
    for (const c of [...live.keys()]) if (!want.has(c)) detach(c);
    for (const c of want) if (!live.has(c)) attach(c);
    if (live.size) wake();
  }

  // ------------------------------------------------------------------ sparks: one capped particle layer
  let layer = null;
  const sparks = [], pools = {};   // live particles; spent sprites per texture, reused (never destroyed: no garbage per spin)
  function sparkLayer() {
    const B = window.BoardGL;
    if (layer || !B || !B.app) return layer;
    layer = new PIXI.Container(); layer.zIndex = 1e9;
    B.app.stage.sortableChildren = true;
    B.app.stage.addChild(layer);
    return layer;
  }
  const take = key => {
    const pool = pools[key] || (pools[key] = []);
    let s = pool.pop();
    if (!s) { s = new PIXI.Sprite(textures()[key]); s.anchor.set(.5); layer.addChild(s); s._key = key; }
    s.visible = true;
    return s;
  };
  const free = s => { s.visible = false; (pools[s._key] || (pools[s._key] = [])).push(s); };
  const rnd = (a, b) => a + Math.random() * (b - a);
  // one burst of particles from a cell's centre. o: { tex, n, colours, speed:[a,b], life:[a,b], size:[a,b] (of the cell
  // width, in texture px), gravity, drag, up (initial lift), spin, grow (end scale), add (additive blend), angle:[a,b] }
  function emit(c, o) {
    if (motionOff()) return;
    const L = sparkLayer(); if (!L) return;
    const P = SFX_CONFIG.particles;
    let n = Math.round(o.n * (low() ? .5 : 1));
    const m = c.cont.worldTransform, b = c.box, cx = m.tx + (b.w / 2) * m.a, cy = m.ty + (b.h / 2) * m.d;
    const T = textures()[o.tex], tw = T.width;
    for (let i = 0; i < n; i++) {
      while (sparks.length >= P.max) free(sparks.shift().s);
      const s = take(o.tex);
      s.blendMode = o.add === false ? "normal" : "add";
      s.tint = o.colours[i % o.colours.length];
      const ang = o.angle ? rnd(o.angle[0], o.angle[1]) : Math.random() * Math.PI * 2, v = rnd(o.speed[0], o.speed[1]);
      const size = b.w * rnd(o.size[0], o.size[1]) / tw;
      s.scale.set(size); s.x = cx + (o.spread ? rnd(-1, 1) * b.w * o.spread : 0); s.y = cy + (o.spread ? rnd(-1, 1) * b.h * o.spread * .6 : 0);
      s.rotation = o.align ? ang : Math.random() * 6.28; s.alpha = 1;
      sparks.push({ s, vx: Math.cos(ang) * v, vy: Math.sin(ang) * v - (o.up || 0), t0: performance.now(), life: dur(rnd(o.life[0], o.life[1])),
                    size, grow: o.grow ?? .5, g: o.gravity ?? .16, drag: o.drag ?? .95, spin: (o.spin ?? .3) * (Math.random() - .5), flut: o.flutter || 0, ph: Math.random() * 6.28 });
    }
    wake();
  }
  function burst(c, n, speed, life) {
    const ps = SFX_CONFIG.perSymbol[c._sfxSym] || {};   // in that symbol's own colours (green for the clover, gold for the Golden Mole ...)
    emit(c, { tex: "spark", n, colours: ps.sparks || SFX_CONFIG.land.sparkColours, speed, life, size: [.12, .26], up: 1.5 });
  }
  // ------------------------------------------------------------------ a symbol's own small life while it rests
  const elOf = c => { if (typeof cellEls === "undefined") return null; for (const col of cellEls) for (const el of col) if (el && el._gl === c) return el; return null; };
  const LIFE = {
    // the clover: a slow sway, now and then a quick shiver of its leaves, and a little leaf drifting off
    flutter(c, fx, now) {
      const F = (SFX_CONFIG.life || {}).flutter; if (!F || motionOff()) return;
      const el = fx.el || (fx.el = elOf(c)); if (!el || !el.animate) return;
      if (!fx.sway) fx.sway = el.animate([{ rotate: -F.swayDeg + "deg" }, { rotate: F.swayDeg + "deg" }], { duration: F.swayMs, direction: "alternate", iterations: Infinity, easing: "ease-in-out", composite: "add" });
      if (!fx.nextShiver) fx.nextShiver = now + rnd(...F.shiverEvery);
      if (now >= fx.nextShiver && !rapid()) {
        fx.nextShiver = now + rnd(...F.shiverEvery); const d = F.shiverDeg;
        el.animate([{ rotate: "0deg", scale: "1" }, { rotate: d + "deg", scale: "1.05" }, { rotate: -d * .8 + "deg", scale: "1.05" }, { rotate: d * .5 + "deg" }, { rotate: -d * .25 + "deg" }, { rotate: "0deg", scale: "1" }], { duration: F.shiverMs, easing: "ease-out", composite: "add" });
      }
      if (!fx.nextLeaf) fx.nextLeaf = now + rnd(...F.leafEvery);
      if (now >= fx.nextLeaf && !low()) {
        fx.nextLeaf = now + rnd(...F.leafEvery);
        emit(c, { tex: "feather", n: 1, colours: F.leafColours, speed: [.4, 1.2], life: [1100, 1700], size: [.1, .15], up: .6, gravity: .03, drag: .97, grow: 1, spin: .2, flutter: 1.1, add: false, spread: .25 });
      }
    },
  };

  // ------------------------------------------------------------------ the frame loop (only while something shows)
  let raf = 0, last = 0;
  function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(step); } }
  function step(now) {
    raf = 0;
    const dt = Math.min(3, (now - last) / (1000 / 60)); last = now;
    const I = SFX_CONFIG.idle, t = now / 1000;
    for (const [c, fx] of live) {
      if (!c.spr.visible || !c.cont.parent) { fx.glow.visible = fx.rays.visible = fx.shine.visible = false; continue; }
      const b = c.box, cx = b.w / 2, cy = b.h / 2, big = boost && boost.cells.has(c) && now < boost.until;
      const k = big ? 1 : .5 + .5 * Math.sin((t * 2 * Math.PI / I.pulseSeconds) * pulseMul + fx.phase);
      fx.glow.visible = true;
      fx.glow.x = cx; fx.glow.y = cy;
      fx.glow.width = fx.glow.height = Math.max(b.w, b.h) * I.glowScale * (big ? 1.3 : 1);
      fx.glow.alpha = (big ? SFX_CONFIG.trigger.glowAlpha : I.glowAlpha[0] + (I.glowAlpha[1] - I.glowAlpha[0]) * k) * c.spr.alpha;
      if (fx.hasRays) {
        fx.rays.visible = true;
        fx.rays.x = cx; fx.rays.y = cy;
        fx.rays.width = fx.rays.height = Math.max(b.w, b.h) * I.rayScale;
        fx.rays.rotation += I.raySpin / 60 * dt * (big ? 2.5 : pulseMul > 1 ? 1.8 : 1);
        fx.rays.alpha = (big ? SFX_CONFIG.trigger.rayAlpha : I.rayAlpha * (.7 + .3 * k)) * c.spr.alpha;
      }
      const lifeFn = LIFE[(SFX_CONFIG.perSymbol[fx.sym] || {}).life]; if (lifeFn) lifeFn(c, fx, now);
      // the shine: now and then one streak sweeps across, only over the symbol's own picture
      fx.mask.texture = c.spr.texture; fx.mask.x = c.spr.x; fx.mask.y = c.spr.y; fx.mask.width = c.spr.width; fx.mask.height = c.spr.height;
      fx.mask.anchor.copyFrom(c.spr.anchor);
      if (I.shine && !low() && !motionOff()) {
        if (!fx.shineAt && now >= fx.nextShine) fx.shineAt = now;
        if (fx.shineAt) {
          const u = (now - fx.shineAt) / dur(I.shineSeconds * 1000);
          if (u >= 1) { fx.shineAt = 0; fx.nextShine = now + 1000 * (I.shineEvery[0] + Math.random() * (I.shineEvery[1] - I.shineEvery[0])); fx.shine.alpha = 0; }
          else {
            fx.shine.visible = true;
            fx.shine.height = b.h * 1.4; fx.shine.width = b.w * I.shineWidth;
            fx.shine.rotation = .35;
            fx.shine.x = -b.w * .3 + b.w * 1.6 * u; fx.shine.y = cy;
            fx.shine.alpha = I.shineAlpha * Math.sin(Math.PI * u) * c.spr.alpha;
          }
        } else fx.shine.visible = false;
      } else fx.shine.visible = false;
    }
    for (let i = sparks.length - 1; i >= 0; i--) {
      const p = sparks[i], u = (now - p.t0) / p.life;
      if (u >= 1) { free(p.s); sparks.splice(i, 1); continue; }
      const dr = Math.pow(p.drag, dt);
      p.vx *= dr; p.vy = p.vy * dr + p.g * dt;
      p.s.x += (p.vx + (p.flut ? Math.sin(now / 120 + p.ph) * p.flut : 0)) * dt; p.s.y += p.vy * dt; p.s.rotation += p.spin * dt;
      p.s.alpha = u < .1 ? u / .1 : 1 - (u - .1) / .9;
      p.s.scale.set(p.size * (1 + (p.grow - 1) * u));
    }
    if (window.BoardGL) BoardGL.touch();
    if (live.size || sparks.length) raf = requestAnimationFrame(step);
  }

  // ------------------------------------------------------------------ the events
  function cellAt(r, y) { const B = window.BoardGL; return B && B.cells && B.cells[r] && B.cells[r][y]; }
  function isSpecial(r, y) { return SFX_CONFIG.symbols.includes(nameAt(r, y)); }

  function land(r, y) {
    if (!isSpecial(r, y) || motionOff()) return;
    const c = cellAt(r, y), el = typeof cellEls !== "undefined" && cellEls[r] && cellEls[r][y];
    const L = SFX_CONFIG.land, ms = dur(L.ms);
    if (el && el.animate) {   // the squash on the cell itself: the board canvas follows the cell's own transform
      const [a, b2, z] = L.squash;
      el.animate([{ transform: "scale(1)" }, { transform: `scale(${a})`, offset: .28 }, { transform: `scale(${b2})`, offset: .58 },
                  { transform: `scale(${1 + (1 - b2) * .35})`, offset: .8 }, { transform: `scale(${z})` }],
                 { duration: ms, easing: "cubic-bezier(.3,.7,.4,1)" });
    }
    if (c) { scan(); burst(c, L.sparks, L.sparkSpeed, L.sparkLife); }
    if (!rapid() && (SFX_CONFIG.perSymbol[nameAt(r, y)] || {}).shake) {   // a small shake for scatters only (skipped in turbo)
      const board = document.getElementById("board");
      if (board && board.animate && L.shakePx) {
        const p = L.shakePx;
        board.animate([{ translate: "0 0" }, { translate: `${p}px ${-p / 2}px` }, { translate: `${-p}px ${p / 2}px` }, { translate: `${p / 2}px 0` }, { translate: "0 0" }],
                      { duration: L.shakeMs, composite: "add" });
      }
    }
    if (L.sound && window.gameSfx) window.gameSfx(L.sound, 60);
  }

  // the same, from a cell element (a tumble's landers carry the element, not its place)
  function landEl(el) {
    if (!el || typeof cellEls === "undefined") return;
    for (let r = 0; r < cellEls.length; r++) { const y = cellEls[r].indexOf(el); if (y >= 0) { land(r, y); return; } }
  }

  let riser = null;
  function anticipation(on, cut = false) {
    pulseMul = on ? SFX_CONFIG.anticipation.pulseMul : 1;
    if (!on && cut && riser) { try { riser.stop(); } catch (e) { /* already over */ } }
    if (!on) riser = null;
    if (live.size) wake();
  }

  // The tease's sound (Squawk Rock: an island drum roll) starts when the second pearl is down (index.html, onCrewLeader),
  // not at the top of the reveal: a roll over an empty board would give the tease away before a pearl had landed.
  function anticSound() {
    if (!riser && SFX_CONFIG.anticipation.sound && window.gameSfx) riser = window.gameSfx(SFX_CONFIG.anticipation.sound, 0) || null;
  }

  function trigger(cellsList) {
    const T = SFX_CONFIG.trigger, ms = dur(T.ms), set = new Set();
    for (const el of cellsList || []) {
      const c = el && el._gl;
      if (!c) continue;
      set.add(c);
      if (el.animate && !motionOff()) el.animate([{ transform: "scale(1)" }, { transform: `scale(${T.scale})`, offset: .3 }, { transform: `scale(${T.scale})`, offset: .75 }, { transform: "scale(1)" }],
                                                 { duration: ms, easing: "cubic-bezier(.3,.7,.4,1)" });
      burst(c, T.sparks, T.sparkSpeed, T.sparkLife);
    }
    // everything that is not triggering dims, softly in and out, so the eye goes to the symbols that did it
    const D = SFX_CONFIG.dim;
    if (D && typeof cellEls !== "undefined" && !motionOff()) {
      const keep = new Set(cellsList || []), a = D.inMs / ms, z = 1 - D.outMs / ms;
      for (const col of cellEls) for (const el of col) if (el && !keep.has(el) && el.animate)
        el.animate([{ opacity: 1 }, { opacity: D.others, offset: Math.min(.4, a) }, { opacity: D.others, offset: Math.max(.6, z) }, { opacity: 1 }], { duration: ms });
    }
    boost = { cells: set, until: performance.now() + ms };
    scan(); wake();
  }

  // ------------------------------------------------------------------ each paying symbol's own win (config.js wins)
  // (owner, 2026-11-24: "every symbol gets its OWN win animation ... so wins look different every time") a motion of the
  // cell itself (the board canvas follows it) and particles of what the symbol is made of; the high-pays bigger.
  const MOTIONS = {
    bounce: [{ transform: "translateY(0) scale(1)" }, { transform: "translateY(-14%) scale(1.06,.94)", offset: .3 }, { transform: "translateY(0) scale(1.08,.92)", offset: .55 }, { transform: "translateY(-5%) scale(1)", offset: .75 }, { transform: "translateY(0) scale(1)" }],
    flap:   [{ transform: "rotate(0)" }, { transform: "rotate(-9deg) scale(1.06)", offset: .15 }, { transform: "rotate(8deg) scale(1.06)", offset: .3 }, { transform: "rotate(-7deg)", offset: .45 }, { transform: "rotate(6deg)", offset: .6 }, { transform: "rotate(-3deg)", offset: .8 }, { transform: "rotate(0)" }],
    rumble: [{ transform: "translate(0,0)" }, { transform: "translate(-3%,1%)", offset: .1 }, { transform: "translate(3%,-1%)", offset: .2 }, { transform: "translate(-3%,0)", offset: .3 }, { transform: "translate(3%,1%)", offset: .4 }, { transform: "translate(-2%,0) scale(1.05)", offset: .55 }, { transform: "translate(0,0) scale(1.05)", offset: .75 }, { transform: "translate(0,0)" }],
    tilt:   [{ transform: "rotate(0)" }, { transform: "rotate(-12deg) translateY(-4%)", offset: .35 }, { transform: "rotate(5deg)", offset: .65 }, { transform: "rotate(0)" }],
    float:  [{ transform: "translateY(0) scale(1)" }, { transform: "translateY(-10%) scale(1.08)", offset: .4 }, { transform: "translateY(-8%) scale(1.06) rotate(3deg)", offset: .65 }, { transform: "translateY(0) scale(1)" }],
    pulse:  [{ transform: "scale(1)" }, { transform: "scale(1.16)", offset: .25 }, { transform: "scale(.96)", offset: .45 }, { transform: "scale(1.1)", offset: .65 }, { transform: "scale(1)" }],
  };
  const PARTS = {   // particle recipes, sizes in cell widths
    puffs:    { tex: "glow",    speed: [1, 2.6], life: [500, 900], size: [.28, .45], up: 1.2, gravity: -.02, drag: .93, grow: 1.6, spin: 0, add: false, spread: .25 },
    feathers: { tex: "feather", speed: [2, 4.5], life: [700, 1100], size: [.12, .18], up: 2.5, gravity: .05, drag: .94, grow: 1, spin: .25, flutter: 1.2, add: false },
    straw:    { tex: "strand",  speed: [2.5, 6], life: [500, 900], size: [.18, .3], up: 2, gravity: .14, drag: .95, grow: .9, spin: .35, add: false, align: true },
    bits:     { tex: "spark",   speed: [2.5, 6], life: [450, 800], size: [.1, .2], up: 2.5, gravity: .2, drag: .95, grow: .6, spin: .3 },
    zap:      { tex: "strand",  speed: [9, 14], life: [220, 380], size: [.5, .9], up: 0, gravity: 0, drag: .9, grow: 1.2, spin: 0, align: true, angle: [-.25, .25] },
    rings:    { tex: "ring",    speed: [0, .4], life: [500, 800], size: [.35, .5], up: 0, gravity: 0, drag: .9, grow: 2.6, spin: 0 },
    bubbles:  { tex: "glow",    speed: [.6, 1.8], life: [600, 1000], size: [.08, .16], up: 2.2, gravity: -.04, drag: .96, grow: 1.3, spin: 0, spread: .3 },
  };
  function win(el, sym) {
    const W = WINS[sym], c = el && el._gl;
    if (!W || motionOff()) return;
    const high = /^H/.test(sym), ms = dur(WINS.ms || 700);
    const keys = MOTIONS[W.motion];
    if (keys && el.animate && !rapid()) el.animate(keys, { duration: ms * (high ? 1.15 : 1), easing: "ease-out", composite: "add" });
    const R = PARTS[W.particles];
    if (R && c) emit(c, Object.assign({}, R, { n: Math.round((WINS.perCell || 6) * (high ? WINS.highScale || 1.6 : 1) * (rapid() ? .5 : 1)),
                                                colours: W.colours, size: high ? R.size.map(v => v * 1.2) : R.size }));
  }

  // ------------------------------------------------------------------ QA: one horseshoe, every effect
  async function demo() {
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const r = 3, y = 2;
    if (typeof setCell === "function") setCell(r, y, { name: "BS" });
    await wait(300); scan();
    land(r, y); await wait(1600);
    anticipation(true); anticSound(); await wait(2400); anticipation(false);
    trigger([cellEls[r][y]]); await wait(1400);
    return "demo done";
  }

  setInterval(scan, 220);
  // QA: index.html?...&fxdemo=1 loops the demo every 9 s once the board is up (display only: it lays a horseshoe on
  // the shown board, never touches a round; a real spin redraws the board as the book has it)
  if (/[?&]fxdemo=1\b/.test(location.search)) {
    const loop = () => setTimeout(async () => { try { if (typeof state !== "undefined" && !state.playing && window.BoardGL && BoardGL.on) await demo(); } catch (e) { /* QA only */ } loop(); }, 9000);
    loop();
  }
  const debug = () => ({ live: live.size, sparks: sparks.length, pool: Object.values(pools).reduce((n, a) => n + a.length, 0), layer: !!layer, first: sparks[0] && { x: sparks[0].s.x, y: sparks[0].s.y, a: sparks[0].s.alpha, sc: sparks[0].s.scale.x, vis: sparks[0].s.visible, parent: !!sparks[0].s.parent } });
  // (2026-11-24 final pass, "first-spin lag": "pre-render every effect ... so textures upload to the GPU ahead of time")
  // during the loading screen: every texture made and uploaded, every particle sprite of every kind made and parked
  // in its pool (hidden), and one frame drawn with them, so the first win or landing allocates and uploads nothing
  async function warm() {
    try {
      const B = window.BoardGL;
      if (!B || !(await B.init()) || !B.app) return;
      const T = textures(), L = sparkLayer();
      for (const t of Object.values(T)) { try { B.app.renderer.texture.initSource(t.source); } catch (e) { /* uploaded on first draw */ } }
      const per = { spark: 70, glow: 40, strand: 40, feather: 24, ring: 16 };
      for (const [key, n] of Object.entries(per)) {
        const made = [];
        for (let i = 0; i < n; i++) { const sp = take(key); sp.alpha = 0; sp.visible = true; made.push(sp); }
        for (const sp of made) free(sp);
      }
      L.visible = true;
      B.app.render();
    } catch (e) { /* warming is a nicety: never a broken load */ }
  }

  // QA only: step the effects by hand and draw the board (a hidden browser tab runs no animation frames)
  const qaFrame = ms => { step(performance.now()); if (window.BoardGL && BoardGL.app) BoardGL.app.render(); return ms; };
  window.SpecialFX = { debug, qaFrame, warm, win, land, landEl, anticipation, anticSound, trigger, demo, scan, config: SFX_CONFIG };
})();
