"""Play the baked clips the way the game draws them, for looking at (v19 symbols).

    python tools/rig/qa.py <SID> [clip ...]   -> art/v19/qa/<SID>/<clip>_sheet.jpg (every other frame), <clip>.webp (playing)

The tracks are blended exactly as the game blends them (front/index.html brigDec / brigLerp / brigTrack: a matrix
decomposed into scale, turn and skew and blended part by part), the effects show only through their life, and the
flash brightens and warms the symbol with a gold glow round it. Drawn on a dark well, the symbol's box outlined.
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRIG = os.path.join(ROOT, "front", "assets", "brig")
S = 2.4          # px per rig unit
PAD = 45         # rig units round the box


def dec(m):
    r0x, r0y, r1x, r1y, tx, ty = m
    s0, s1 = math.hypot(r0x, r0y), math.hypot(r1x, r1y)
    if r0x * r1y - r0y * r1x < 0:
        if r0x < r1y: s0 = -s0
        else: s1 = -s1
    if s0: r0x /= s0; r0y /= s0
    if s1: r1x /= s1; r1y /= s1
    a = math.atan2(r0y, r0x)
    if a:
        sn, cs, m11, m12, m21, m22 = -r0y, r0x, r0x, r0y, r1x, r1y
        r0x = cs * m11 + sn * m21; r0y = cs * m12 + sn * m22; r1x = -sn * m11 + cs * m21; r1y = -sn * m12 + cs * m22
    return dict(tx=tx, ty=ty, s0=s0, s1=s1, a=a * 180 / math.pi, m11=r0x, m12=r0y, m21=r1x, m22=r1y)


def lerp(A, B, q):
    As0, As1, Aa, Ba = A["s0"], A["s1"], A["a"], B["a"]
    if (As0 < 0 and B["s1"] < 0) or (As1 < 0 and B["s0"] < 0):
        As0, As1 = -As0, -As1; Aa += 180 if Aa < 0 else -180
    if not Aa: Aa = 360
    if not Ba: Ba = 360
    if abs(Aa - Ba) > 180:
        if Aa > Ba: Aa -= 360
        else: Ba -= 360
    L = lambda x, y: x + (y - x) * q
    s0, s1 = L(As0, B["s0"]), L(As1, B["s1"])
    r = L(Aa, Ba) * math.pi / 180; c, sn = math.cos(r), math.sin(r)
    k0x, k0y = L(A["m11"], B["m11"]) * s0, L(A["m12"], B["m12"]) * s0
    k1x, k1y = L(A["m21"], B["m21"]) * s1, L(A["m22"], B["m22"]) * s1
    return [c * k0x - sn * k0y, sn * k0x + c * k0y, c * k1x - sn * k1y, sn * k1x + c * k1y, L(A["tx"], B["tx"]), L(A["ty"], B["ty"])]


def track(rows, span, loop, with_o=True):
    if not rows:
        return None
    ks = [dict(f=min(span, r[0]), m=r[1:7], o=r[7] if with_o else 1) for r in rows]
    if ks[0]["f"] > 0: ks.insert(0, dict(ks[0], f=0))
    if loop: ks.append(dict(ks[0], f=span))
    elif ks[-1]["f"] < span: ks.append(dict(ks[-1], f=span))
    for k in ks: k["d"] = dec(k["m"])
    return ks


def at(ks, F):
    if F >= ks[-1]["f"]:
        return ks[-1]["m"], ks[-1]["o"]
    if F <= ks[0]["f"]:
        return ks[0]["m"], ks[0]["o"]
    i = max(j for j in range(len(ks)) if ks[j]["f"] <= F)
    a, b = ks[i], ks[i + 1]
    if b["f"] == a["f"]:
        return b["m"], b["o"]
    q = (F - a["f"]) / (b["f"] - a["f"])
    return lerp(a["d"], b["d"], q), a["o"] + (b["o"] - a["o"]) * q


def fx_track(e, span):
    life = [dict(f=min(span, r[0]), m=r[1:7], o=r[7]) for r in e["kf"]]
    a, b = life[0], life[-1]
    ks = [dict(f=0, m=a["m"], o=0)]
    if a["f"] - .5 > 0: ks.append(dict(f=a["f"] - .5, m=a["m"], o=0))
    ks += life
    if b["f"] + .5 < span: ks.append(dict(f=b["f"] + .5, m=b["m"], o=0))
    ks.append(dict(f=span, m=b["m"], o=0))
    for k in ks: k["d"] = dec(k["m"])
    return ks


def draw(canvas, img, m, unit_per_px, opacity):
    """img (px) -> part box (units: px * unit_per_px) -> symbol (m) -> canvas (S, offset PAD)"""
    if opacity <= .003:
        return
    a, b, c, d, e, f = m
    k = unit_per_px
    # screen = S * (m * (k * p)) + S*PAD
    A = np.array([[S * a * k, S * c * k, S * (e + PAD)], [S * b * k, S * d * k, S * (f + PAD)], [0, 0, 1]])
    if abs(np.linalg.det(A[:2, :2])) < 1e-9:
        return
    inv = np.linalg.inv(A)
    layer = img.transform(canvas.size, Image.AFFINE, tuple(inv[:2].flatten()), resample=Image.BILINEAR)
    if opacity < .999:
        al = layer.getchannel("A").point(lambda v: int(v * opacity))
        layer.putalpha(al)
    canvas.alpha_composite(layer)


def main(sid, clips=None):
    doc = json.load(open(os.path.join(ROOT, "art", "v19", "clips", sid + ".json")))
    brig = json.load(open(os.path.join(BRIG, "brig.json")))
    fxpages = [Image.open(os.path.join(BRIG, "fx", p[0])).convert("RGBA") for p in brig["fxpages"]]
    sprites = {}
    pics = {p["name"]: Image.open(os.path.join(ROOT, "art", "v19", "parts", sid, p["file"])).convert("RGBA") for p in doc["parts"]}
    out = os.path.join(ROOT, "art", "v19", "qa", sid); os.makedirs(out, exist_ok=True)
    size = int((100 + 2 * PAD) * S)
    for name, c in doc["clips"].items():
        if clips and name not in clips:
            continue
        span = c["n"] if c["loop"] else c["n"] - 1
        tr = [track(k, span, c["loop"]) for k in c["kf"]]
        fxs = []
        for e in c["fx"]:
            s = brig["fxs"][e["s"]]
            if e["s"] not in sprites:
                sprites[e["s"]] = fxpages[s["pg"]].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
            at_i = next((i for i, p in enumerate(doc["parts"]) if p["z"] > e["z"]), len(doc["parts"]))
            fxs.append((at_i, e, fx_track(e, span)))
        frames = []
        for F in range(c["n"]):
            sym = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            for i, p in enumerate(doc["parts"] + [None]):
                for at_i, e, ks in fxs:
                    if at_i == i:
                        m, o = at(ks, F)
                        spr = sprites[e["s"]]
                        draw(sym, spr, m, e["w"] / spr.width, o)
                if p is None:
                    break
                if tr[i]:
                    m, o = at(tr[i], F)
                else:
                    m, o = p["m"], p["a"]
                draw(sym, pics[p["name"]], m, p["w"] / pics[p["name"]].width, o)
            fl = 0
            if c.get("flash"):
                fk = c["flash"]
                for j in range(len(fk) - 1):
                    if fk[j][0] <= F <= fk[j + 1][0]:
                        q = (F - fk[j][0]) / max(1e-6, fk[j + 1][0] - fk[j][0]); fl = fk[j][1] + (fk[j + 1][1] - fk[j][1]) * q
            bg = Image.new("RGBA", (size, size), (44, 30, 24, 255))
            d = ImageDraw.Draw(bg)
            d.rounded_rectangle([PAD * S, PAD * S, (PAD + 100) * S, (PAD + 100) * S], 10, outline=(90, 66, 52, 255), width=2)
            if fl > .01:
                glow = Image.new("RGBA", (size, size), (255, 206, 92, 0))
                glow.putalpha(sym.getchannel("A").filter(ImageFilter.GaussianBlur(10 * fl)).point(lambda v: int(v * .95 * fl)))
                bg.alpha_composite(glow)
                arr = np.asarray(sym).astype(np.float32)
                arr[:, :, :3] = np.clip(arr[:, :, :3] * (1 + .8 * fl) * np.array([1, .97, .85 + .15 * (1 - fl)]), 0, 255)
                sym = Image.fromarray(arr.astype(np.uint8), "RGBA")
            bg.alpha_composite(sym)
            frames.append(bg)
        step = 2 if c["n"] > 30 else 1
        tiles = frames[::step]
        T = 200; cols = 8
        sheet = Image.new("RGB", (cols * T, ((len(tiles) + cols - 1) // cols) * (T + 16)), (20, 14, 12))
        dd = ImageDraw.Draw(sheet)
        for i, fr in enumerate(tiles):
            t = fr.resize((T, T), Image.LANCZOS).convert("RGB")
            x, y = (i % cols) * T, (i // cols) * (T + 16)
            sheet.paste(t, (x, y)); dd.text((x + 4, y + T + 2), f"{name} {i * step}", fill=(255, 220, 120))
        sheet.save(os.path.join(out, f"{name}_sheet.jpg"), quality=88)
        frames[0].save(os.path.join(out, f"{name}.webp"), save_all=True, append_images=frames[1:],
                       duration=int(1000 / 30), loop=0, quality=80)
        print(f"  {sid}.{name}: {len(frames)} frames -> art/v19/qa/{sid}/{name}_sheet.jpg")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)
