# (owner, 2026-12-03) "only keep the two on the left" + (the warm brown version) "i like this color better"
# both night pictures = the original painting + the two left holes of the warm-brown repaint (blend_midnight_al.png), each
# lifted off as its own patch (the hole, its soil, its grass - not the mushrooms the repaint redrew beside them) and set
# down where it shows in the real game: the board's left edge stands at 21% of the picture, the buttons under it (qa/wallmap.py)
import numpy as np, cv2, json, sys
from PIL import Image
from scipy import ndimage as ndi
A = "/home/claude/gsg2/game/frontend/assets/"
W, H = 2560, 1440
xx = (np.arange(W) / W)[None, :]; yy = (np.arange(H) / H)[:, None]
def mush(img):   # the glowing mushrooms on the left (saturated blue and purple), whole
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    m = (((b - g > 22) & (b > 80)) | ((r - g > 25) & (b - g > 45))).astype(np.uint8); m[:, int(.2 * W):] = 0; m[: int(.45 * H)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((23, 23), np.uint8)); m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n + 1)); return np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 2500])
o = np.asarray(Image.open("/home/claude/gsg2/gold/bg/in_midnight.png").convert("RGB"), np.float32); ow = np.asarray(Image.open("/home/claude/gsg2/gold/bg/in_wall.png").convert("RGB"), np.float32)
e = np.asarray(Image.open("blend_midnight_al.png").convert("RGB"), np.float32)
# --- what the repaint changed round each hole
AREA = [((xx - .205) / .095) ** 2 + ((yy - .637) / .078) ** 2 < 1,                                              # the small hole under the door, its tufts
        (((xx - .222) / .125) ** 2 + ((yy - .880) / .125) ** 2 < 1) | ((xx > .27) & (xx < .365) & (yy > .83))]   # the big one, the tall blades behind and beside it
region = AREA[0] | AREA[1]
keep = ~region & (xx < .55) & (xx > .02)
for c in range(3):
    a, b = np.polyfit(e[..., c][keep][::211], o[..., c][keep][::211], 1); e[..., c] = np.clip(a * e[..., c] + b, 0, 255)
