import numpy as np, cv2, os, shutil
from PIL import Image
from scipy import ndimage as ndi
A = "/home/claude/gsg2/game/frontend/assets/"
SRC = {"load_bonus": "load/bonus.webp", "load_features": "load/features.webp", "load_max": "load/max.webp", "menu_chance": "menu/chance.webp", "menu_fillup": "menu/fillup.webp", "menu_premium": "menu/premium.webp", "menu_midnight": "menu/midnight.webp", "menu_nitro": "menu/nitro.webp"}
os.makedirs("done", exist_ok=True); os.makedirs("before", exist_ok=True)
for n, f in SRC.items():
    o = np.asarray(Image.open(f"in_{n}.png").convert("RGB"), np.float32); H, W = o.shape[:2]
    e0 = np.asarray(Image.open(f"gen_{n}.png").convert("RGB"), np.float32); h0, w0 = e0.shape[:2]
    sx, sy = W / w0, H / h0
    M = np.array([[1 / sx, 0, 0], [0, 1 / sy, 0]], np.float32)
    go = (cv2.cvtColor(o, cv2.COLOR_RGB2GRAY) / 255).astype(np.float32); ge = (cv2.cvtColor(e0, cv2.COLOR_RGB2GRAY) / 255).astype(np.float32)
    try: cc, M = cv2.findTransformECC(go, ge, M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7))
    except cv2.error as err: cc = -1; print("   ecc failed", str(err)[:100])
    e = cv2.warpAffine(e0, M, (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    d0 = np.abs(o - e).mean(2); keep = d0 < np.percentile(d0, 60)
    for c in range(3):
        a, b = np.polyfit(e[..., c][keep][::7], o[..., c][keep][::7], 1); e[..., c] = np.clip(a * e[..., c] + b, 0, 255)
    k = max(1.0, W / 600); d = cv2.GaussianBlur(np.abs(o - e).mean(2), (0, 0), 1.6 * k); base = float(np.median(d))
    strong = d > max(34, base * 5)
    strong = ndi.binary_closing(strong, structure=np.ones((int(9 * k) | 1,) * 2)); strong = ndi.binary_fill_holes(strong)
    lab, cnt = ndi.label(strong); sizes = ndi.sum(strong, lab, range(1, cnt + 1)); strong = np.isin(lab, [i + 1 for i, v in enumerate(sizes) if v > 260 * k * k])
    weak = (d > max(13, base * 2.2)) | strong; lab, _ = ndi.label(weak); hit = np.unique(lab[strong]); m0 = np.isin(lab, hit[hit > 0])
    m0 = ndi.binary_closing(m0, structure=np.ones((int(9 * k) | 1,) * 2)); m0 = ndi.binary_fill_holes(m0)
    m1 = ndi.binary_dilation(m0, iterations=int(5 * k)); m = cv2.GaussianBlur(m1.astype(np.float32), (0, 0), 3.5 * k)[..., None]
    out = np.clip(o * (1 - m) + e * m, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(f"done/{n}.png"); Image.fromarray((m[..., 0] * 255).astype(np.uint8)).save(f"done/{n}_mask.png")
    print(f"{n:14s} ecc {cc:.4f} untouched diff {base:.1f} changed {m1.mean() * 100:.1f}% of the card in {len(hit[hit > 0])} parts")
