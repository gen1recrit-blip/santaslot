"""The v19 symbol pictures, chosen from the OpenRouter output (art/v19/raw) and laid on one canvas each.

    python tools/rig/prep.py            -> art/v19/icons/<SID>.png (1024 x 1024, transparent) + art/v19/qa/icons.png

Each picture is cleaned (the model's faint alpha haze over the whole canvas dropped, only the sticker's own
antialiased edge kept), cropped to what it draws and fitted into the box: its longer side FIT of the canvas, centred
(a little low where it has a tall top, so it sits in its well). The scatters are two pictures each: the rounded box
and the lettering that jumps out of it, laid on the same canvas (<SID>_box.png, <SID>_letters.png) and together
(<SID>.png, the flat icon).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "art", "v19", "raw")
OUT = os.path.join(ROOT, "art", "v19", "icons")
N = 1024
# sid -> (raw file, longer side as a share of the canvas, centre y as a share)
PICK = {
    "H1": ("H1_a.png", .92, .5),   # Santa's Sack (2026-12-17: redrawn in the shared style too)
    "H2": ("anchor_H2_a.png", .92, .5), "H3": ("H3_a.png", .93, .5), "H4": ("H4_a.png", .93, .5),
    "H6": ("H6_a.png", .92, .5), "H7": ("H7_a.png", .92, .5),
    "L6": ("L6_a.png", .9, .5), "L7": ("anchor_L7_b.png", .88, .5), "L8": ("L8_a.png", .9, .5),
    "L9": ("L9_a.png", .9, .5), "L10": ("L10_a.png", .9, .5),
    "M": ("M_a.png", .9, .52),
}
SCAT = {  # sid -> (box file, box side share, letters file, letters width share, letters centre y share)
    "BS": ("BS_box_a.png", .95, "BS_letters_a.png", .72, .56),
    "ES": ("ES_box_a.png", .95, "ES_letters_a.png", .76, .54),
    # the Wild (owner, 2026-12-17: "get rid of the star ... make it say wild in a box like the FS and XFS"): a gold box
    # wrapped in Christmas lights, red velvet inside, and the gold letters W I L D that jump out of it
    "W": ("W_box_a.png", .95, "W_letters_b.png", .8, .55),
}


def clean(im):
    a = np.asarray(im.convert("RGBA")).copy()
    al = a[:, :, 3]
    solid = (al > 24).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    big = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > solid.sum() * 0.002]
    keep = np.isin(lab, big).astype(np.uint8)
    keep = cv2.dilate(keep, np.ones((7, 7), np.uint8)) > 0
    a[:, :, 3] = np.where(keep, al, 0)
    a[a[:, :, 3] == 0, :3] = 0
    return Image.fromarray(a, "RGBA")


def crop(im):
    al = np.asarray(im)[:, :, 3]
    ys, xs = np.where(al > 8)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def fit(im, side=None, width=None):
    w, h = im.size
    k = (side * N / max(w, h)) if side else (width * N / w)
    return im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)


def place(im, cy=.5):
    c = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    x = (N - im.width) // 2
    y = int(round(cy * N - im.height / 2))
    y = max(0, min(N - im.height, y))
    c.alpha_composite(im, (x, y))
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])   # python tools/rig/prep.py H1   writes just those (the sheet still shows them all)
    done = []
    for sid, (f, side, cy) in PICK.items():
        if only and sid not in only:
            done.append(sid); continue
        im = place(fit(crop(clean(Image.open(os.path.join(RAW, f)))), side=side), cy)
        im.save(os.path.join(OUT, sid + ".png")); done.append(sid)
    for sid, (bf, bs, lf, lw, ly) in SCAT.items():
        if only and sid not in only:
            done.append(sid); continue
        box = place(fit(crop(clean(Image.open(os.path.join(RAW, bf)))), side=bs), .5)
        let = place(fit(crop(clean(Image.open(os.path.join(RAW, lf)))), width=lw), ly)
        box.save(os.path.join(OUT, sid + "_box.png")); let.save(os.path.join(OUT, sid + "_letters.png"))
        both = box.copy(); both.alpha_composite(let)
        both.save(os.path.join(OUT, sid + ".png")); done.append(sid)
    # a look at them all on the board's dark wells
    T = 256
    rows = -(-len(done) // 7)
    sheet = Image.new("RGB", (T * 7, (T + 10) * rows), (52, 36, 28)); d = ImageDraw.Draw(sheet)
    for i, sid in enumerate(done):
        x, y = (i % 7) * T, (i // 7) * (T + 10)
        d.rounded_rectangle([x + 3, y + 3, x + T - 3, y + T - 3], 14, fill=(38, 26, 20))
        t = Image.open(os.path.join(OUT, sid + ".png")); t.thumbnail((T - 24, T - 24))
        sheet.paste(t, (x + (T - t.width) // 2, y + (T - t.height) // 2), t)
    os.makedirs(os.path.join(ROOT, "art", "v19", "qa"), exist_ok=True)
    sheet.save(os.path.join(ROOT, "art", "v19", "qa", "icons.png"))
    print(len(done), "icons ->", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
