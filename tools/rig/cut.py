"""Cut one symbol's picture into the parts its skeleton moves (v19 symbols, 2026-12-17).

    python tools/rig/cut.py <SID> [...]     -> art/v19/parts/<SID>/<part>.png + parts.json, art/v19/qa/<SID>_parts.png

The cut is described by tools/rig/specs/<SID>.py:

    SRC   = {"art": "art/v19/icons/<SID>.png"}       the pictures (1024 px, all on the same canvas); "art" is the default
    ROOT  = (x, y)       the symbol's foot: what it lands on, squashes from and jumps off (canvas px, y down)
    CORE  = (x, y)       its middle: what it spins and swells about
    PARTS = [            back to front (draw order)
        dict(name="body", seed=[ops], pivot=(x, y)),
        dict(name="hat", seed=[ops], pivot=(x, y), parent="head", ink=8, fill=[ops]),
        ...]
    BONES = [dict(name="spine", pivot=(x, y), parent="core"), ...]   extra bones that hold parts but draw nothing
    own_scale=True on a part: its bone follows its parent's place and turn but not its size (a hat that must sail off
    while the head under it shrinks away)

Every opaque pixel of a picture goes to the part whose SEED is nearest (a seed only has to mark the inside of its
part roughly; the borders fall half way between seeds, on the ink lines). `ink=k` lets a part take the dark ink
line round its seed first (up to k px), so a part in front keeps its own outline. Masks are hard, so two parts at
rest meet without a hairline.

`fill=[ops]` paints the part on where a part in front of it hides it (the head under the hat, the box under its
lid): inpainted from the part's own colours (`fill_from=[ops]`: only from these), outlined in ink along the painted
shape's own edge (`fill_ink=px`, default 9; ("and", shape, clip) paints the shape inside clip), or flat
`paint=(r, g, b)` (the inside of an opened box).

Mask ops (canvas px, y down): ("poly", [(x, y), ...]), ("ellipse", cx, cy, rx, ry), ("rect", x0, y0, x1, y1),
("hsv", hmin, hmax, smin, smax, vmin, vmax) (OpenCV HSV: hue 0..180), ("and", op, op, ...), ("or", op, ...),
("not", op), ("minus", op) (at the top of a list: cut away), ("grow", op, px),
("part", name) (a part's own cut, for fills), ("all",). A list of ops is their union minus the "minus" ones.
"""
import importlib.util, json, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SS = 4


def load_spec(sid):
    p = os.path.join(ROOT_DIR, "tools", "rig", "specs", sid + ".py")
    s = importlib.util.spec_from_file_location("spec_" + sid, p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


class Ctx:
    def __init__(self, rgba):
        self.rgba = rgba
        self.H, self.W = rgba.shape[:2]
        self.hsv = cv2.cvtColor(np.ascontiguousarray(rgba[:, :, :3]), cv2.COLOR_RGB2HSV)
        self.opaque = rgba[:, :, 3] > 8
        self.parts = {}


def shape(op, W, H):
    big = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(big)
    k = op[0]
    if k == "poly":
        d.polygon([(x * SS, y * SS) for x, y in op[1]], fill=255)
    elif k == "ellipse":
        _, cx, cy, rx, ry = op
        d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=255)
    elif k == "rect":
        _, x0, y0, x1, y1 = op
        d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=255)
    return np.asarray(big.resize((W, H), Image.BILINEAR)) > 127


def mask(op, C):
    k = op[0]
    if k in ("poly", "ellipse", "rect"):
        return shape(op, C.W, C.H)
    if k == "hsv":
        _, h0, h1, s0, s1, v0, v1 = op
        h, s, v = C.hsv[:, :, 0], C.hsv[:, :, 1], C.hsv[:, :, 2]
        hm = (h >= h0) & (h <= h1) if h0 <= h1 else (h >= h0) | (h <= h1)
        return hm & (s >= s0) & (s <= s1) & (v >= v0) & (v <= v1) & C.opaque
    if k == "and":
        out = mask(op[1], C)
        for o in op[2:]:
            out = out & mask(o, C)
        return out
    if k == "grow":
        m = mask(op[1], C).astype(np.uint8); r = int(op[2])
        if r > 0:
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        elif r < 0:
            m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (-2 * r + 1, -2 * r + 1)))
        return m > 0
    if k == "or":
        out = mask(op[1], C)
        for o in op[2:]:
            out = out | mask(o, C)
        return out
    if k == "not":
        return ~mask(op[1], C)
    if k == "part":
        return C.parts[op[1]].copy()
    if k == "all":
        return C.opaque.copy()
    if k == "minus":
        return mask(op[1], C)
    raise ValueError("mask op " + k)


