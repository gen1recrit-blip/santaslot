// Garden Stash - the garden at night, alive (owner, 2026-12-02: "make the whole background animated ... literally
// everything"). It replaces Moo From Mars's scenefx.js and keeps its interface (SceneFX.start / layout / surge / react /
// park ...), so the rest of the game talks to it unchanged.
//
// One Pixi canvas laid exactly over #bgwall's picture (same cover-fit as the CSS background, which stays underneath as
// the fallback). In it, back to front:
//   - the painting itself as a bendable sheet: trees, vines, flowers, hedge, mushrooms and the front grass sway in a
//     travelling wind (assets/scene/garden.json holds how much each part may move; the house and the moon hold still)
//   - the sky (masked to the painted sky): twinkling stars, a slow Milky-Way shimmer, thin clouds drifting past the
//     moon, a shooting star now and then, the moon's breathing halo
//   - the cottage: window and door light flickering like a fire inside, light spilling on the grass, chimney smoke
//   - the glowing mushrooms pulsing, each on its own clock, with spores rising; the moonflowers breathing
//   - fireflies wandering and blinking, mist drifting over the lawn, a shimmer of dew on the grass
// Everything is code-driven from GARDEN_CONFIG below. Low quality tier / reduced motion: fewer of each, no bending.
(function () {
  "use strict";
  const GARDEN_CONFIG = {
    wind: { px: 9, speed: .55, gustEvery: [6, 14], gust: 1.9, grassPx: 7 },
    stars: { count: 110, twinkle: [1.2, 4.5], colours: [0xffffff, 0xcfe4ff, 0xfff3c4] },
    shootingStar: { every: [9, 22], ms: 900 },
    clouds: { count: 4, speed: [4, 10], alpha: .2 },
    moon: { haloAlpha: [.22, .42], seconds: 5.5 },
    house: { flicker: [.55, 1], spill: .3, smokeEvery: .45 },
    mushrooms: { alpha: [.12, .5], seconds: [2.4, 5], spores: 26 },
    flowers: { alpha: [.05, .3], seconds: 4.2 },
    fireflies: { count: 26, speed: [8, 26], blink: [1.4, 4] },
    mist: { count: 6, alpha: .1, speed: [6, 14] },
    dew: { count: 30 },
    react: { ms: 900 },     // a win: the garden lights surge for a moment (SceneFX.surge / react)
  };
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const LITE = () => RM || !!(window.GAME_QUALITY && GAME_QUALITY.low);
  const rand = (a, b) => a + Math.random() * (b - a);
  const hex = s => parseInt(String(s).replace("#", ""), 16);
  let host = null, app = null, cfg = null, rect = null, root = null, live = false, surgeT = 0, parked = false;
  let W = 2560, H = 1440, t = 0, gust = 0, gustAt = 4, mesh = null, base = null;
  const parts = [];   // { step(dt, t) }

  function plateBox() {
    const w = host.clientWidth, h = host.clientHeight, cs = getComputedStyle(host);
    const size = (cs.backgroundSize || "cover").split(",").pop().trim();
    let s;
    if (size === "contain") s = Math.min(w / W, h / H);
    else if (size === "cover") s = Math.max(w / W, h / H);
    else {
      const [a, b = "auto"] = size.split(/\s+/);
      const len = (v, box, nat) => v.endsWith("%") ? box * parseFloat(v) / 100 / nat : v.endsWith("px") ? parseFloat(v) / nat : null;
      s = len(a, w, W) ?? len(b, h, H) ?? Math.max(w / W, h / H);
    }
    const pw = W * s, ph = H * s, pos = (cs.backgroundPosition || "50% 50%").split(",").pop().trim().split(/\s+/);
    const at = (v, free) => v.endsWith("%") ? free * parseFloat(v) / 100 : v.endsWith("px") ? parseFloat(v) : free / 2;
    return { x: at(pos[0] || "50%", w - pw), y: at(pos[1] || "50%", h - ph), w: pw, h: ph, s };
  }
  function layout() {
    if (!app || !host) return;
    rect = plateBox();
    const dpr = Math.min(window.devicePixelRatio || 1, LITE() ? 1 : 1.5);
    const cw = Math.max(2, Math.round(host.clientWidth)), ch = Math.max(2, Math.round(host.clientHeight));
    app.renderer.resolution = dpr; app.renderer.resize(cw, ch);
    Object.assign(app.canvas.style, { width: cw + "px", height: ch + "px" });
    root.position.set(rect.x, rect.y); root.scale.set(rect.s);
  }

  // ---- soft textures made once
  function dotTex(size, stops) {
    const c = document.createElement("canvas"); c.width = c.height = size;
    const g = c.getContext("2d"), gr = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    stops.forEach(([o, col]) => gr.addColorStop(o, col)); g.fillStyle = gr; g.fillRect(0, 0, size, size);
    return PIXI.Texture.from(c);
  }
  function cloudTex() {
    const c = document.createElement("canvas"); c.width = 512; c.height = 160; const g = c.getContext("2d");
    for (let i = 0; i < 26; i++) {
      const x = 60 + Math.random() * 392, y = 60 + Math.random() * 50, r = 30 + Math.random() * 50;
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(190,205,255,.34)"); gr.addColorStop(1, "rgba(190,205,255,0)");
      g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
    }
    return PIXI.Texture.from(c);
  }
  const add = (tex, parent, o = {}) => { const s = new PIXI.Sprite(tex); s.anchor.set(.5); s.blendMode = o.blend || "add"; Object.assign(s, o.props || {}); parent.addChild(s); return s; };

  async function build() {
    cfg = await (await fetch("assets/scene/garden.json")).json();
    [W, H] = cfg.size;
    const small = Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1) < 1700 || LITE();
    const [wallTex, skyTex] = await Promise.all([PIXI.Assets.load(small ? "assets/bonus_wall_m.webp" : "assets/bonus_wall.webp"), PIXI.Assets.load("assets/scene/garden_sky.png")]);
    const C = GARDEN_CONFIG, lite = LITE(), n = k => Math.max(1, Math.round(k * (lite ? .4 : 1)));
    const soft = dotTex(128, [[0, "rgba(255,255,255,1)"], [.35, "rgba(255,255,255,.45)"], [1, "rgba(255,255,255,0)"]]);
    const star = dotTex(32, [[0, "rgba(255,255,255,1)"], [.25, "rgba(255,255,255,.8)"], [1, "rgba(255,255,255,0)"]]);

    // ---- the painting, bending in the wind
    const [GX, GY] = cfg.grid;
    mesh = new PIXI.MeshPlane({ texture: wallTex, verticesX: GX + 1, verticesY: GY + 1 });
    mesh.width = W; mesh.height = H; root.addChild(mesh);
    const buf = mesh.geometry.getBuffer("aPosition"); base = Float32Array.from(buf.data);
    const tw = wallTex.width, th = wallTex.height;
    if (!lite) parts.push({ step() {
      const d = buf.data, wv = C.wind, k = 1 + gust * (wv.gust - 1);
      for (let j = 0, i = 0; j <= GY; j++) for (let x = 0; x <= GX; x++, i++) {
        const wt = cfg.w[i]; if (!wt) continue;
        const u = x / GX, v = j / GY, front = v > .84;
        const ph = t * wv.speed * (front ? 2.1 : 1) + u * 5.2 + v * 2.3;
        const sx = (Math.sin(ph) + .45 * Math.sin(ph * 2.3 + 1.7)) * (front ? wv.grassPx : wv.px) * wt * k * tw / W;
        const sy = Math.cos(ph * .8 + u * 3) * (front ? 1.5 : wv.px * .35) * wt * k * th / H;
        d[i * 2] = base[i * 2] + sx; d[i * 2 + 1] = base[i * 2 + 1] + sy;
      }
      buf.update();
    } });

    // ---- the sky
    const sky = new PIXI.Container(); root.addChild(sky);
    const mask = new PIXI.Sprite(skyTex); mask.width = W; mask.height = H; root.addChild(mask); sky.mask = mask;
    const [mx, my, mr] = cfg.moon;
    const halo = add(soft, root, { props: { x: mx * W, y: my * H, width: mr * W * 5.5, height: mr * W * 5.5, tint: 0xbfd8ff } }); root.setChildIndex(halo, root.getChildIndex(sky));
    parts.push({ step() { const a = C.moon.haloAlpha; halo.alpha = a[0] + (a[1] - a[0]) * (.5 + .5 * Math.sin(t * 6.283 / C.moon.seconds)) + surgeT * .3; } });
    const stars = [];
    for (let i = 0; i < n(C.stars.count); i++) {
      const s = add(star, sky, { props: { x: Math.random() * W, y: Math.random() * H * .62, tint: C.stars.colours[i % C.stars.colours.length] } });
      const sz = rand(6, 20) * (Math.random() < .12 ? 1.8 : 1); s.width = s.height = sz;
      stars.push({ s, p: Math.random() * 6.28, sp: 6.283 / rand(...C.stars.twinkle), b: rand(.25, .9), sz });
    }
    parts.push({ step() { for (const o of stars) { const k = .5 + .5 * Math.sin(t * o.sp + o.p); o.s.alpha = o.b * (.25 + .75 * k * k); o.s.width = o.s.height = o.sz * (.8 + .4 * k); } } });
    const ctex = cloudTex(), clouds = [];
    for (let i = 0; i < n(C.clouds.count); i++) {
      const s = add(ctex, sky, { blend: "normal", props: { x: Math.random() * W, y: rand(.03, .4) * H, alpha: C.clouds.alpha * rand(.6, 1.2) } });
      s.scale.set(rand(1.6, 3.2)); clouds.push({ s, v: rand(...C.clouds.speed) });
    }
    parts.push({ step(dt) { for (const o of clouds) { o.s.x += o.v * dt * (1 + gust); if (o.s.x - o.s.width / 2 > W) { o.s.x = -o.s.width / 2; o.s.y = rand(.03, .4) * H; } } } });
    if (!lite) {   // a shooting star now and then
      const sh = new PIXI.Graphics(); sky.addChild(sh); let at = rand(...C.shootingStar.every), run = null;
      parts.push({ step(dt) {
        at -= dt;
        if (at <= 0 && !run) { run = { x: rand(.25, .9) * W, y: rand(.02, .2) * H, a: rand(2.5, 2.9), u: 0 }; at = rand(...C.shootingStar.every); }
        sh.clear();
        if (run) {
          run.u += dt * 1000 / C.shootingStar.ms; const u = run.u, L = 260, d = u * 700;
          const x = run.x + Math.cos(run.a) * d, y = run.y + Math.sin(run.a) * d, al = Math.sin(Math.min(1, u) * Math.PI);
          sh.moveTo(x, y).lineTo(x - Math.cos(run.a) * L, y - Math.sin(run.a) * L).stroke({ width: 5, color: 0xffffff, alpha: al * .8, cap: "round" });
          sh.circle(x, y, 6).fill({ color: 0xffffff, alpha: al });
          if (u >= 1) run = null;
        }
      } });
    }

    // ---- the cottage: firelight in the windows and door, light on the grass, chimney smoke
    const fire = [];
    for (const [x, y, w, h, kind] of cfg.lights) {
      const g = add(soft, root, { props: { x: x * W, y: y * H, width: w * W * (kind === "door" ? 3.4 : 3), height: h * H * (kind === "door" ? 2.2 : 3), tint: 0xffc35a } });
      fire.push({ g, p: Math.random() * 9, kind });
    }
    const door = cfg.lights.find(l => l[4] === "door");
    const spill = add(soft, root, { props: { x: (door[0] + .02) * W, y: (door[1] + door[3] * .62) * H, width: .26 * W, height: .1 * H, tint: 0xffb648 } });
    parts.push({ step() {
      let m = 0;
      for (const o of fire) {
        const f = .5 + .5 * (Math.sin(t * 7.1 + o.p) * .5 + Math.sin(t * 13.7 + o.p * 2) * .3 + Math.sin(t * 2.3 + o.p) * .2);
        const a = C.house.flicker[0] + (C.house.flicker[1] - C.house.flicker[0]) * f; o.g.alpha = a * .55 + surgeT * .4; m += a;
      }
      spill.alpha = C.house.spill * m / fire.length + surgeT * .25;
    } });
    const smoke = [], smokeC = new PIXI.Container(); root.addChild(smokeC); let smokeAt = 0;
    parts.push({ step(dt) {
      smokeAt -= dt;
      if (smokeAt <= 0 && smoke.length < 14) { smokeAt = C.house.smokeEvery; const s = add(soft, smokeC, { blend: "normal", props: { x: .012 * W, y: .02 * H, tint: 0xb9c2e0, alpha: 0 } }); s.width = s.height = 50; smoke.push({ s, u: 0, dx: rand(10, 40) }); }
      for (let i = smoke.length - 1; i >= 0; i--) { const o = smoke[i]; o.u += dt / 6; o.s.y -= 22 * dt; o.s.x += (o.dx + gust * 60) * dt; o.s.width = o.s.height = 50 + 150 * o.u; o.s.alpha = .22 * Math.sin(Math.min(1, o.u) * Math.PI); if (o.u >= 1) { o.s.destroy(); smoke.splice(i, 1); } }
    } });

    // ---- glowing mushrooms, their spores, the moonflowers
    const glows = [];
    for (const [x, y, w, col] of cfg.mush) { const g = add(soft, root, { props: { x: x * W, y: y * H, width: w * W * 2.4, height: w * W * 2.1, tint: hex(col) } }); glows.push({ g, p: Math.random() * 6.28, sp: 6.283 / rand(...C.mushrooms.seconds), a: C.mushrooms.alpha }); }
    for (const [x, y, w] of cfg.flowers) { const g = add(soft, root, { props: { x: x * W, y: y * H, width: w * W * 2.2, height: w * W * 2.2, tint: 0xdfeaff } }); glows.push({ g, p: Math.random() * 6.28, sp: 6.283 / C.flowers.seconds, a: C.flowers.alpha }); }
    parts.push({ step() { for (const o of glows) o.g.alpha = o.a[0] + (o.a[1] - o.a[0]) * (.5 + .5 * Math.sin(t * o.sp + o.p)) + surgeT * .35; } });
    const spores = [], sporeC = new PIXI.Container(); root.addChild(sporeC);
    for (let i = 0; i < n(C.mushrooms.spores); i++) { const m = cfg.mush[i % cfg.mush.length]; const s = add(star, sporeC, { props: { tint: hex(m[3]) } }); s.width = s.height = rand(7, 15); spores.push({ s, m, u: Math.random(), sp: rand(.08, .2), dx: rand(-30, 30), p: Math.random() * 6 }); }
    parts.push({ step(dt) { for (const o of spores) { o.u += o.sp * dt; if (o.u >= 1) { o.u = 0; o.dx = rand(-30, 30); } o.s.x = o.m[0] * W + o.dx + Math.sin(t * 1.3 + o.p) * 14 + gust * 40 * o.u; o.s.y = (o.m[1] - .02) * H - o.u * 190; o.s.alpha = .85 * Math.sin(o.u * Math.PI); } } });

    // ---- mist and dew on the lawn, fireflies everywhere
    const [lx0, ly0, lx1, ly1] = cfg.lawn, mists = [], mistC = new PIXI.Container(); root.addChild(mistC);
    for (let i = 0; i < n(C.mist.count); i++) { const s = add(ctex, mistC, { blend: "normal", props: { x: Math.random() * W, y: rand(ly0 + .04, ly1 + .08) * H, alpha: C.mist.alpha * rand(.7, 1.4), tint: 0xcfe0ff } }); s.scale.set(rand(2.2, 4), rand(.9, 1.5)); mists.push({ s, v: rand(...C.mist.speed) * (i % 2 ? 1 : -1) }); }
    parts.push({ step(dt) { for (const o of mists) { o.s.x += o.v * dt; const hw = o.s.width / 2; if (o.s.x - hw > W) o.s.x = -hw; else if (o.s.x + hw < 0) o.s.x = W + hw; } } });
    const dews = [];
    for (let i = 0; i < n(C.dew.count); i++) { const s = add(star, root, { props: { x: rand(.02, .98) * W, y: rand(.7, .99) * H, tint: 0xd8f6ff } }); s.width = s.height = rand(5, 11); dews.push({ s, p: Math.random() * 6.28, sp: rand(.5, 1.6) }); }
    parts.push({ step() { for (const o of dews) { const k = Math.max(0, Math.sin(t * o.sp + o.p)); o.s.alpha = k * k * k * .9; } } });
    const flies = [], flyC = new PIXI.Container(); root.addChild(flyC);
    for (let i = 0; i < n(C.fireflies.count); i++) {
      const glow = add(soft, flyC, { props: { tint: 0xd9ff6a } }), core = add(star, flyC, { props: { tint: 0xfbffb0 } });
      glow.width = glow.height = 46; core.width = core.height = 12;
      flies.push({ glow, core, x: Math.random() * W, y: rand(.3, .97) * H, a: Math.random() * 6.28, v: rand(...C.fireflies.speed), p: Math.random() * 6.28, bl: 6.283 / rand(...C.fireflies.blink), turn: rand(-1, 1) });
    }
    parts.push({ step(dt) { for (const o of flies) {
      o.turn += rand(-1.5, 1.5) * dt; o.turn = Math.max(-1.2, Math.min(1.2, o.turn)); o.a += o.turn * dt;
      o.x += Math.cos(o.a) * o.v * dt + gust * 12 * dt; o.y += Math.sin(o.a) * o.v * dt * .6 + Math.sin(t * 2 + o.p) * 6 * dt;
      if (o.x < -40) o.x = W + 40; else if (o.x > W + 40) o.x = -40;
      if (o.y < .28 * H) o.a = Math.abs(o.a) % 6.28 < 3.14 ? o.a : -o.a; if (o.y > .98 * H) o.a = -Math.abs(o.a);
      o.y = Math.max(.26 * H, Math.min(.99 * H, o.y));
      const k = Math.max(0, Math.sin(t * o.bl + o.p)); const al = Math.min(1, k * 1.6 + surgeT * .6);
      o.glow.position.set(o.x, o.y); o.core.position.set(o.x, o.y); o.glow.alpha = al * .5; o.core.alpha = al;
    } } });
  }

  let last = 0, raf = 0;
  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (document.hidden || parked) { last = now; return; }
    const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; t += dt;
    gustAt -= dt; if (gustAt <= 0) { gustAt = rand(...GARDEN_CONFIG.wind.gustEvery); gust = 1; }
    gust = Math.max(0, gust - dt / 2.6);
    surgeT = Math.max(0, surgeT - dt * 1000 / GARDEN_CONFIG.react.ms);
    for (const p of parts) p.step(dt, t);
    app.render();
  }
  async function start(el) {
    return;   // Squawk Rock (2026-12-20): the garden overlay is off; the beach picture (CSS --wall-img) shows on its own until the beach gets its own effects
    if (live || typeof PIXI === "undefined") return; live = true; host = el;
    try {
      app = new PIXI.Application();
      await app.init({ backgroundAlpha: 0, antialias: false, autoDensity: false, resolution: 1, width: 4, height: 4, preference: "webgl",
          // (perf, 2026-12-20) Pixi's idle GC off: it dropped any texture not drawn for a minute from the GPU and uploaded it
          // again the moment it was next needed - an effect's first frame after a quiet minute
          gcActive: false, textureGCActive: false, renderableGCActive: false });
      app.ticker.stop();
      Object.assign(app.canvas.style, { position: "absolute", left: "0", top: "0", pointerEvents: "none" });
      app.canvas.id = "scenefx"; app.canvas.setAttribute("aria-hidden", "true");
      host.appendChild(app.canvas);
      root = new PIXI.Container(); app.stage.addChild(root);
      await build(); layout();
      addEventListener("resize", layout);
      raf = requestAnimationFrame(frame);
    } catch (e) { console.warn("garden scene unavailable:", e.message); }
  }
  const surge = () => { surgeT = 1; };
  window.SceneFX = { start, layout() { if (app) layout(); }, surge, react() { surge(); }, park(on) { parked = !!on; if (app) app.canvas.style.visibility = on ? "hidden" : ""; }, abduct() {}, episode() {}, FAULTS: {}, config: GARDEN_CONFIG, get qa() { return null; } };
})();
