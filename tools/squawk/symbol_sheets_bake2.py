"""Bake Squawk Rock's paying symbols into Garden Stash's clip format (land, idle, hit, burn at three densities) using
the motion measured from Garden Stash's own sheets (motion.npz from analyze.py)."""
import json, cv2, numpy as np, os, sys, io
from PIL import Image
A = '/home/claude/work/'
U = '/mnt/user-data/uploads/GnomeSweetGnome/front/assets/'
OUT = '/home/claude/work/fix/symout/'
mo = np.load(A + 'gs/motion.npz'); man = json.load(open(U + 'sym/manifest.json'))
rng = np.random.default_rng(3)

def key(c, holes=False, thr=42, halo=False, bg=None, inner=None):
    bg = c[2:12, 2:12].reshape(-1, 3).mean(0) if bg is None else bg; df = np.abs(c.astype(int) - bg).sum(2)
    d = (df < thr).astype(np.uint8)
    if halo:    # a soft light glow painted around the art counts as background too
        hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); d = ((df < thr) | ((hsv[..., 2] > 225) & (hsv[..., 1] < 110) & (df < 230))).astype(np.uint8)
    h, w = d.shape; m = np.zeros((h + 2, w + 2), np.uint8); ff = d.copy()
    for x in range(0, w, 3):
        for y in (0, h - 1):
            if ff[y, x] == 1: cv2.floodFill(ff, m, (x, y), 2)
    for y in range(0, h, 3):
        for x in (0, w - 1):
            if ff[y, x] == 1: cv2.floodFill(ff, m, (x, y), 2)
    t = (ff == 2).astype(np.uint8)
    if holes:
        n, lab, st, _ = cv2.connectedComponentsWithStats((ff == 1).astype(np.uint8))
        for i in range(1, n):
            if st[i, 4] > 60: t[lab == i] = 1
    if inner is not None:      # drop neighbours that poke into the margin: keep only art that mostly sits in the symbol's own box
        ix0, iy0, ix1, iy1 = inner; n, lab, st, _ = cv2.connectedComponentsWithStats((1 - t).astype(np.uint8)); box = np.zeros_like(t); box[iy0:iy1, ix0:ix1] = 1
        for i in range(1, n):
            if (box[lab == i].sum() < 0.5 * st[i, 4]): t[lab == i] = 1
    t = cv2.dilate(t, np.ones((5, 5) if halo else (3, 3), np.uint8)); return cv2.GaussianBlur((1 - t).astype(np.float32), (0, 0), 0.9)
# the approved animations (OpenArt): which video frames and where each symbol sits in them
SC_O = 1080 / 756; SC_N = 1080 / 1530
def sb(box, k): return [int(round(v * k)) for v in box]
VID = {'H1': ('sym2/f_new/%03d.jpg', sb((130, 150, 670, 790), SC_N), 121), 'H2': ('sym2/f_new/%03d.jpg', sb((720, 190, 1110, 770), SC_N), 121), 'H3': ('sym2/f_new/%03d.jpg', sb((1640, 180, 2165, 780), SC_N), 121),
       'H4': ('sym2/f_pt2/%03d.jpg', (1010, 150, 1790, 930), 38),
       'L1': ('sym2/f_old/%03d.jpg', sb((65, 432, 305, 705), SC_O), 121), 'L2': ('sym2/f_old/%03d.jpg', sb((318, 432, 545, 705), SC_O), 121), 'L3': ('sym2/f_old/%03d.jpg', sb((560, 432, 795, 705), SC_O), 121),
       'ZP': ('sym2/f_cannon4/%03d.jpg', (240, 340, 880, 900), 110), 'GP': ('sym2/f_old/%03d.jpg', sb((55, 95, 395, 400), SC_O), 121),
       'ST': ('sym2/f_new/%03d.jpg', sb((150, 880, 730, 1400), SC_N), 121), 'GT': ('sym2/f_new/%03d.jpg', sb((770, 850, 1370, 1400), SC_N), 121),
       'BS': ('sym2/f_pearls3/%03d.jpg', sb((80, 380, 850, 1160), SC_N), 121), 'DS': ('sym2/f_pearls3/%03d.jpg', sb((960, 380, 1740, 1160), SC_N), 121),
       'FDG': ('sym2/f_pearls3/%03d.jpg', sb((1850, 380, 2660, 1160), SC_N), 121), 'FDA': ('sym2/f_pearls3/%03d.jpg', sb((1850, 380, 2660, 1160), SC_N), 121), 'FDR': ('sym2/f_pearls3/%03d.jpg', sb((1850, 380, 2660, 1160), SC_N), 121),
       'L4': ('sym2/f_old/%03d.jpg', sb((800, 432, 1005, 705), SC_O), 121), 'L5': ('sym2/f_old/%03d.jpg', sb((1015, 432, 1300, 705), SC_O), 121)}
