import sys, json
from playwright.sync_api import sync_playwright
out, clip, sym, frames = sys.argv[1], sys.argv[2], sys.argv[3], [float(v) for v in sys.argv[4].split(',')]
extra = sys.argv[5] if len(sys.argv) > 5 else ''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1300, "height": 950})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(f"http://127.0.0.1:8377/_fxtest.html?clip={clip}&sym={sym}{extra}"); pg.wait_for_function("document.title==='ready'"); pg.wait_for_timeout(600)
    # step the clip by hand: the player draws frame f from its own clock, so run it at a known slow rate between shots
    prev = 0
    for i, f in enumerate(frames):
        # advance (f - prev) frames: rate 1 for (f-prev)/30 s is too fast to stop on; use rate .25 and wait
        pg.evaluate("window.__rate=0.5"); pg.wait_for_timeout(int((f - prev) / 30 / 0.5 * 1000)); pg.evaluate("window.__rate=0.0001")
        pg.wait_for_timeout(60); pg.screenshot(path=f"{out}_{i:02d}.jpg", type="jpeg", quality=82); prev = f
    b.close(); print(clip, 'errors', errs[:5])
