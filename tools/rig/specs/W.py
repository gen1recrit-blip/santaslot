# The Wild (owner, 2026-12-17: "Get rid of the star for the wild and just make it say wild in a box like the FS and XFS
# and animate it like the FS / XFS"): the gold letters W I L D standing in a rounded gold box wrapped in a string of
# Christmas lights (deep red velvet inside, a cap of snow on its top). Two pictures on one canvas, like the scatters:
# the box and the letters. The letters are not the box's children: the box thumps and rattles on its own bone while
# each letter hops on its own (a foot bone at its base for squash and landing, the letter's bone at its middle for
# spins). The snow cap is a part of its own, riding the box, so it can bounce and slide.
import math
import os
import cv2
import numpy as np
from PIL import Image

SRC = {"box": "art/v19/icons/W_box.png", "letters": "art/v19/icons/W_letters.png"}
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def islands(src, keep, min_area=12):
    """the picture's islands of colour (what its ink lines close round, the outer white sticker left out) for which
    keep(x, y, s, v) (the island's middle and its mean saturation and value) is true, as polys: an exact seed for a
    part, ink lines excluded"""
    a = np.asarray(Image.open(os.path.join(_ROOT, SRC[src])).convert("RGBA"))
    op = a[:, :, 3] > 8
    hsv = cv2.cvtColor(np.ascontiguousarray(a[:, :, :3]), cv2.COLOR_RGB2HSV)
    sat, val = hsv[:, :, 1], hsv[:, :, 2]
    nd = (op & (val >= 90)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(nd, connectivity=4)
    edge = (cv2.dilate((~op).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (nd > 0)
    sticker = set(int(i) for i in np.unique(lab[edge])) - {0}
    out = []
    for i in range(1, n):
        if i in sticker or st[i, cv2.CC_STAT_AREA] < min_area:
            continue
        m = lab == i
        if not keep(cen[i][0], cen[i][1], float(sat[m].mean()), float(val[m].mean())):
            continue
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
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


SNOW_AT = lambda x, y, s, v: y < 330 and s < 70 and v > 170      # the cap of snow on the box's top (white, pale blue)
CAP = ("or", *islands("box", SNOW_AT))
GOLD = ("hsv", 14, 34, 110, 255, 150, 255)                         # the frame's gold
FRAME = rrect(140, 168, 892, 968, 120)                              # the frame's outer outline (its top runs under the cap)
PANEL = rrect(215, 225, 815, 885, 80)                               # the red velvet inside the frame (dark: few islands)
W_AT = lambda x, y, s, v: x < 412
I_AT = lambda x, y, s, v: 412 <= x < 511
L_AT = lambda x, y, s, v: 511 <= x < 686
D_AT = lambda x, y, s, v: x >= 686

ROOT, CORE = (512, 980), (512, 560)
BONES = [
    dict(name="W_foot", pivot=(257, 700), parent="core"),
    dict(name="I_foot", pivot=(462, 700), parent="core"),
    dict(name="L_foot", pivot=(598, 700), parent="core"),
    dict(name="D_foot", pivot=(803, 700), parent="core"),
]
PARTS = [
    dict(name="box", src="box", pivot=(512, 980), parent="core", ink=10,
         seed=islands("box", lambda x, y, s, v: not SNOW_AT(x, y, s, v)) + [("and", PANEL, ("not", ("grow", CAP, 6)))],
         fill=[("and", FRAME, ("grow", ("part", "cap"), 3))], fill_from=[GOLD]),
    dict(name="cap", src="box", pivot=(512, 200), parent="box", ink=12, seed=[CAP]),
    dict(name="W", src="letters", pivot=(257, 575), parent="W_foot", ink=14, seed=islands("letters", W_AT)),
    dict(name="I", src="letters", pivot=(462, 575), parent="I_foot", ink=14, seed=islands("letters", I_AT)),
    dict(name="L", src="letters", pivot=(598, 575), parent="L_foot", ink=14, seed=islands("letters", L_AT)),
    dict(name="D", src="letters", pivot=(803, 575), parent="D_foot", ink=14, seed=islands("letters", D_AT)),
]
