"""python tools/rig/grid.py <SID> [<SID> ...] -> art/v19/qa/grid_<SID>.png: the picture with a labelled 64 px grid
(canvas px of the 1024 picture), for reading cut lines and pivots off it"""
import os, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for sid in sys.argv[1:]:
    src = os.path.join(ROOT, "art", "v19", "icons", sid + ".png")
    im = Image.open(src).convert("RGBA")
    S = 704; k = S / 1024
    bg = Image.new("RGBA", (S + 40, S + 40), (90, 70, 60, 255))
    t = im.resize((S, S), Image.LANCZOS)
    bg.alpha_composite(t, (30, 30))
    d = ImageDraw.Draw(bg)
    for v in range(0, 1025, 64):
        p = 30 + v * k
        col = (0, 255, 255, 150) if v % 256 else (255, 255, 0, 220)
        d.line([(p, 30), (p, 30 + S)], fill=col, width=1)
        d.line([(30, p), (30 + S, p)], fill=col, width=1)
        if v % 128 == 0:
            d.text((p - 8, 14), str(v), fill=(255, 255, 255, 255))
            d.text((0, p - 5), str(v), fill=(255, 255, 255, 255))
    bg.save(os.path.join(ROOT, "art", "v19", "qa", f"grid_{sid}.png"))
