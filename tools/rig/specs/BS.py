# The Jolly Scatter ("FS"): candy-cane letters F and S standing in a rounded candy-cane box (green felt inside, a
# frosting of snow on its top, a holly sprig on its top-left corner). Two pictures on one canvas: the box and the
# letters. The letters are not the box's children: the box squashes and rattles on its own bone while each letter
# hops on its own (a foot bone at its base for squash and landing, the letter's bone at its middle for spins).
import os
import cv2
import numpy as np
from PIL import Image

SRC = {"box": "art/v19/icons/BS_box.png", "letters": "art/v19/icons/BS_letters.png"}
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def islands(src, keep, min_area=12):
    """the picture's islands of colour (what its ink lines close round, the outer white sticker left out) whose
    middle keep(x, y) accepts, as polys: an exact seed for a part, ink lines excluded"""
    a = np.asarray(Image.open(os.path.join(_ROOT, SRC[src])).convert("RGBA"))
    op = a[:, :, 3] > 8
    v = cv2.cvtColor(np.ascontiguousarray(a[:, :, :3]), cv2.COLOR_RGB2HSV)[:, :, 2]
    nd = (op & (v >= 90)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(nd, connectivity=4)
    edge = (cv2.dilate((~op).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (nd > 0)
    sticker = set(int(i) for i in np.unique(lab[edge])) - {0}
    out = []
    for i in range(1, n):
        if i in sticker or st[i, cv2.CC_STAT_AREA] < min_area or not keep(*cen[i]):
            continue
        cs, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cs:
            c = cv2.approxPolyDP(c, 0.8, True)[:, 0]
            if len(c) >= 3:
                out.append(("poly", [(float(x) + .5, float(y) + .5) for x, y in c]))
    return out


def rrect(x0, y0, x1, y1, r, n=10):
    """a rounded rectangle as a poly"""
    pts = []
    import math
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            t = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return ("poly", pts)


HOLLY_AT = lambda x, y: x < 400 and y < 330            # the box's holly sprig: leaves and berries, top-left
CANDY = ("or", ("hsv", 170, 10, 90, 255, 110, 255), ("hsv", 0, 180, 0, 60, 170, 255))   # red and white stripes
FRAME = rrect(159, 232, 907, 982, 170)                  # the box's outer outline (its top runs under the snow)
FELT = rrect(250, 298, 815, 866, 72)                     # the green felt inside the frame (dark: no island of its own)
HOLLY = ("or", *islands("box", HOLLY_AT))

ROOT, CORE = (512, 976), (512, 600)
BONES = [
    dict(name="F_foot", pivot=(330, 842), parent="core"),
    dict(name="S_foot", pivot=(690, 846), parent="core"),
]
PARTS = [
    dict(name="box", src="box", pivot=(512, 976), parent="core", ink=10,
         seed=islands("box", lambda x, y: not HOLLY_AT(x, y)) + [("and", FELT, ("not", ("grow", HOLLY, 10)))],
         fill=[("and", FRAME, ("grow", ("part", "holly"), 3))], fill_from=[CANDY]),
    dict(name="holly", src="box", pivot=(300, 262), parent="box", ink=14,
         seed=[HOLLY]),
    dict(name="F", src="letters", pivot=(330, 600), parent="F_foot", ink=14,
         seed=islands("letters", lambda x, y: x < 505)),
    dict(name="S", src="letters", pivot=(690, 606), parent="S_foot", ink=14,
         seed=islands("letters", lambda x, y: x >= 505)),
]
