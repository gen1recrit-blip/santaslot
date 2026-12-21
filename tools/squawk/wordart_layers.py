#!/usr/bin/env python3
"""Lava-rock word art for Squawk Rock: cut the lettering off its white background and split it into two layers -
base (the lettering as drawn) and hot (the lava cracks heated to yellow-white with a soft glow). The game shows the
base and sweeps the hot layer across it, the way an A-10 symbol's cracks heat up on a win."""
import cv2, numpy as np, sys
src, stem, maxw = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1400
im = cv2.imread(src)
h, w = im.shape[:2]
# alpha: distance from white, with the near-white halo unmixed
dist = 255 - im.min(axis=2).astype(np.float32)
a = np.clip((dist - 10) / 60, 0, 1)
# drop specks: keep only parts that are big, or close to the lettering
hard = (a > .5).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
keep = np.zeros_like(hard)
big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 4000]
for i in big: keep[lab == i] = 1
near = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (161, 161)))
for i in range(1, n):
    if i not in big and near[lab == i].any(): keep[lab == i] = 1          # embers and drips beside the letters stay
keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
a = a * keep
# unmix the white: colour = (pixel - (1-a)*white) / a
af = np.maximum(a, 1e-3)[..., None]
rgb = np.clip((im.astype(np.float32) - (1 - af) * 255) / af, 0, 255)
ys, xs = np.where(a > .02); y0, y1, x0, x1 = max(ys.min() - 24, 0), min(ys.max() + 25, h), max(xs.min() - 24, 0), min(xs.max() + 25, w)
rgb, a = rgb[y0:y1, x0:x1], a[y0:y1, x0:x1]
s = min(1.0, maxw / rgb.shape[1])
if s < 1: rgb = cv2.resize(rgb, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
# lava: warm, bright, saturated pixels
hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
lava = ((hsv[..., 0] < 32) & (hsv[..., 1] > 110) & (hsv[..., 2] > 150)).astype(np.float32) * a
inner = cv2.erode((a > .9).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(17 * max(s, .4)) | 1,) * 2))
lava = lava * cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 1.5)          # the cracks only, not the gold outline
lava = cv2.GaussianBlur(lava, (0, 0), 1.0)
# hot layer: the cracks pushed to yellow-white, plus a bloom around them, clipped to the lettering + a little halo
hot = np.zeros_like(rgb); hot[...] = (60, 225, 255)                    # BGR: warm yellow
core = np.clip(lava * 1.6, 0, 1)
bloom = cv2.GaussianBlur(lava, (0, 0), 7 * max(s, .4)) * 1.4
ha = np.clip(np.maximum(core, bloom * .75), 0, 1)
white = np.clip(lava - .55, 0, 1) * 2                                   # the hottest centres go nearly white
hot = hot * (1 - white[..., None]) + np.array((215, 250, 255), np.float32) * white[..., None]
def save(path, c, al):
    out = np.dstack([np.clip(c, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
    cv2.imwrite(path, out, [cv2.IMWRITE_WEBP_QUALITY, 90])
save(f'{stem}.webp', rgb, a)
save(f'{stem}_hot.webp', hot, ha)
print(stem, rgb.shape[1], 'x', rgb.shape[0], 'lava share', round(float(lava.sum() / max(a.sum(), 1)), 3))
