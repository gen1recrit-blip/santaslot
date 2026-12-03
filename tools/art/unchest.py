# (owner, 2026-12-03) "yes remove the chest from everything and make the gnome return on the ground and not floating just
# like the other screens": the chest (Garden Party, Full Bloom) and the wheelbarrow of gold (Mushroom Village) stood right
# where the gnome stands, so he looked as if he were standing on them. Everything the gold pass painted on the right of
# those three pictures goes back to the original painting; the gold on the left and in the middle stays.
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
A = "/home/claude/gsg2/game/frontend/assets/"
SRC = {"fillup": "r2/fillup_done.png", "zombie": "bg/done/zombie.png", "nitro": "bg/done/nitro.png"}
for n, src in SRC.items():
    cur = np.asarray(Image.open(src).convert("RGB"), np.float32); o = np.asarray(Image.open(f"bg/in_{n}.png").convert("RGB"), np.float32); H, W = cur.shape[:2]
    d = cv2.GaussianBlur(np.abs(cur - o).mean(2), (0, 0), 2); ch = d > 7
    X0 = {"fillup": .70, "zombie": .68, "nitro": .70}[n]                      # everything the gold pass painted right of here
    m = ch.copy(); m[:, : int(X0 * W)] = False; m = ndi.binary_closing(m, structure=np.ones((31, 31)))
    lab, cnt = ndi.label(ch & ~ndi.binary_dilation(m, iterations=30)); kept = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        if int((lab[sl] == i + 1).sum()) > 2500: kept.append((round((sl[1].start + sl[1].stop) / 2 / W, 3), round((sl[0].start + sl[0].stop) / 2 / H, 3), round((sl[1].stop - sl[1].start) / 2 / W, 3), round((sl[0].stop - sl[0].start) / 2 / H, 3)))
    m = cv2.GaussianBlur(ndi.binary_dilation(m, iterations=26).astype(np.float32), (0, 0), 7)[..., None]
    out = np.clip(cur * (1 - m) + o * m, 0, 255).astype(np.uint8); im = Image.fromarray(out); im.save(f"bg/done/{n}_nochest.png")
    left = np.abs(out.astype(np.float32) - o).mean(2)[:, int(.68 * W):]; print(n, "gold kept (cx, cy, half-w, half-h):", kept, "| right side now differs from the original by %.2f (max %.0f)" % (left.mean(), left.max()))
    if "--look" not in sys.argv: im.save(A + f"scene/plate_{n}.webp", "WEBP", quality=84, method=6); im.resize((1600, 900), Image.LANCZOS).save(A + f"scene/plate_{n}_m.webp", "WEBP", quality=80, method=6)
ims = [Image.open(f"bg/done/{n}_nochest.png").resize((640, 360)) for n in SRC]; sh = Image.new("RGB", (640 * 3 + 12, 360), "black")
for i, p in enumerate(ims): sh.paste(p, (i * 646, 0))
sh.save("/tmp/plates_nochest.png")