_fit = {}
def glow_key(c, al, bg):
    """the torch: the pale glow painted round its flame is see-through light, not a white patch. Inside the glow
    (bright, pale, joined to the background) a pixel is as solid as it is yellow, and its colour has the cream taken out."""
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); S = hsv[..., 1] / 255.0; V = hsv[..., 2]
    df = np.abs(c.astype(int) - bg).sum(2)
    lib = (((V > 205) & (S < 0.52)) | (df < 42)).astype(np.uint8)
    # (narrow gaps between the flame's tongues are sealed first, so the fill never runs into the flame's own pale heart)
    h, w = lib.shape; m = np.zeros((h + 2, w + 2), np.uint8); ff = cv2.erode(lib, np.ones((13, 13), np.uint8))
    for x in range(0, w, 3):
        for y in (0, h - 1):
            if ff[y, x] == 1: cv2.floodFill(ff, m, (x, y), 2)
    for y in range(0, h, 3):
        for x in (0, w - 1):
            if ff[y, x] == 1: cv2.floodFill(ff, m, (x, y), 2)
    reach = cv2.dilate((ff == 2).astype(np.uint8), np.ones((17, 17), np.uint8)) & lib
    zone = cv2.GaussianBlur(reach.astype(np.float32), (0, 0), 1.0)
    ag = np.clip((S - 0.22) / 0.30, 0, 1) ** 1.3 * 0.85
    a = al * (1 - zone) + np.minimum(al, ag) * zone
    cf = c.astype(np.float32); un = (cf - (1 - a[..., None]) * np.float32(bg)) / np.maximum(a[..., None], 0.08)
    c2 = np.where((zone > 0.02)[..., None], np.clip(un, 0, 255), cf).astype(np.uint8)
    return c2, a.astype(np.float32)