d = cv2.GaussianBlur(np.abs(o - e).mean(2), (0, 0), 3); med = float(np.median(d[keep]))
src_mush = cv2.dilate(mush(e).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
strong = (d > max(30, med * 4)) & region & ~src_mush; strong = ndi.binary_closing(strong, structure=np.ones((25, 25))); strong = ndi.binary_fill_holes(strong)
lab, cnt = ndi.label(strong); sizes = ndi.sum(strong, lab, range(1, cnt + 1)); strong = np.isin(lab, [i + 1 for i, v in enumerate(sizes) if v > 3000])
weak = (((d > max(11, med * 1.8)) & region) | strong) & ~src_mush; lab, _ = ndi.label(weak); hit = np.unique(lab[strong]); m0 = np.isin(lab, hit[hit > 0])
m0 = ndi.binary_closing(m0, structure=np.ones((21, 21))); m0 = ndi.binary_fill_holes(m0) & ~src_mush
def soft(mask, grow, blur): return cv2.GaussianBlur(ndi.binary_dilation(mask, iterations=grow).astype(np.float32), (0, 0), blur)
# --- (centre as painted) -> (centre in the game), scale
PATCH = [(soft(m0 & AREA[0], 5, 4) * cv2.GaussianBlur(AREA[0].astype(np.float32), (0, 0), 6), (.205, .640), (.163, .644), .80),    # the small one: left, clear of the board
         (soft(m0 & AREA[1], 10, 8) * cv2.GaussianBlur(AREA[1].astype(np.float32), (0, 0), 10), (.211, .889), (.232, .872), 1.22)]  # the big one: a little bigger, its mouth between BUY BONUS and the bar
# the mushrooms stand nearer than the holes: they stay in front
front = np.clip(cv2.GaussianBlur(cv2.dilate((mush(o) | mush(ow)).astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.6), 0, 1)
ring = (cv2.dilate(m0.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0) & ~ndi.binary_dilation(m0, iterations=14) & ~src_mush
ew = e.copy()
for c in range(3):
    a_, b_ = np.polyfit(o[..., c][ring][::17], ow[..., c][ring][::17], 1); ew[..., c] = np.clip(a_ * ew[..., c] + b_, 0, 255)
outm, outw, m = o.copy(), ow.copy(), np.zeros((H, W), np.float32)
for (pm, (cx, cy), (nx, ny), k) in PATCH:
    M = np.array([[k, 0, nx * W - k * cx * W], [0, k, ny * H - k * cy * H]], np.float32)
    wm = np.clip(cv2.warpAffine(pm.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR), 0, 1) * (1 - front)
    for src, name in ((e, "m"), (ew, "w")):
        we = np.clip(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 0, 255)
        if name == "m": outm = outm * (1 - wm[..., None]) + we * wm[..., None]
        else: outw = outw * (1 - wm[..., None]) + we * wm[..., None]
    m = np.maximum(m, wm)
outm = np.clip(outm, 0, 255); outw = np.clip(outw, 0, 255)
for out, n, f in ((outw, "wall", "bonus_wall"), (outm, "midnight", "scene/plate_midnight")):
    im = Image.fromarray(out.astype(np.uint8)); im.save(f"done_{n}.png"); Image.fromarray((m * 255).astype(np.uint8)).save(f"done_{n}_mask.png")
    if "--look" not in sys.argv: im.save(A + f + ".webp", "WEBP", quality=84, method=6); im.resize((1600, 900), Image.LANCZOS).save(A + f + "_m.webp", "WEBP", quality=80, method=6)
print("untouched diff %.1f, painted area %.1f%%, right half touched: %s" % (med, (m > .5).mean() * 100, bool((m[:, W // 2:] > .01).any())))
# the wind does not bend the lawn under the holes
g0 = json.load(open("/home/claude/gsg2/gold/bg/before/garden.json")); gw, gh = g0["grid"]; w = np.array(g0["w"], np.float32).reshape(gh + 1, gw + 1)
cov = cv2.resize(m.astype(np.float32), (gw + 1, gh + 1), interpolation=cv2.INTER_AREA); cov = np.clip(cv2.dilate(cov, np.ones((3, 3), np.float32)) * 2.4, 0, 1); cov = np.clip(cv2.GaussianBlur(cov, (0, 0), .7) * 1.5, 0, 1)
g0["w"] = [round(float(v), 2) for v in (w * (1 - cov)).ravel()]
if "--look" not in sys.argv: json.dump(g0, open(A + "scene/garden.json", "w"), separators=(",", ":"))
# where the holes and their gold are (for the twinkles)
lab, n = ndi.label(m > .5)
for i, sl in enumerate(ndi.find_objects(lab)):
    if (sl[1].stop - sl[1].start) < 80: continue
    sub = outw[sl]; r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]; gold = (r > 185) & (g > 135) & (b < 130) & (r - b > 80) & (lab[sl] == i + 1)
    ys, xs = np.nonzero(gold)
    print("hole box x %.3f-%.3f y %.3f-%.3f" % (sl[1].start / W, sl[1].stop / W, sl[0].start / H, sl[0].stop / H), "| gold px", len(xs), ("| gold centre %.3f %.3f half %.3f %.3f" % ((sl[1].start + xs.mean()) / W, (sl[0].start + ys.mean()) / H, (np.percentile(xs, 97) - np.percentile(xs, 3)) / 2 / W, (np.percentile(ys, 97) - np.percentile(ys, 3)) / 2 / H)) if len(xs) > 20 else "")
a = Image.fromarray(outw.astype(np.uint8)); b = Image.fromarray(outm.astype(np.uint8))
sh = Image.new("RGB", (1280 * 2 + 10, 720), "black"); sh.paste(a.resize((1280, 720)), (0, 0)); sh.paste(b.resize((1280, 720)), (1290, 0)); sh.resize((1930, 540)).save("/tmp/two_done.png")
a.crop((100, 760, 1300, 1440)).save("/tmp/two_zoom.png"); b.crop((100, 760, 1300, 1440)).save("/tmp/two_zoom_m.png")
v = ow.copy(); fm = front > .5; v[fm] = v[fm] * .45 + np.array([255, 0, 80]) * .55; Image.fromarray(v.astype(np.uint8)).crop((0, 700, 800, 1440)).resize((600, 555)).save("/tmp/front.png")
a.crop((200, 800, 700, 1060)).resize((1500, 780), Image.LANCZOS).save("/tmp/seam.png")
