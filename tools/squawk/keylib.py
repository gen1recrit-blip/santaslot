import numpy as np, cv2
from PIL import Image

def key_green(path_or_img, t0=30, t1=105, soft=False):
    """RGBA from a picture on flat #00FF00: alpha from how much greener than red/blue a pixel is, green spill removed."""
    im = Image.open(path_or_img).convert('RGB') if isinstance(path_or_img, str) else path_or_img.convert('RGB')
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)
    alpha = 1 - np.clip((dom - t0) / (t1 - t0), 0, 1)
    # despill: where green leads, pull it down to the larger of red/blue
    g2 = np.where(dom > 0, np.maximum(r, b) + np.minimum(dom, 0), g)
    edge = alpha < 0.999
    g = np.where(edge | (dom > 8), np.minimum(g, np.maximum(r, b) + 6), g)
    # clean tiny specks and soften
    hard = (alpha > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    small = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] < 60])
    alpha[small] = 0
    if soft:      # glows: take the green background back out of every part-solid pixel
        alpha = np.clip((alpha - 0.10) / 0.90, 0, 1)
        a3 = np.maximum(alpha, 0.06)
        r = np.where(alpha < 0.995, r / a3, r); b = np.where(alpha < 0.995, b / a3, b)
        g = np.where(alpha < 0.995, (a[..., 1] - (1 - alpha) * 255) / a3, g)
        g = np.minimum(g, np.maximum(r, b) + 4)
        # the faintest pixels have no colour of their own left: give them the glow's warm yellow
        wgt = np.clip((alpha - 0.30) / 0.62, 0, 1) ** 1.5
        r = 255 * (1 - wgt) + r * wgt; g = 206 * (1 - wgt) + np.minimum(g, r * 0.93) * wgt; b = 84 * (1 - wgt) + b * wgt
    out = np.dstack([r, g, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    return out

def comps(rgba, min_area=1500, pad=6, merge=40):
    """bounding boxes of the separate objects (close gaps of `merge` px so an object's loose bits stay with it)"""
    m = (rgba[..., 3] > 40).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (merge, merge))
    mm = cv2.dilate(m, k)
    n, lab, st, cen = cv2.connectedComponentsWithStats(mm, 8)
    out = []
    for i in range(1, n):
        ys, xs = np.where((lab == i) & (m > 0))
        if len(xs) < min_area: continue
        out.append((max(0, xs.min() - pad), max(0, ys.min() - pad), min(rgba.shape[1], xs.max() + pad + 1), min(rgba.shape[0], ys.max() + pad + 1)))
    return out

def trim(rgba, pad=4):
    ys, xs = np.where(rgba[..., 3] > 12)
    return rgba[max(0, ys.min() - pad):ys.max() + pad + 1, max(0, xs.min() - pad):xs.max() + pad + 1]

def fit(rgba, w, h=None, pad=0):
    """resize (keeping shape) to fit inside w x h"""
    im = Image.fromarray(rgba)
    h = h or 10 ** 6
    s = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)

def on_dark(im, bg=(34, 26, 30)):
    c = Image.new('RGB', im.size, bg); c.paste(im, (0, 0), im); return c
