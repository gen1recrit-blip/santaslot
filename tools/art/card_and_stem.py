# the Moonlight Garden buy card: gold bars where the chest was (owner: "remove the chest from everything");
# the night garden's tall blue mushroom: the dark smudge on its stem painted out (owner: "fix the mushroom stem in the back")
import numpy as np, cv2, json, sys
from PIL import Image
from scipy import ndimage as ndi
A = "/home/claude/gsg2/game/frontend/assets/"; G = "/home/claude/gsg2/gold/"
def load(p): return np.asarray(Image.open(p).convert("RGB"), np.float32)
def blend(o, e, box, strong_t=30, weak_t=10, grow=5, blur=3.5, min_area=200):
    H, W = o.shape[:2]; reg = np.zeros((H, W), bool); x0, y0, x1, y1 = box; reg[y0:y1, x0:x1] = True; keep = ~reg
    for c in range(3):
        a, b = np.polyfit(e[..., c][keep][::13], o[..., c][keep][::13], 1); e[..., c] = np.clip(a * e[..., c] + b, 0, 255)
    d = cv2.GaussianBlur(np.abs(o - e).mean(2), (0, 0), 1.6); strong = (d > strong_t) & reg
    strong = ndi.binary_fill_holes(ndi.binary_closing(strong, structure=np.ones((9, 9)))); lab, cnt = ndi.label(strong); sz = ndi.sum(strong, lab, range(1, cnt + 1)); strong = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > min_area])
    weak = ((d > weak_t) & reg) | strong; lab, _ = ndi.label(weak); hit = np.unique(lab[strong]); m = np.isin(lab, hit[hit > 0])
    m = ndi.binary_fill_holes(ndi.binary_closing(m, structure=np.ones((9, 9)))); m = cv2.GaussianBlur(ndi.binary_dilation(m, iterations=grow).astype(np.float32), (0, 0), blur)
    m *= cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 3); return np.clip(o * (1 - m[..., None]) + e * m[..., None], 0, 255), m, float(np.median(d[keep]))
# ---- the card
o = load(G + "cards/in_menu_midnight.png"); H, W = o.shape[:2]; e = cv2.resize(load(G + "cards/gen2_menu_midnight.png"), (W, H), interpolation=cv2.INTER_AREA)
out, m, med = blend(o, e, (int(.52 * W), int(.52 * H), W, int(.86 * H)))
ys, xs = np.nonzero(m > .5); print("card: untouched diff %.1f, gold at x %.3f-%.3f y %.3f-%.3f" % (med, xs.min() / W, xs.max() / W, ys.min() / H, ys.max() / H))
im = Image.fromarray(out.astype(np.uint8)); im.save(G + "fix/card_midnight.png")
if "--look" not in sys.argv: im.save(A + "menu/midnight.webp", "WEBP", quality=88, method=6)
# ---- the stem, in both night pictures (they are the same painting in two lights)
X0, Y0, X1, Y1 = 2180, 480, 2560, 1050; g = cv2.resize(load(G + "fix/stem_gen.png"), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)
for n, f in (("wall", "bonus_wall"), ("midnight", "scene/plate_midnight")):
    cur = load(G + f"holes/done_{n}.png"); c = cur[Y0:Y1, X0:X1].copy(); o_out, m, med = blend(c, g.copy(), (150, 150, 380, 420), strong_t=22, weak_t=8, grow=6, blur=4, min_area=120)
    cur[Y0:Y1, X0:X1] = o_out; ys, xs = np.nonzero(m > .5); print(n, "stem: untouched diff %.1f, repainted x %d-%d y %d-%d of the plate" % (med, xs.min() + X0, xs.max() + X0, ys.min() + Y0, ys.max() + Y0))
    im = Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8)); im.save(G + f"fix/night_{n}.png")
    if "--look" not in sys.argv: im.save(A + f + ".webp", "WEBP", quality=84, method=6); im.resize((1600, 900), Image.LANCZOS).save(A + f + "_m.webp", "WEBP", quality=80, method=6)
a = Image.open(G + "fix/night_wall.png").crop((2180, 480, 2560, 1050)); b = Image.open(G + "holes/done_wall.png").crop((2180, 480, 2560, 1050)); c = Image.open(G + "fix/card_midnight.png")
sh = Image.new("RGB", (380 * 2 + 427 + 30, 640), "black"); sh.paste(b, (0, 0)); sh.paste(a, (390, 0)); sh.paste(c, (780, 0)); sh.save("/tmp/card_stem.png")
