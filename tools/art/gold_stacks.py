# (owner, 2026-12-03) "in the screens with the chest the gold looked bad can you fix it and give it a better place" /
# (a screenshot of the stack behind BUY BONUS and the menu button) "fix both of these" / "the gold bars on the left need to
# look better". The big stacks were cut by the window's edge, the BUY BONUS button, the menu button and the board; the
# little piles in the middle peeked out from under the board's bottom edge. Now:
#  - left: ONE small stack, freshly painted at its size (left_*_gen.png), set where nothing covers it at 16:10 or 16:9:
#    above y = .80, between x = .09 and x = .205. Sunset: the ground there is all fence, so it sits on a tree stump.
#  - middle: the two little piles keep to where a computer hides them whole (behind the board, or behind the bar) and a
#    phone shows them whole (between its board and its bar, or either side of its BUY BONUS).
import numpy as np, cv2, sys, json
from PIL import Image
from scipy import ndimage as ndi
A = "/home/claude/gsg2/game/frontend/assets/"; G = "/home/claude/gsg2/gold/"
W, H = 2560, 1440
CX0, CY0, CW, CH = 0, 720, 960, 720                       # the crop the left repaint was made on
def load(p): return np.asarray(Image.open(p).convert("RGB"), np.float32)
def aligned_gen(n):
    g = load(f"left_{n}_gen.png"); k = CW / g.shape[1]; gh = g.shape[0] * k
    M = np.array([[k, 0, 0], [0, k, (CH - gh) / 2]], np.float32)
    return np.clip(cv2.warpAffine(g, M, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 0, 255)
def gold_px(img): r, g, b = img[..., 0], img[..., 1], img[..., 2]; return (r > 190) & (g > 130) & (b < 125) & (r - b > 85)
def lift(img, bg, box):
    """what `img` shows that `bg` does not, inside box (x0, y0, x1, y1 px): the stack of bars, the coins beside it and its
    shadow -> soft alpha. Only what lies round the biggest piece of gold counts (a repaint may have touched more)."""
    x0, y0, x1, y1 = box; d = cv2.GaussianBlur(np.abs(img - bg).mean(2), (0, 0), 2); reg = np.zeros(d.shape, bool); reg[y0:y1, x0:x1] = True
    g0 = ndi.binary_closing(gold_px(img) & (d > 25) & reg, structure=np.ones((7, 7))); lab, cnt = ndi.label(g0); sz = ndi.sum(g0, lab, range(1, cnt + 1)); main = int(np.argmax(sz)) + 1
    sl = ndi.find_objects(lab)[main - 1]; mx0, mx1, my0, my1 = sl[1].start, sl[1].stop, sl[0].start, sl[0].stop; mw, mh = mx1 - mx0, my1 - my0
    near = np.zeros(d.shape, bool); near[max(0, my0 - int(.25 * mh)): my1 + int(.45 * mh), max(0, mx0 - int(.45 * mw)): mx1 + int(.45 * mw)] = True
    gold = g0 & near; keep = [i + 1 for i, v in enumerate(sz) if v > 60]; gold &= np.isin(lab, keep); ys, xs = np.nonzero(gold)
    lim = np.zeros(d.shape, bool); lim[max(0, ys.min() - 26): ys.max() + 30, max(0, xs.min() - 30): xs.max() + 30] = True
    weak = ((d > 9) & lim) | gold; lab2, _ = ndi.label(weak); hit = np.unique(lab2[gold]); m = np.isin(lab2, hit[hit > 0])
    m = ndi.binary_fill_holes(ndi.binary_closing(m, structure=np.ones((9, 9)))) & lim
    alpha = cv2.GaussianBlur(ndi.binary_dilation(m, iterations=3).astype(np.float32), (0, 0), 2.2) * cv2.GaussianBlur(lim.astype(np.float32), (0, 0), 5)
    return alpha, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
def paste(out, img, alpha, anchor, target, k):
    M = np.array([[k, 0, target[0] - k * anchor[0]], [0, k, target[1] - k * anchor[1]]], np.float32); h, w = out.shape[:2]
    fl = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
    wi = np.clip(cv2.warpAffine(img, M, (w, h), flags=fl, borderMode=cv2.BORDER_REPLICATE), 0, 255); wa = np.clip(cv2.warpAffine(alpha, M, (w, h), flags=cv2.INTER_LINEAR), 0, 1)[..., None]
    return out * (1 - wa) + wi * wa, wa[..., 0]
PLAN = {   # middle piles: (old centre) -> (new base-centre x, base y, width);   left: base-centre x, base y, width
    "zombie": {"mid": [((.438, .718), (.438, .745, .075)), ((.572, .736), (.572, .745, .075))], "left": (.150, .800, .112)},
    "fillup": {"mid": [((.430, .748), (.430, .745, .072)), ((.566, .772), (.566, .745, .072))], "left": None},
    # Full Bloom: its lawn only begins at y = .85, right where BUY BONUS does; the stack stands at the foot of the house wall,
    # left of the door, narrow enough to clear the 16:9 menu button (x < .17). It is the Garden Party's freshly painted
    # stack (the same bars, lifted without their lawn shadow) - Full Bloom's own repaint redrew half the house with it.
    # (no middle piles here: Full Bloom's lawn lies wholly under the bar, which is see-through - they showed through it)
    "nitro":  {"mid": [], "left": (.131, .853, .078)},
}
spots = {}; STACK = None
for n, plan in PLAN.items():
    o = load(G + f"bg/in_{n}.png"); cur = load(G + f"bg/done/{n}_nochest.png"); gen = aligned_gen(n); sp = []
    if n == "fillup":
        # the sunset's left corner: the fence painted whole again (fence_clean.png: the big stack and the first stump gone),
        # then the stump with its gold (stump_sprite.png, painted alone on magenta) set down by measure: the gold between
        # x = .09 and x = .205 and above y = .80, so neither a 16:10 window's edge, the board, BUY BONUS nor the menu button
        # touches it; the stump's foot goes down behind BUY BONUS
        fc = load("fence_clean.png"); kf = CW / fc.shape[1]; Mf = np.array([[kf, 0, 0], [0, kf, (CH - fc.shape[0] * kf) / 2]], np.float32)
        gen = np.clip(cv2.warpAffine(fc, Mf, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 0, 255)
        out = cur.copy(); c = cur[CY0:CY0 + CH, CX0:CX0 + CW]; d = cv2.GaussianBlur(np.abs(c - gen).mean(2), (0, 0), 3)
        strong = d > 30; strong[:, 700:] = False; strong = ndi.binary_fill_holes(ndi.binary_closing(strong, structure=np.ones((25, 25))))
        lab, cnt = ndi.label(strong); sz = ndi.sum(strong, lab, range(1, cnt + 1)); strong = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 2500])
        weak = (d > 10) | strong; weak[:, 760:] = False; lab, _ = ndi.label(weak); hit = np.unique(lab[strong]); m = np.isin(lab, hit[hit > 0])
        m = ndi.binary_fill_holes(ndi.binary_closing(m, structure=np.ones((21, 21)))); a = cv2.GaussianBlur(ndi.binary_dilation(m, iterations=10).astype(np.float32), (0, 0), 7)
        a *= np.clip((760 - np.arange(CW))[None, :] / 40, 0, 1) * np.clip((np.arange(CH))[:, None] / 30, 0, 1)
        for ch in range(3):   # the repaint's colours brought to the plate's, from what did not change
            kp = (d < 6) & (a < .02); pa, pb = np.polyfit(gen[..., ch][kp][::31], c[..., ch][kp][::31], 1); gen[..., ch] = np.clip(pa * gen[..., ch] + pb, 0, 255)
        out[CY0:CY0 + CH, CX0:CX0 + CW] = c * (1 - a[..., None]) + gen * a[..., None]
        sp = load("stump_sprite.png"); r_, g_, b_ = sp[..., 0], sp[..., 1], sp[..., 2]
        key = np.clip((np.minimum(r_, b_) - g_ - 40) / 110, 0, 1) * np.clip((r_ - 150) / 60, 0, 1) * np.clip((b_ - 150) / 60, 0, 1)     # how magenta a pixel is
        al = 1 - key; al = cv2.erode(al, np.ones((3, 3), np.uint8)); al = cv2.GaussianBlur(al, (0, 0), 1.2); al[al < .04] = 0
        solid = cv2.erode((al > .98).astype(np.uint8), np.ones((9, 9), np.uint8)); inp = cv2.inpaint(np.clip(sp, 0, 255).astype(np.uint8), ((al > .02) & (solid == 0)).astype(np.uint8) * 0, 3, cv2.INPAINT_TELEA)
        spill = np.clip(np.minimum(r_, b_) - g_, 0, 255) * (al < .98) * (al > 0); sp[..., 0] -= spill * .8; sp[..., 2] -= spill * .8; sp = np.clip(sp, 0, 255)   # the magenta fringe taken off the edge
        hsv = cv2.cvtColor(np.clip(sp, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV); gp = (hsv[..., 0] >= 18) & (hsv[..., 0] <= 34) & (hsv[..., 1] > 110) & (hsv[..., 2] > 175) & (al > .9)   # yellow gold, not the orange-brown wood
        gp[:, : int(.2 * sp.shape[1])] = False; gp[:, int(.83 * sp.shape[1]):] = False; gp[int(.52 * sp.shape[0]):] = False
        gp = ndi.binary_opening(gp, structure=np.ones((9, 9))); ys, xs = np.nonzero(gp); gx0, gx1, gy1 = xs.min(), xs.max(), ys.max(); sy1 = np.nonzero(al.max(1) > .5)[0].max()
        print("   gold in the cut-out: x %d-%d, down to y %d of %dx%d; the stump's foot at y %d" % (gx0, gx1, gy1, sp.shape[1], sp.shape[0], sy1))
        k = (.113 * W) / (gx1 - gx0); ox = .091 * W - gx0 * k; oy = .797 * H - gy1 * k
        shd = np.zeros((H, W), np.float32); cv2.ellipse(shd, (int(ox + sp.shape[1] * k / 2), int(oy + sy1 * k - 10)), (int(sp.shape[1] * k * .40), 22), 0, 0, 360, 1, -1); out = out * (1 - .35 * cv2.GaussianBlur(shd, (0, 0), 12)[..., None])
        M = np.array([[k, 0, ox], [0, k, oy]], np.float32); wi = np.clip(cv2.warpAffine(sp, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 0, 255); wa = np.clip(cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_AREA), 0, 1)[..., None]
        out = out * (1 - wa) + wi * wa
        gy, gx = np.nonzero(cv2.warpAffine(gp.astype(np.float32), M, (W, H)) > .5)
        print(n, "stump set down at scale %.3f: gold x %.3f-%.3f  y %.3f-%.3f; stump x %.3f-%.3f, foot at y %.3f" % (k, gx.min() / W, gx.max() / W, gy.min() / H, gy.max() / H, (ox + np.nonzero(al.max(0) > .5)[0].min() * k) / W, (ox + np.nonzero(al.max(0) > .5)[0].max() * k) / W, (oy + sy1 * k) / H))
        sp_ = [round((gx.min() + gx.max()) / 2 / W, 3), round((gy.min() + gy.max()) / 2 / H, 3), round((gx.max() - gx.min()) / 2 / W, 3), round((gy.max() - gy.min()) / 2 / H, 3)]; sp = [sp_]
        base = out.copy()
        for (ocx, ocy), _ in plan["mid"]:   # the old middle piles go (the original lawn comes back) before they are set down again
            x0, y0, x1, y1 = int((ocx - .09) * W), int((ocy - .11) * H), int((ocx + .09) * W), int((ocy + .11) * H); fe = np.zeros((H, W), np.float32); fe[y0:y1, x0:x1] = 1; fe = cv2.GaussianBlur(fe, (0, 0), 12)[..., None]
            out = out * (1 - fe) + o * fe
    else:
        out = o.copy(); base = None
        tx, ty, tw = plan["left"]
        if n == "zombie":
            gfull = o.copy(); gfull[CY0:CY0 + CH, CX0:CX0 + CW] = gen
            alpha, bb = lift(gfull, o, (CX0 + 40, CY0 + 60, CX0 + 760, CY0 + CH - 10)); STACK = (gfull, alpha, bb)
        else:
            gfull, alpha, bb = STACK
            gp = ndi.binary_fill_holes(ndi.binary_closing(gold_px(gfull) & (alpha > .5), structure=np.ones((13, 13))))        # the bars and coins alone...
            alpha = cv2.GaussianBlur(ndi.binary_dilation(gp, iterations=7).astype(np.float32), (0, 0), 1.6) * (alpha > .05)   # ...with their outlines
            sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(tx * W), int(ty * H) - 4), (int(tw * W * .56), int(tw * W * .11)), 0, 0, 360, 1, -1); sh = cv2.GaussianBlur(sh, (0, 0), 9)[..., None]
            out = out * (1 - .42 * sh)                                                                                       # its own soft shadow on the ground
        k = tw * W / (bb[2] - bb[0])
        out, wa = paste(out, gfull, alpha, ((bb[0] + bb[2]) / 2, bb[3]), (tx * W, ty * H), k)
        ys, xs = np.nonzero(wa > .5); gy, gx = np.nonzero(gold_px(out) & (wa > .5))
        print(n, "left stack painted %d px wide, set down at scale %.2f: gold x %.3f-%.3f  y %.3f-%.3f" % (bb[2] - bb[0], k, gx.min() / W, gx.max() / W, gy.min() / H, gy.max() / H))
        sp.append([round(gx.mean() / W, 3), round(gy.mean() / H, 3), round((gx.max() - gx.min()) / 2 / W, 3), round((gy.max() - gy.min()) / 2 / H, 3)])
    for (ocx, ocy), (tx, ty, tw) in plan["mid"]:
        box = (int((ocx - .085) * W), int((ocy - .105) * H), int((ocx + .085) * W), int((ocy + .105) * H)); alpha, bb = lift(cur, o, box); k = tw * W / (bb[2] - bb[0])
        out, wa = paste(out, cur, alpha, ((bb[0] + bb[2]) / 2, bb[3]), (tx * W, ty * H), k); gy, gx = np.nonzero(gold_px(out) & (wa > .5))
        print(n, "  middle pile -> x %.3f-%.3f  y %.3f-%.3f (scale %.2f)" % (gx.min() / W, gx.max() / W, gy.min() / H, gy.max() / H, k))
        sp.append([round(gx.mean() / W, 3), round(gy.mean() / H, 3), round((gx.max() - gx.min()) / 2 / W, 3), round((gy.max() - gy.min()) / 2 / H, 3)])
    spots[n] = sp; im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); im.save(f"plate_{n}.png")
    if "--look" not in sys.argv: im.save(A + f"scene/plate_{n}.webp", "WEBP", quality=84, method=6); im.resize((1600, 900), Image.LANCZOS).save(A + f"scene/plate_{n}_m.webp", "WEBP", quality=80, method=6)
json.dump(spots, open("spots.json", "w")); print(json.dumps(spots))
ims = [Image.open(f"plate_{n}.png").resize((853, 480)) for n in PLAN]; sh = Image.new("RGB", (853 * 3 + 12, 480), "black")
for i, p in enumerate(ims): sh.paste(p, (i * 859, 0))
sh.save("/tmp/regold.png")
ims = [Image.open(f"plate_{n}.png").crop((0, 760, 760, 1440)).resize((570, 510)) for n in PLAN]; sh = Image.new("RGB", (570 * 3 + 12, 510), "black")
for i, p in enumerate(ims): sh.paste(p, (i * 576, 0))
sh.save("/tmp/regold_left.png")