def union(ops, C):
    pos = np.zeros((C.H, C.W), bool); neg = np.zeros((C.H, C.W), bool)
    for op in ops:
        if op[0] == "minus":
            neg |= mask(op, C)
        else:
            pos |= mask(op, C)
    return pos & ~neg


def label(parts, C):
    """every opaque pixel -> the part with the nearest seed (ties: the one in front)"""
    dark = (C.hsv[:, :, 2] < 90) & C.opaque
    dists = []
    for p in parts:
        seed = union(p["seed"], C) & C.opaque
        if not seed.any():
            raise ValueError(f"part {p['name']}: its seed covers nothing")
        k = int(p.get("ink", 0))
        if k:
            grown = cv2.dilate(seed.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))) > 0
            seed = seed | (grown & dark)
        d = cv2.distanceTransform((~seed).astype(np.uint8), cv2.DIST_L2, 5)
        dists.append(d)
    D = np.stack(dists[::-1])                       # front first: argmin keeps the front one on a tie
    lab = len(parts) - 1 - np.argmin(D, axis=0)
    lab[~C.opaque] = -1
    return islands(lab, len(parts))


def islands(lab, n, share=0.04):
    """a crumb of one part stranded inside another (a bit of outline nearer the wrong seed) goes to the part round it"""
    ring_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for _ in range(2):
        for i in range(n):
            m = (lab == i).astype(np.uint8)
            k, cc, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
            if k <= 2:
                continue
            big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            top = st[big, cv2.CC_STAT_AREA]
            for j in range(1, k):
                if j == big or st[j, cv2.CC_STAT_AREA] > top * share:
                    continue
                isl = cc == j
                ring = (cv2.dilate(isl.astype(np.uint8), ring_k) > 0) & ~isl
                near = lab[ring]
                near = near[(near >= 0) & (near != i)]
                if len(near):
                    lab[isl] = np.bincount(near).argmax()
    return lab


def fill_part(rgba_part, ops, C, ink_px=9, paint=None, source=None):
    """paint the part on where `ops` say (where it has no pixels of its own). An op ("and", shape, clip) paints the
    shape's piece inside clip, and its ink edge follows the SHAPE's outline only (not the clip's: that is inside it)"""
    region = union(ops, C)
    shapes = np.zeros_like(region)
    for op in ops:
        shapes |= mask(op[1] if op[0] == "and" else op, C)
    al = rgba_part[:, :, 3]
    own = al > 200
    hole = region & ~own
    if not hole.any():
        return rgba_part
    out = rgba_part.copy()
    if paint is not None:
        out[hole, :3] = paint
    else:
        src = np.ascontiguousarray(rgba_part[:, :, :3][:, :, ::-1])
        # paint from its own light colours only: the ink and the sticker edge round the hole would smear in
        known = own & (C.hsv[:, :, 2] > 110)
        if source is not None:
            known &= union(source, C)
        bad = (~known).astype(np.uint8) * 255
        filled = cv2.inpaint(src, bad, 9, cv2.INPAINT_TELEA)[:, :, ::-1]
        out[hole, :3] = filled[hole]
    out[hole, 3] = 255
    if ink_px:
        # an ink edge round the painted shape, where it does not run on into the part's own picture
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ink_px + 1, 2 * ink_px + 1))
        inner = cv2.erode(shapes.astype(np.uint8), k) > 0
        edge = shapes & ~inner & hole
        out[edge, :3] = (22, 18, 26)
    return out


