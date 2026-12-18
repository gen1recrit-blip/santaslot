# The Frost Scatter ("XFS"): icy letters X, F and S standing in a rounded ice box (a deep blue window, a heavy snow
# cap on its top, a row of icicles hanging from its bottom). Two pictures on one canvas: the box and the letters.
# The letters are not the box's children: the box clinks, shivers and breathes on its own bone (its cap and its
# icicles ride it), each letter hops on its own (a foot bone at its base for squash and landing, the letter's bone at
# its middle for spins). The letters share their ink lines where they touch: each takes its half, and the one behind
# gets a painted ink edge under its neighbour so it keeps a whole outline when they part.
import math
import os
import cv2
import numpy as np
from PIL import Image

SRC = {"box": "art/v19/icons/ES_box.png", "letters": "art/v19/icons/ES_letters.png"}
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
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            t = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return ("poly", pts)


SEAM = 800                                              # the icicles hang from the frame's bottom bar below this
CAP = ("or", *islands("box", lambda x, y: y < 200))     # the snow cap on the box's top
ICE = ("or", *islands("box", lambda x, y: y >= 200))    # the frame, its window and its icicles: one island
FROST = ("hsv", 80, 105, 60, 255, 150, 255)             # the frame's cyan ice
FRAME = rrect(155, 150, 866, 812, 84)                   # the frame's outer outline (its top runs under the cap)
X_AT = lambda x, y: x < 428
F_AT = lambda x, y: 428 <= x < 620
S_AT = lambda x, y: x >= 620

ROOT, CORE = (512, 980), (512, 520)
BONES = [
    dict(name="X_foot", pivot=(282, 702), parent="core"),
    dict(name="F_foot", pivot=(512, 700), parent="core"),
    dict(name="S_foot", pivot=(756, 708), parent="core"),
]
PARTS = [
    dict(name="icicles", src="box", pivot=(512, SEAM), parent="box", ink=12,
         seed=[("and", ICE, ("rect", 0, SEAM, 1024, 1024))]),
    dict(name="box", src="box", pivot=(512, 980), parent="core", ink=10,
         seed=[("and", ICE, ("rect", 0, 0, 1024, SEAM))],
         fill=[("and", FRAME, ("grow", ("part", "cap"), 3))], fill_from=[FROST]),
    dict(name="cap", src="box", pivot=(512, 222), parent="box", ink=12, seed=[CAP]),
    dict(name="X", src="letters", pivot=(282, 528), parent="X_foot",
         seed=islands("letters", X_AT),
         fill=[("and", ("grow", ("part", "X"), 7), ("part", "F"))]),
    dict(name="F", src="letters", pivot=(520, 526), parent="F_foot",
         seed=islands("letters", F_AT),
         fill=[("and", ("grow", ("part", "F"), 7), ("part", "S"))]),
    dict(name="S", src="letters", pivot=(756, 530), parent="S_foot",
         seed=islands("letters", S_AT)),
]