STILL = {'ZP': '/home/claude/work/fix/out/cannon_rgba.npy', 'GP': '/home/claude/work/fix/out/gp_rgba.npy'}
_still = {}
def vframe(sym, i, size, canvas):
    if sym in STILL:
        if sym not in _still:
            c = np.load(STILL[sym]).astype(np.float32); al = c[..., 3] / 255.0
            _still[sym] = np.dstack([c[..., :3] * al[..., None], al * 255])
        pm = _still[sym]; h, w = pm.shape[:2]; k = size / max(w, h)
        M = np.float32([[k, 0, canvas / 2 - k * w / 2], [0, k, canvas / 2 - k * h / 2]])
        return cv2.warpAffine(pm, M, (canvas, canvas), flags=cv2.INTER_AREA)
    """frame i of the symbol's approved animation, cut out and placed so its first frame fills a size x size box in the middle of canvas"""
    pat, (x0, y0, x1, y1), n = VID[sym]; mx = int((x1 - x0) * 0.22); my = int((y1 - y0) * 0.22)
    f = cv2.imread(A + pat % i); H_, W_ = f.shape[:2]; X0, Y0, X1, Y1 = max(x0 - mx, 0), max(y0 - my, 0), min(x1 + mx, W_), min(y1 + my, H_)
    c = f[Y0:Y1, X0:X1]; bgc = f[6:26, 6:26].reshape(-1, 3).mean(0); inn = (x0 - X0, y0 - Y0, x1 - X0, y1 - Y0); al = key(c, holes=sym[0] == 'L', halo=sym == 'H3', bg=bgc, inner=inn)
    if sym == 'H4': c, al = glow_key(c, al, bgc)
    if sym not in _fit:
        c1 = cv2.imread(A + pat % 1)[Y0:Y1, X0:X1]; a1 = key(c1, holes=sym[0] == 'L', halo=sym in ('H3', 'H4'), bg=bgc, inner=inn); ys, xs = np.where(a1 > 0.5)
        _fit[sym] = (160.0 / max(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1), (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2)
    k, cx, cy = _fit[sym]; k = k * size / 160.0
    pm = np.dstack([c[..., ::-1].astype(np.float32) * al[..., None], al * 255])
    M = np.float32([[k, 0, canvas / 2 - k * cx], [0, k, canvas / 2 - k * cy]])
    return cv2.warpAffine(pm, M, (canvas, canvas), flags=cv2.INTER_AREA if k < 0.6 else cv2.INTER_LINEAR)
def rest_icon(sym, size=160): return vframe(sym, 1, size, size)
def place(icon, size, off): c = np.zeros((size, size, 4), np.float32); c[off:off + 160, off:off + 160] = icon; return c
def warp(img, M, size): return cv2.warpAffine(img, M, (size, size), flags=cv2.INTER_LINEAR)
def flash(img, f):
    if f <= 0.003: return img
    o = img.copy(); a = img[..., 3:] / 255; o[..., :3] = img[..., :3] * (1 - f) + 255 * a * f; return o
def under(top, bottom):          # premultiplied "top over bottom"
    a = top[..., 3:] / 255; return top + bottom * (1 - a)

# ---- radial clean-up of the effect layers (they are round; shards and holes are not)
def radial(layer, valid=None, pct=50):
    size = layer.shape[0]; c = (size - 1) / 2; yy, xx = np.mgrid[0:size, 0:size]; r = np.hypot(xx - c, yy - c); ri = np.clip(r.round().astype(int), 0, size)
    prof = np.zeros((size + 1, 4), np.float32)
    for k in range(size + 1):
        sel = (ri == k) if valid is None else ((ri == k) & valid)
        if sel.sum() >= 4: prof[k] = np.percentile(layer[sel], pct, axis=0)
        elif k > 0: prof[k] = prof[k - 1]
    for ch in range(4): prof[:, ch] = np.convolve(np.pad(prof[:, ch], 2, mode='edge'), np.ones(5) / 5, mode='valid')
    return prof[ri]
HITFX = mo['hit_fx'].astype(np.float32); BURNFX = mo['burn_fx'].astype(np.float32)
hit_fx = []
for i in range(HITFX.shape[0]):
    L = HITFX[i]; valid = L[..., 3] > 0.5
    if valid.sum() < 50: hit_fx.append(L.copy()); continue
    prof = radial(L, valid)                                   # the round glow and ring
    safe = cv2.erode(valid.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    spark = np.where(safe[..., None], np.clip(L - prof, 0, None), 0)   # the sparkles riding on the ring, as measured
    spark[spark[..., 3] < 10] = 0
    hit_fx.append(np.clip(prof + spark, 0, 255))
burn_fx = [radial(BURNFX[i], (BURNFX[i][..., 3] > 0.5) if i < int(mo['shatter']) else None, 50 if i < int(mo['shatter']) else 18) for i in range(BURNFX.shape[0])]

# ---- the shatter: a 4 x 4 cut with uneven lines, pieces thrown outward, turning, shrinking, fading
SH = int(mo['shatter']); reach = mo['shard_reach'].copy()
last = int(np.max(np.where(reach > 0)[0]))
for i in range(last + 1, len(reach)): reach[i] = reach[i - 1] + (reach[last] - reach[last - 3]) / 3
cuts_x = [0, 40 + rng.integers(-6, 7), 80 + rng.integers(-5, 6), 120 + rng.integers(-6, 7), 160]; cuts_y = [0, 40 + rng.integers(-6, 7), 80 + rng.integers(-5, 6), 120 + rng.integers(-6, 7), 160]
PIECES = []
for r in range(4):
    for c in range(4):
        x0, x1, y0, y1 = cuts_x[c], cuts_x[c + 1], cuts_y[r], cuts_y[r + 1]; cx, cy = (x0 + x1) / 2 - 80, (y0 + y1) / 2 - 80
        inner = (r in (1, 2)) and (c in (1, 2)); ang = np.arctan2(cy, cx) + rng.uniform(-0.18, 0.18)
        PIECES.append(dict(box=(x0, y0, x1, y1), c=(cx, cy), ang=ang, inner=inner, spin=rng.uniform(25, 70) * rng.choice([-1, 1]), speed=rng.uniform(0.85, 1.12), skew=rng.uniform(-0.12, 0.12)))
def shards(icon, i, size=320):
    out = np.zeros((size, size, 4), np.float32); t = (i - SH) / (len(reach) - 1 - SH)          # 0..1 after the shatter
    k = reach[i] / reach[SH - 1]                                                               # how far out, relative to the swollen icon
    s0 = float(mo['burn_sf'][SH - 1, 0]); wh = max(0.0, 0.82 * (1 - (i - SH) / 5.0))
    for p in PIECES:
        x0, y0, x1, y1 = p['box']; piece = icon[y0:y1, x0:x1]
        if piece[..., 3].max() < 8: continue
        if p['inner']:
            life = 1 - (i - SH) / 4.0
            if life <= 0: continue
            sc = s0 * (0.6 + 0.4 * life); al = life; dist = np.hypot(*p['c']) * s0 * (1 + 0.5 * (1 - life))
        else:
            sc = s0 * (1 - 0.5 * t ** 1.2); al = 1.0 if i < 17 else max(0.0, 1 - (i - 16) / 15.0); dist = np.hypot(*p['c']) * s0 * (1 + (k - 1) * 1.0 * p['speed'])
        if al <= 0.01: continue
        rot = p['spin'] * min(1, (i - SH + 1) / 14.0) ** 0.7
        px = 160 + np.cos(p['ang']) * dist; py = 160 + np.sin(p['ang']) * dist + 26 * t * t
        w, h = x1 - x0, y1 - y0; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); M[0, 2] += px - w / 2; M[1, 2] += py - h / 2
        pc = flash(piece, wh) * al; wp = cv2.warpAffine(pc, M, (size, size), flags=cv2.INTER_LINEAR)
        out = under(wp, out)
    return out

def bake(sym):
    icon = rest_icon(sym); clips = {}
    # land
    fr = []
    for (ox, oy, w, h) in mo['land_box']:
        M = np.float32([[w / 160, 0, ox], [0, h / 160, oy]]); fr.append(warp(icon, M, 192))
    clips['land'] = fr
    # idle
    base = place(icon, 192, 16); clips['idle'] = [warp(base, np.float32(Mi), 192) for Mi in mo['idle_aff_H1']]
    # hit = the symbol's own approved win animation, sped up to fit Garden Stash's 32-frame win, over Garden Stash's glow and ring
    n = VID[sym][2]; last = n if sym == 'ZP' else min(n, 84)
    if sym == 'H4': order = [1 + (j * 2) % 74 for j in range(32)]; order = [o if o <= 38 else 76 - o for o in order]
    else: order = [int(round(v)) for v in np.linspace(1, last, 32)]
    base = vframe(sym, 1, 160, 256); fr = []
    for i, o in enumerate(order):
        f = vframe(sym, o, 160, 256); w = max(0.0, (i - 27) / 4.0)
        if w > 0: f = f * (1 - w) + base * w
        fr.append(under(f, hit_fx[i]))
    clips['hit'] = fr
    # burn
    base = place(icon, 320, 80); fr = []
    for i in range(len(burn_fx)):
        if i < SH:
            s, cx, cy, f = mo['burn_sf'][i]; M = np.float32([[s, 0, cx - s * 160], [0, s, cy - s * 160]]); fr.append(under(flash(warp(base, M, 320), float(f)), burn_fx[i]))
        else: fr.append(shards(icon, i))     # owner, 2026-12-20: no ring pushed out when a symbol breaks
    clips['burn'] = fr
    return clips

def straight(f):
    a = np.clip(f[..., 3], 0, 255); rgb = np.where(a[..., None] > 0.5, f[..., :3] * 255 / np.maximum(a[..., None], 0.5), 0)
    return np.dstack([np.clip(rgb, 0, 255), a]).round().astype(np.uint8)
def pack(frames, maxw=2040):
    rects = []; x = y = rowh = 0; tiles = []
    for f in frames:
        ys, xs = np.where(f[..., 3] > 1)
        if len(xs) == 0: bx = (0, 0, 1, 1)
        else: bx = (xs.min(), ys.min(), xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min())
        ox, oy, w, h = [int(v) for v in bx]
        if x + w > maxw: x = 0; y += rowh + 2; rowh = 0
        rects.append([x, y, w, h, ox, oy]); tiles.append(f[oy:oy + h, ox:ox + w]); x += w + 2; rowh = max(rowh, h)
    sw = max(r[0] + r[2] for r in rects); sh = max(r[1] + r[3] for r in rects); sheet = np.zeros((sh, sw, 4), np.uint8)
    for r, t in zip(rects, tiles): sheet[r[1]:r[1] + r[3], r[0]:r[0] + r[2]] = t
    return sheet, rects, sw, sh

if __name__ == '__main__':
    syms = sys.argv[1:] or list(VID); newman = {}
    for d in ('d10', 'd12', 'd16'): os.makedirs(OUT + 'sym/' + d, exist_ok=True)
    os.makedirs(OUT + 'flat', exist_ok=True); os.makedirs(OUT + 'frames', exist_ok=True)
    for sym in syms:
        clips = bake(sym); newman[sym] = {}
        np.savez_compressed(OUT + 'frames/%s.npz' % sym, **{c: np.array([straight(f) for f in fr]) for c, fr in clips.items()})
        for d, k in (('d16', 1.0), ('d12', 0.75), ('d10', 0.625)):
            newman[sym][d] = {}
            for c, fr in clips.items():
                size = int(round(fr[0].shape[0] * k))
                fs = [straight(f if k == 1.0 else cv2.resize(f, (size, size), interpolation=cv2.INTER_AREA)) for f in fr]
                sheet, rects, sw, sh = pack(fs); p = OUT + 'sym/%s/%s_%s.webp' % (d, sym, c)
                Image.fromarray(sheet, 'RGBA').save(p, 'WEBP', quality=90, method=4, exact=True)
                assert sw <= 2048 and sh <= 2048, (sym, d, c, sw, sh)
                ref = man['symbols'][sym]['sheets'][d][c]; assert ref['w'] == size and len(ref['rects']) == len(rects), (sym, d, c, ref['w'], size, len(ref['rects']), len(rects))
                newman[sym][d][c] = {'w': size, 'h': size, 'sw': sw, 'sh': sh, 'rects': rects, 'bytes': os.path.getsize(p)}
        ic = rest_icon(sym, 320); Image.fromarray(straight(ic), 'RGBA').save(OUT + 'flat/%s.webp' % sym, 'WEBP', quality=92, method=4, exact=True)
        print(sym, 'ok', {c: len(v) for c, v in clips.items()})
    json.dump(newman, open(OUT + 'new_sheets.json', 'w'))
