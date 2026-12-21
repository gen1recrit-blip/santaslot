#!/usr/bin/env python3
"""Drive the local Squawk Rock build in headless Chrome and take pictures.
  python3 drive.py <out dir> <json plan>
plan: {"w":1600,"h":900,"cur":"USD","social":false,"device":"desktop","steps":[...]}
steps: ["wait", ms] | ["shot", name] | ["key", "Space"] | ["click", selector] | ["force", mode, want]
       | ["js", code] | ["burst", name, count, gap_ms] | ["waitidle", max_ms]
"""
import json, sys, time, os, urllib.request
from playwright.sync_api import sync_playwright

out, plan = sys.argv[1], json.loads(sys.argv[2])
os.makedirs(out, exist_ok=True)
PORT = plan.get("port", 8377)
base = f"http://127.0.0.1:{PORT}"
cur = plan.get("cur", "USD")
sid = f"t-{cur}-{int(time.time()*1000)}"
url = (f"{base}/index.html?sessionID={sid}&rgs_url={base}&lang={plan.get('lang','en')}&currency={cur}"
       f"&device={plan.get('device','desktop')}&social={'true' if plan.get('social') else 'false'}" + plan.get("extra", ""))
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--autoplay-policy=no-user-gesture-required", "--use-gl=angle", "--use-angle=swiftshader",
                                "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--mute-audio", "--no-sandbox"])
    ctx = b.new_context(viewport={"width": plan.get("w", 1600), "height": plan.get("h", 900)},
                        device_scale_factor=plan.get("dpr", 1), is_mobile=bool(plan.get("mobile")), has_touch=bool(plan.get("mobile")))
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append(f"{m.type}: {m.text[:300]}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errors.append(f"PAGEERROR: {str(e)[:400]}"))
    pg.on("requestfailed", lambda r: errors.append(f"REQFAIL: {r.url[-90:]} {r.failure}") if "/_" not in r.url else None)
    pg.on("response", lambda r: errors.append(f"HTTP{r.status}: {r.url[-90:]}") if r.status >= 400 else None)
    pg.goto(url, wait_until="load")
    for st in plan["steps"]:
        k = st[0]
        try:
            if k == "wait": pg.wait_for_timeout(st[1])
            elif k == "shot": pg.screenshot(path=f"{out}/{st[1]}.jpg", type="jpeg", quality=82)
            elif k == "key": pg.keyboard.press(st[1])
            elif k == "click": pg.click(st[1], timeout=4000, force=True)
            elif k == "tap": pg.mouse.click(st[1], st[2])
            elif k == "force": urllib.request.urlopen(f"{base}/_force?mode={st[1]}&" + (f"id={st[2]}" if isinstance(st[2], int) else f"want={st[2]}")).read()
            elif k == "js": print("JS>", json.dumps(pg.evaluate(st[1]))[:1500])
            elif k == "burst":
                for i in range(st[2]):
                    pg.screenshot(path=f"{out}/{st[1]}_{i:02d}.jpg", type="jpeg", quality=80)
                    pg.wait_for_timeout(st[3])
            elif k == "fxburst":      # ["fxburst", name, count, gap_ms, max_wait_ms, selector?]
                sel = st[5] if len(st) > 5 else ".symfx"; t0 = time.time(); seen = False
                while time.time() - t0 < st[4] / 1000:
                    if pg.evaluate(f"!!document.querySelector({json.dumps(sel)})"): seen = True; break
                    pg.wait_for_timeout(40)
                print("FX", st[1], "seen" if seen else "NOT SEEN", round(time.time() - t0, 2))
                if seen:
                    for i in range(st[2]):
                        pg.screenshot(path=f"{out}/{st[1]}_{i:02d}.jpg", type="jpeg", quality=80)
                        pg.wait_for_timeout(st[3])
            elif k == "waitidle":
                t0 = time.time()
                while time.time() - t0 < st[1] / 1000:
                    if pg.evaluate("(() => { try { return !!(window.__idle ? window.__idle() : false); } catch (e) { return false; } })()"): break
                    pg.wait_for_timeout(250)
        except Exception as e:
            errors.append(f"STEP {st}: {str(e)[:200]}")
    b.close()
print("ERRORS", len(errors))
for e in errors[:40]: print("  ", e)
