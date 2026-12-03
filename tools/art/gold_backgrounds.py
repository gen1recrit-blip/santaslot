# Lay the painted gold (the image model's edit of a marked-up copy) into each background: only where the gold is, the rest of
# the picture stays pixel for pixel what it was (the garden's animation is lined up with it).
import numpy as np, cv2, json, sys, os
from PIL import Image
from scipy import ndimage as ndi
BOX = json.load(open("boxes.json")); os.makedirs("done", exist_ok=True)
for n, bs in BOX.items():
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    o = np.asarray(Image.open(f"in_{n}.png").convert("RGB"), np.float32); H, W = o.shape[:2]
    e0 = np.asarray(Image.open(f"gen_{n}.png").convert("RGB"), np.float32); h0, w0 = e0.shape[:2]
    s = W / w0; off = (H - h0 * s) / 2
    region = np.zeros((H, W), bool)
    for (x0, y0, x1, y1) in bs.values():
        ex, ey = .14 * W, .17 * H; region[int(max(0, y0 * H - ey)): int(min(H, y1 * H + ey)), int(max(0, x0 * W - ex)): int(min(W, x1 * W + ex))] = True
    M = np.array([[1 / s, 0, 0], [0, 1 / s, -off / s]], np.float32)
    go = cv2.cvtColor(o, cv2.COLOR_RGB2GRAY) / 255; ge = cv2.cvtColor(e0, cv2.COLOR_RGB2GRAY) / 255
    k = .25; so = cv2.resize(go, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32); se = cv2.resize(ge, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32)
    Ms = M.copy(); Ms[:, 2] *= k
    emask = np.ascontiguousarray((cv2.resize(region.astype(np.uint8), (so.shape[1], so.shape[0]), interpolation=cv2.INTER_NEAREST) == 0).astype(np.uint8) * 255)
    try:
        cc, Ms = cv2.findTransformECC(so, se, Ms, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), emask, 5); M = Ms.copy(); M[:, 2] /= k
    except cv2.error as err: cc = -1; print('   ecc failed:', str(err)[:160])
    e = cv2.warpAffine(e0, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    keep = ~region
    for c in range(3):
        a, b = np.polyfit(e[..., c][keep][::211], o[..., c][keep][::211], 1); e[..., c] = np.clip(a * e[..., c] + b, 0, 255)
    d = cv2.GaussianBlur(np.abs(o - e).mean(2), (0, 0), 3)
    base = float(np.median(d[keep]))
    strong = (d > max(30, base * 4)) & region
    strong = ndi.binary_closing(strong, structure=np.ones((25, 25))); strong = ndi.binary_fill_holes(strong)
    lab, cnt = ndi.label(strong); sizes = ndi.sum(strong, lab, range(1, cnt + 1)); strong = np.isin(lab, [i + 1 for i, v in enumerate(sizes) if v > 3000])
    # soft edges, glows and shadows: weaker differences that touch a strong part come along with it
    weak = ((d > max(11, base * 1.8)) & region) | strong
    lab, cnt2 = ndi.label(weak); hit = np.unique(lab[strong]); m0 = np.isin(lab, hit[hit > 0])
    m0 = ndi.binary_closing(m0, structure=np.ones((21, 21))); m0 = ndi.binary_fill_holes(m0)
    m1 = ndi.binary_dilation(m0, structure=np.ones((3, 3)), iterations=14)
    m = cv2.GaussianBlur(m1.astype(np.float32), (0, 0), 10)[..., None]
    out = o * (1 - m) + e * m
    mag = (out[..., 0] > 225) & (out[..., 2] > 225) & (out[..., 1] < 60); mag0 = (o[..., 0] > 225) & (o[..., 2] > 225) & (o[..., 1] < 60)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"done/{n}.png"); Image.fromarray((m[..., 0] * 255).astype(np.uint8)).save(f"done/{n}_mask.png")
    print(f"{n:9s} ecc {cc:.4f} shift {M[0, 2]:.1f},{M[1, 2]:.1f} scale {1 / M[0, 0]:.4f} | untouched diff {base:.1f} | gold covers {m1.mean() * 100:.1f}% in {cnt} parts | magenta-like px {int(mag.sum())} (was {int(mag0.sum())} before)")
