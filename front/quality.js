// The device's quality tier (owner, 2026-11-23: "make the game work on older devices ... run very, very smoothly on the
// phone and older models. Also make it run smoothly on normal devices").
//
// Picked once at load, before anything is drawn, from what the browser tells about the device, then adapted at runtime:
// the first rounds' real frame times are watched, and a tier whose frames stay slow steps down. ?quality=low|normal|high
// pins it (QA; a pinned tier never steps). Everything reads it through window.GAME_QUALITY:
//
//   GAME_QUALITY.tier            "low" | "normal" | "high"
//   GAME_QUALITY.low / .high     booleans
//   GAME_QUALITY.boardRes        device px per css px at most for the board canvas (boardgl.js)
//   GAME_QUALITY.symBudget       MB of symbol textures the board may hold (index.html symBudgetScale); high also gets d30
//   GAME_QUALITY.fx              0..1, how many particles / sparks / shards an effect throws (1 = all of them)
//   GAME_QUALITY.on(fn)          fn(tier) whenever the tier changes (scenefx.js light mode, the board's resolution)
//   GAME_QUALITY.sample(ms)      watch the frames for ms; median over SLOW_MS steps the tier down (playRound)
//
// <html> carries q-low / q-normal / q-high, so the stylesheet can lighten itself on the low tier without any script.
//
// What each tier means: high and normal look exactly as designed (normal holds a little less in graphics memory);
// low is the same game drawn lighter - the board at no more than 1.5 device px per css px (so the smaller symbol sheets),
// a small symbol-texture budget, fewer particles, no filters / blend modes / backdrop blurs on things that move, and the
// scene's ambient extras (the hens, cloud drift, the night's extra stars) at rest.
(function () {
  "use strict";
  const TIERS = ["low", "normal", "high"];
  const SETTINGS = {
    low:    { boardRes: 1.5, symBudget: 72,  fx: .4 },
    normal: { boardRes: 2,   symBudget: 200, fx: 1 },
    high:   { boardRes: 2,   symBudget: 360, fx: 1 },   // room for the d30 sheets a big Retina board needs (index.html symWantDensity)
  };
  const SLOW_MS = 22;          // a median frame over this (under ~45 fps) through a watched stretch: one tier down
  let forced = null;
  try { const q = new URLSearchParams(location.search).get("quality"); if (TIERS.includes(q)) forced = q; } catch (e) { /* very old browser: no override */ }

  // ---- what the device says about itself
  const nav = navigator, ua = nav.userAgent || "";
  const mem = nav.deviceMemory || 0;                      // GB, Chrome / Edge / Android only (0: unknown)
  const cores = nav.hardwareConcurrency || 0;
  const dpr = window.devicePixelRatio || 1;
  const sMin = Math.min(screen.width || 0, screen.height || 0), sMax = Math.max(screen.width || 0, screen.height || 0);
  const mq = q => { try { return matchMedia(q).matches; } catch (e) { return false; } };
  const touch = mq("(pointer: coarse)") || (nav.maxTouchPoints || 0) > 0;
  const iOS = /iP(hone|od|ad)/.test(ua) || (/Macintosh/.test(ua) && (nav.maxTouchPoints || 0) > 1);   // iPadOS reports a Mac
  const android = /Android/.test(ua);
  const phone = (iOS || android || /Mobi/.test(ua) || touch) && sMin > 0 && sMin < 600;
  const tablet = !phone && (iOS || android || (touch && !mq("(pointer: fine)")));
  const iosVer = (() => { const m = /OS (\d+)_\d+(?:_\d+)? like Mac OS X/.exec(ua) || /Version\/(\d+)\.\d+.*Safari/.exec(iOS ? ua : ""); return m ? +m[1] : 0; })();

  // ---- what the GPU can do: no WebGL, or only a software one (failIfMajorPerformanceCaveat), or small textures
  let webgl = 0, maxTex = 0, software = false, gpu = "";
  try {
    const cv = document.createElement("canvas");
    const opt = { failIfMajorPerformanceCaveat: true, antialias: false, depth: false, stencil: false };
    let gl = cv.getContext("webgl2", opt);
    if (gl) webgl = 2; else { gl = cv.getContext("webgl", opt) || cv.getContext("experimental-webgl", opt); if (gl) webgl = 1; }
    if (gl) {
      maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 0;
      const dbg = gl.getExtension("WEBGL_debug_renderer_info");   // the chip's name, where the browser tells it
      if (dbg) gpu = String(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) || "");
      const lose = gl.getExtension("WEBGL_lose_context"); if (lose) lose.loseContext();   // give the probe's context straight back
    } else {
      const c2 = document.createElement("canvas");
      software = !!(c2.getContext("webgl") || c2.getContext("experimental-webgl"));   // there, but only with a caveat
    }
  } catch (e) { /* no canvas at all */ }

  // ---- the tier
  const why = [];
  function pick() {
    if (!webgl) { why.push(software ? "software WebGL" : "no WebGL"); return "low"; }
    if (maxTex && maxTex < 4096) { why.push("max texture " + maxTex); return "low"; }
    if (mem && mem <= 3) { why.push(mem + " GB"); return "low"; }
    if (cores && cores <= 2) { why.push(cores + " cores"); return "low"; }
    // an older chip by name: Apple A9-A13 (iPhone 6s-11, older iPads), Mali-4xx/T-series, Adreno 3xx-5xx, PowerVR
    if (/Apple A(9|10|11|12|13)\b|Mali-(4|T)|Adreno \(TM\) [345]\d\d|PowerVR|SwiftShader|llvmpipe/i.test(gpu)) { why.push(gpu); return "low"; }
    // iOS before 17 is an iPhone 8 - 11 / older iPad more often than not, and its Safari the one that runs out of memory
    if (iOS && iosVer && iosVer < 17) { why.push("iOS " + iosVer); return "low"; }
    if (phone) {
      // a phone draws a small board on a dense screen: the light tier looks the same there and keeps it smooth.
      // Only a phone that says it is strong (Android: 8 GB and 8 cores) gets the full one.
      if (android && mem >= 8 && cores >= 8) { why.push("strong Android phone"); return "normal"; }
      why.push(iOS ? "iPhone" : "phone"); return "low";
    }
    if (tablet) {
      if (iOS && (sMax <= 1024 || (iosVer && iosVer < 16))) { why.push("older iPad"); return "low"; }
      if (android && (mem && mem <= 4 || cores && cores <= 4)) { why.push("light Android tablet"); return "low"; }
      why.push("tablet"); return "normal";
    }
    if (mem && mem <= 4 || cores && cores <= 4) { why.push("light computer"); return "low"; }
    if ((mem >= 8 || !mem) && cores >= 8 && webgl === 2 && maxTex >= 8192) { why.push("strong computer"); return "high"; }
    why.push("computer"); return "normal";
  }
  let tier = forced || pick();
  if (forced) why.unshift("?quality=" + forced);

  const subs = [];
  function apply(t) {
    const h = document.documentElement;
    for (const x of TIERS) h.classList.toggle("q-" + x, x === t);
  }
  function set(t, reason) {
    if (!TIERS.includes(t) || t === tier) return;
    tier = t;
    if (reason) why.push(reason);
    apply(t);
    for (const fn of subs.slice()) { try { fn(t); } catch (e) { /* a listener's problem stays its own */ } }
  }
  apply(tier);

  // ---- watching the frames: the first rounds say how the device really copes
  let watching = 0;
  function sample(ms = 3200) {
    if (forced || tier === "low" || watching || document.hidden) return;
    watching = 1;
    const d = [];
    let last = 0;
    const t0 = performance.now();
    const step = t => {
      if (document.hidden) { watching = 0; return; }   // a hidden tab's frames say nothing
      if (last) d.push(t - last);
      last = t;
      if (t - t0 < ms) { requestAnimationFrame(step); return; }
      watching = 0;
      if (d.length < 20) return;
      d.sort((a, b) => a - b);
      const med = d[d.length >> 1];
      if (med > SLOW_MS) set(TIERS[TIERS.indexOf(tier) - 1], "frames " + med.toFixed(1) + " ms");
    };
    requestAnimationFrame(step);
  }

  window.GAME_QUALITY = {
    get tier() { return tier; },
    get low() { return tier === "low"; },
    get high() { return tier === "high"; },
    get boardRes() { return SETTINGS[tier].boardRes; },
    get symBudget() { return SETTINGS[tier].symBudget; },
    get fx() { return SETTINGS[tier].fx; },
    forced,
    why,
    info: { mem, cores, dpr, screen: [sMin, sMax], touch, iOS, iosVer, android, phone, tablet, webgl, maxTex, software, gpu },
    on(fn) { subs.push(fn); },
    set(t) { set(t, "set"); },
    stepDown(reason) { if (!forced && tier !== "low") set(TIERS[TIERS.indexOf(tier) - 1], reason || "stepped down"); },
    sample,
  };

  // ---- the tab or app in the background: <html class="bg"> holds every CSS animation where it is (the stylesheet),
  // the page's loops stop on document.hidden themselves, and the music and effects go quiet (index.html's audio).
  // pagehide / pageshow too: iOS Safari sends those, not always visibilitychange, when the app is switched away.
  const bg = on => document.documentElement.classList.toggle("bg", on);
  document.addEventListener("visibilitychange", () => bg(document.hidden));
  addEventListener("pagehide", () => bg(true));
  addEventListener("pageshow", () => bg(document.hidden));

  // ---- :has() is Safari 15.4+ / Chrome 105+: where it is missing (iOS 15.0-15.3, older Chrome), the one layout that
  // leans on it - the side rail growing round the free spins counter - is told by a class the rail carries instead
  let hasSel = true;
  try { hasSel = CSS.supports("selector(:has(*))"); } catch (e) { hasSel = false; }
  if (!hasSel) {
    document.documentElement.classList.add("no-has");
    addEventListener("DOMContentLoaded", () => {
      const card = document.getElementById("fsCard"), rail = card && card.closest(".rail");
      if (!card || !rail || typeof MutationObserver !== "function") return;
      const sync = () => rail.classList.toggle("fson", card.classList.contains("on") && !card.classList.contains("fill"));
      new MutationObserver(sync).observe(card, { attributes: true, attributeFilter: ["class"] });
      sync();
    });
  }

  // ---- WebP only (owner, 2026-11-23): a browser that cannot show it is told so, kindly, instead of a broken screen
  const probe = new Image();
  probe.onerror = () => {
    const show = () => {
      const d = document.createElement("div");
      d.setAttribute("role", "alert");
      d.style.cssText = "position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;padding:24px;" +
        "background:#1a1008;color:#fff;font:600 18px/1.4 system-ui,sans-serif;text-align:center";
      d.textContent = "This browser can't show the game's pictures. Please update it, or open the game in a current Chrome, Safari, Firefox or Edge.";
      document.body.appendChild(d);
    };
    if (document.body) show(); else addEventListener("DOMContentLoaded", show);
  };
  probe.src = "data:image/webp;base64,UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA";   // 1x1 lossy WebP
})();