def main(sid):
    spec = load_spec(sid)
    srcs = dict(getattr(spec, "SRC", {}))
    srcs.setdefault("art", f"art/v19/icons/{sid}.png")
    pics = {k: np.asarray(Image.open(os.path.join(ROOT_DIR, v)).convert("RGBA")).copy() for k, v in srcs.items()
            if os.path.exists(os.path.join(ROOT_DIR, v))}
    first = next(iter(pics.values()))
    H, W = first.shape[:2]
    out_dir = os.path.join(ROOT_DIR, "art", "v19", "parts", sid)
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if f.endswith(".png"):
            os.remove(os.path.join(out_dir, f))
    cut = {}
    used = set()
    for key, rgba in pics.items():
        ps = [p for p in spec.PARTS if p.get("src", "art") == key]
        if not ps:
            continue
        used.add(key)
        C = Ctx(rgba)
        lab = label(ps, C)
        for i, p in enumerate(ps):
            C.parts[p["name"]] = (lab == i) & C.opaque
        for p in ps:
            a = rgba.copy()
            a[:, :, 3] = np.where(C.parts[p["name"]], rgba[:, :, 3], 0)
            if p.get("fill"):
                a = fill_part(a, p["fill"], C, p.get("fill_ink", 9), p.get("paint"), p.get("fill_from"))
            a[a[:, :, 3] == 0, :3] = 0
            cut[p["name"]] = a
    rows = []
    comp = np.zeros((H, W, 4), np.float32)
    for z, p in enumerate(spec.PARTS):
        a = cut[p["name"]]
        ys, xs = np.where(a[:, :, 3] > 2)
        if not len(xs):
            raise ValueError(f"{sid}: part {p['name']} is empty")
        x0, y0, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), min(W, xs.max() + 3), min(H, ys.max() + 3)
        Image.fromarray(a[y0:y1, x0:x1], "RGBA").save(os.path.join(out_dir, p["name"] + ".png"))
        rows.append(dict(name=p["name"], file=p["name"] + ".png", rect=[int(x0), int(y0), int(x1 - x0), int(y1 - y0)],
                         pivot=[float(v) for v in p["pivot"]], parent=p.get("parent", "core"), z=z,
                         own_scale=bool(p.get("own_scale", False))))
        s = a.astype(np.float32) / 255; aa = s[:, :, 3:4]
        comp[:, :, :3] = s[:, :, :3] * aa + comp[:, :, :3] * (1 - aa)
        comp[:, :, 3:4] = aa + comp[:, :, 3:4] * (1 - aa)
    bones = [dict(name=b["name"], pivot=[float(v) for v in b["pivot"]], parent=b.get("parent", "core"))
             for b in getattr(spec, "BONES", [])]
    ref = np.zeros((H, W, 4), np.float32)
    al_all = np.zeros((H, W), bool)
    for key in ([k for k in pics if k in used]):
        a = pics[key]
        al_all |= a[:, :, 3] > 8
        s = a.astype(np.float32) / 255; aa = s[:, :, 3:4]
        ref[:, :, :3] = s[:, :, :3] * aa + ref[:, :, :3] * (1 - aa); ref[:, :, 3:4] = aa + ref[:, :, 3:4] * (1 - aa)
    ys, xs = np.where(al_all)
    doc = dict(sid=sid, size=[W, H], root=list(spec.ROOT), core=list(getattr(spec, "CORE", (W / 2, H / 2))),
               bbox=[int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)], parts=rows, bones=bones)
    json.dump(doc, open(os.path.join(out_dir, "parts.json"), "w"), indent=1)
    vis = ref[:, :, 3] > .05
    err = float(np.abs(comp - ref)[vis].mean() * 255)
    qa = os.path.join(ROOT_DIR, "art", "v19", "qa"); os.makedirs(qa, exist_ok=True)
    T = 300
    tiles = [("art", Image.fromarray((ref * 255).astype(np.uint8), "RGBA")),
             ("parts", Image.fromarray((comp * 255).astype(np.uint8), "RGBA"))]
    rng = np.random.default_rng(3)
    lab_img = np.zeros((H, W, 4), np.uint8)
    for r in rows:
        m = cut[r["name"]][:, :, 3] > 100
        lab_img[m, :3] = rng.integers(60, 255, 3); lab_img[m, 3] = 255
    tiles.append(("cut", Image.fromarray(lab_img, "RGBA")))
    tiles += [(r["name"], Image.open(os.path.join(out_dir, r["file"]))) for r in rows]
    cols = min(6, len(tiles)); nrow = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (T * cols, (T + 18) * nrow), (60, 44, 40, 255)); d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(tiles):
        t = im.copy(); t.thumbnail((T - 8, T - 8))
        x, y = (i % cols) * T, (i // cols) * (T + 18)
        sheet.alpha_composite(t, (x + 4 + (T - 8 - t.width) // 2, y + 4 + (T - 8 - t.height) // 2))
        d.text((x + 6, y + T + 2), name, fill=(255, 230, 120, 255))
    sheet.save(os.path.join(qa, sid + "_parts.png"))
    print(f"{sid}: {len(rows)} parts, rest vs art {err:.2f}/255")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)
