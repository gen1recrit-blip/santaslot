#!/usr/bin/env python3
"""Play every mode, bonus and special symbol of the local Squawk Rock build in one currency and report script errors.
  python3 matrix.py <out dir> <USD|XSC|XGC> [w h mobile]"""
import sys, json, time, os, urllib.request
from playwright.sync_api import sync_playwright
out, cur = sys.argv[1], sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 1600; H = int(sys.argv[4]) if len(sys.argv) > 4 else 900; mobile = len(sys.argv) > 5
os.makedirs(out, exist_ok=True)
base = "http://127.0.0.1:8377"; social = cur in ("XSC", "XGC")
url = f"{base}/index.html?sessionID=t-{cur}-{int(time.time()*1000)}&rgs_url={base}&lang=en&currency={cur}&device={'mobile' if mobile else 'desktop'}&social={'true' if social else 'false'}&quality={'normal' if mobile else 'high'}"
errs = []; log = []
def force(mode, want): urllib.request.urlopen(f"{base}/_force?mode={mode}&want={want}").read()
def played(): return json.loads(urllib.request.urlopen(f"{base}/_log").read())
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--autoplay-policy=no-user-gesture-required", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--mute-audio", "--no-sandbox"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:260]}") if m.type == "error" or (m.type == "warning" and "GL Driver" not in m.text) else None)
    pg.on("pageerror", lambda e: errs.append(f"PAGEERROR: {str(e)[:400]}"))
    pg.on("response", lambda r: errs.append(f"HTTP{r.status}: {r.url[-80:]}") if r.status >= 400 and "favicon" not in r.url else None)

    pg.add_init_script("""(() => {
      const S = window.__txt = new Set(); const ATTR = ['aria-label','title','alt','placeholder','value','data-label'];
      const add = t => { if (!t) return; t = String(t).replace(/\\s+/g,' ').trim(); if (t && /[A-Za-z$]/.test(t) && S.size < 60000) S.add(t.replace(/[0-9][0-9,.]*/g,'#')); };
      const walk = n => { if (!n) return; if (n.nodeType === 3) add(n.textContent); else if (n.nodeType === 1 && !['SCRIPT','STYLE'].includes(n.tagName)) { for (const a of ATTR) if (n.hasAttribute && n.hasAttribute(a)) add(n.getAttribute(a)); for (const c of n.childNodes) walk(c); } };
      const start = () => { walk(document.documentElement); new MutationObserver(ms => { for (const m of ms) { if (m.type === 'characterData') add(m.target.textContent); else if (m.type === 'attributes') add(m.target.getAttribute(m.attributeName)); else for (const n of m.addedNodes) walk(n); } }).observe(document.documentElement, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTR }); };
      if (document.documentElement) start(); else addEventListener('DOMContentLoaded', start);
      addEventListener('DOMContentLoaded', () => walk(document.documentElement));
    })()""")
    pg.goto(url, wait_until="load"); pg.wait_for_timeout(7000)
    shot = lambda n: pg.screenshot(path=f"{out}/{n}.jpg", type="jpeg", quality=80)
    shot("00_load")
    if mobile: pg.mouse.click(W // 2, H // 2)
    else: pg.keyboard.press("Space")
    pg.wait_for_timeout(5000); shot("01_board")
    idle = lambda: pg.evaluate("(() => { try { return !state.playing && !state.bonus && !document.querySelector('.totalwin.up'); } catch (e) { return false; } })()")
    def wait_idle(maxs, skip=False, tag=""):
        t0 = time.time(); n = 0
        pg.wait_for_timeout(1200)
        while time.time() - t0 < maxs:
            if idle(): pg.wait_for_timeout(700); 
            if idle(): return round(time.time() - t0, 1)
            n += 1
            if skip and n % 3 == 0:
                # click on the board: a tap skips what is playing and closes a bonus's banners (never starts a spin)
                try: pg.mouse.click(W // 2, int(H * .42))
                except Exception: pass
            pg.wait_for_timeout(500)
        errs.append(f"TIMEOUT waiting for idle after {tag}"); return None
    def spin(mode, want, tag, skip=False, maxs=200, mid=None):
        if not idle(): wait_idle(120, True, tag + " (before)")
        n0 = len(played()); force(mode, want)
        if mobile: pg.click("#spinBtn", force=True)
        else: pg.keyboard.press("Space")
        if mid: pg.wait_for_timeout(mid); shot(tag + "_mid")
        t = wait_idle(maxs, skip, tag); shot(tag); pl = played(); log.append((tag, t, pl[-1] if len(pl) > n0 else "NOT PLAYED"))
    # the special symbols, in full (nothing skipped)
    spin("base", "zippo", "10_cannon", mid=2500)
    spin("base", "pump/regular", "11_lava", mid=2500)
    spin("base", "scratch", "12_crab", mid=2500)
    spin("base", "gold", "13_goldcrab", mid=2500)
    spin("base", "pump/plus", "14_lava_plus")
    spin("base", "zero", "15_nowin")
    # turbo for the long bonuses
    try: pg.click("#rapidBtn", force=True, timeout=3000)
    except Exception as e: errs.append("rapid: " + str(e)[:120])
    def menu(mode, tag, want, spins_after=0):
        force(mode, want)
        pg.click("#bonusBtn", force=True); pg.wait_for_timeout(1600)
        if tag.endswith("fillup") or tag.endswith("chance"): shot(tag + "_menu")
        sel = f'#bonusWrap .bc[data-mode="{mode}"] .bcbtn'
        pg.click(sel, force=True); pg.wait_for_timeout(900)
        try:
            if pg.evaluate("!!document.querySelector('#bonusWrap.open, #bonusWrap.on, #bonusWrap[aria-hidden=\"false\"]')") or pg.evaluate("(()=>{const w=document.getElementById('bonusWrap');return !!w && getComputedStyle(w).display!=='none' && getComputedStyle(w).visibility!=='hidden' && +getComputedStyle(w).opacity>.5})()"):
                pg.click(sel, force=True, timeout=1500); pg.wait_for_timeout(700)      # CONFIRM?
        except Exception: pass
    for mode, tag, want in (("fillup", "20_fillup", "fillUpLand"), ("premium", "21_premium", "freeSpinTrigger"), ("midnight", "22_midnight", "freeSpinTrigger")):
        menu(mode, tag, want); pg.wait_for_timeout(6000); shot(tag + "_start"); pg.wait_for_timeout(9000); shot(tag + "_mid")
        t = wait_idle(240, True, tag); shot(tag); log.append((tag, t, played()[-1]))
    # the two switch-on modes
    for mode, tag, want in (("nitro", "30_nitro", "zippo"), ("chance", "31_chance", "zippo")):
        menu(mode, tag, want); pg.wait_for_timeout(1500)
        try: pg.keyboard.press("Escape")
        except Exception: pass
        pg.wait_for_timeout(800); shot(tag + "_on")
        force(mode, want)
        if mobile: pg.click("#spinBtn", force=True)
        else: pg.keyboard.press("Space")
        pg.wait_for_timeout(3000); shot(tag + "_mid"); t = wait_idle(120, True, tag); shot(tag); log.append((tag, t, played()[-1]))
        menu(mode, tag + "_off", want); pg.wait_for_timeout(800)   # switch it off again
        try: pg.keyboard.press("Escape")
        except Exception: pass
        pg.wait_for_timeout(800)
    info = pg.evaluate("(() => ({ bal: document.querySelector('.hud') ? document.querySelector('.hud').innerText.replace(/\\s+/g,' ').slice(0,160) : '', amb: (typeof Ambience !== 'undefined') ? Ambience.now : null, q: document.documentElement.className, sx: document.documentElement.scrollWidth > innerWidth + 1, sy: document.documentElement.scrollHeight > innerHeight + 1 }))()")

    # the other panels: info page, auto play, sound
    for sel, tag in (("#menuBtn", "90_info"), ("#autoBtn", "91_auto"), ("#audioBtn", "92_audio")):
        try:
            pg.click(sel, force=True, timeout=3000); pg.wait_for_timeout(1800); shot(tag)
            pg.evaluate("(() => { const S = window.__txt; document.querySelectorAll('*').forEach(n => { for (const c of n.childNodes) if (c.nodeType === 3) { const t = c.textContent.replace(/\\s+/g,' ').trim(); if (t && /[A-Za-z$]/.test(t)) S.add(t.replace(/[0-9][0-9,.]*/g,'#')); } }); })()")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(800)
        except Exception as e: errs.append(tag + ": " + str(e)[:120])
    json.dump(pg.evaluate("[...window.__txt]"), open(f"{out}/texts.json", "w"), indent=0)
    shot("99_end"); b.close()
print("CUR", cur, W, H, "mobile" if mobile else "desktop"); print("INFO", json.dumps(info))
for l in log: print("  ", l)
print("ERRORS", len(errs))
for e in errs[:30]: print("   ", e)
