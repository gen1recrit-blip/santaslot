#!/usr/bin/env python3
"""Squawk Rock effect sprites, cut from the OpenArt sheets (golden coconut set, sand set, lava texture)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from keylib import *
A = '/home/claude/work/fix/art'; O = '/home/claude/work/fix/out/symfx'; PX = 256   # px for one cell
os.makedirs(O, exist_ok=True)
info = {}
def rows(boxes, nrow):
    boxes = sorted(boxes, key=lambda b: b[1]); per = len(boxes) // nrow
    return [sorted(boxes[i * per:(i + 1) * per], key=lambda b: b[0]) for i in range(nrow)]
def save(name, rgba, wcells, extra=None):
    rgba = trim(rgba, 3); w = round(wcells * PX); h = round(rgba.shape[0] * w / rgba.shape[1])
    pre = rgba.astype(np.float32); pre[..., :3] *= pre[..., 3:4] / 255
    r = cv2.resize(pre, (w, h), interpolation=cv2.INTER_AREA); a = r[..., 3:4]
    out = np.dstack([np.where(a > 0, r[..., :3] / np.maximum(a, 1) * 255, 0), a]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).save(f'{O}/{name}.webp', quality=90, method=6)
    info[name] = {'w': round(w / PX, 4), 'h': round(h / PX, 4)}
    if extra: info[name].update(extra)
    return out

# golden coconut set
cf = key_green(A + '/cannonfx.jpg'); bx = rows(comps(cf, 4000, 8, 70), 2); print('cannonfx', [len(r) for r in bx])
cut = lambda im, b: im[b[1]:b[3], b[0]:b[2]]
save('gcoco', cut(cf, bx[0][0]), 0.40)
save('ghalves', cut(cf, bx[0][1]), 0.70)
cs = key_green(A + '/cannonfx.jpg', 6, 250, soft=True)
save('gburst', cut(cs, bx[0][2]), 1.00)
save('gbits', cut(cf, bx[1][0]), 0.52)
save('mflash', cut(cs, bx[1][2]), 0.70)

# sand set
sd = key_green(A + '/sand.jpg'); bx = rows(comps(sd, 4000, 8, 70), 2); print('sand', [len(r) for r in bx])
mound = trim(cut(sd, bx[0][0]), 3)
# the burrow hole: the dark blob near the top middle of the mound
r, g, b, a = [mound[..., i].astype(int) for i in range(4)]
dark = ((r + g + b) < 250) & (a > 200); hh, ww = dark.shape; dark[int(hh * .6):] = False; dark[:, :int(ww * .25)] = False; dark[:, int(ww * .75):] = False
n, lab, st, cen = cv2.connectedComponentsWithStats(dark.astype(np.uint8), 8); i = max(range(1, n), key=lambda i: st[i, 4])
hx, hy, hw_, hh_ = st[i, 0], st[i, 1], st[i, 2], st[i, 3]; cx, cy = hx + hw_ / 2, hy + hh_ / 2
print('mound', ww, hh, 'hole', hx, hy, hw_, hh_)
hill = save('hill', mound, 1.10, {'hole': [round(cx / ww, 4), round(cy / hh, 4)]})
# its front: everything below the hole's lower rim (the crab comes up between the two)
H, W = hill.shape[:2]; sx = W / ww; X, Y = np.meshgrid(np.arange(W), np.arange(H))
xc, yc, ax, by = (cx + 3) * sx, (cy + 3) * sx, hw_ / 2 * sx * 1.05, hh_ / 2 * sx * 1.0
rim = yc + by * np.sqrt(np.clip(1 - ((X - xc) / ax) ** 2, 0, 1)) * 0.95
front = np.clip((Y - rim) / 2.0 + 0.5, 0, 1)
lip = hill.copy(); lip[..., 3] = (lip[..., 3] * front).astype(np.uint8)
Image.fromarray(lip).save(f'{O}/hill_lip.webp', quality=90, method=6); info['hill_lip'] = dict(info['hill'])
save('sandburst', cut(sd, bx[0][1]), 1.10)
save('sandpile', cut(sd, bx[0][2]), 1.00)
for j in range(3): save(f'sclump{j + 1}', cut(sd, bx[1][j]), 0.34)

# lava for the column pour: a tall strip of the lava texture with a molten front below and a ragged tail above
lv = cv2.cvtColor(cv2.imread(A + '/lava.jpg'), cv2.COLOR_BGR2RGB)          # 756 x 1344
strip = lv[:, 268:268 + 218]                                               # one narrow stream, top to bottom: no joins
tall = cv2.resize(strip, (round(1.2 * PX), round(7.4 * PX)), interpolation=cv2.INTER_CUBIC)
H, W = tall.shape[:2]; x = np.arange(W) / W
def edge(seed, depth):
    rs = np.random.RandomState(seed); e = np.zeros(W)
    for f, amp in ((1, .45), (2, .3), (3.7, .18), (6.3, .12)): e += amp * np.sin(2 * np.pi * (f * x + rs.rand()))
    e = (e - e.min()) / (e.max() - e.min())
    return e * depth
bot = H - 4 - edge(3, 0.42 * PX); top = 4 + edge(8, 0.55 * PX)        # px rows where the lava ends / starts in each column
Y = np.arange(H)[:, None]
al = np.clip((bot[None, :] - Y) / 2.5, 0, 1) * np.clip((Y - top[None, :]) / 2.5, 0, 1)
# a bright rim along the leading front, so it reads as molten
glow = np.clip(1 - (bot[None, :] - Y) / (0.16 * PX), 0, 1) ** 1.5
rgb = tall.astype(np.float32); rgb = rgb + glow[..., None] * np.float32([70, 60, 10]) * (al[..., None] > 0)
# sides: a darker crust edge so the stream has thickness
side = np.minimum(np.arange(W), W - 1 - np.arange(W)) / (0.09 * W); side = np.clip(side, 0, 1)[None, :, None]
rgb = rgb * (0.55 + 0.45 * side)
out = np.dstack([rgb.clip(0, 255), al * 255]).astype(np.uint8)
Image.fromarray(out).save(f'{O}/lavaflow.webp', quality=84, method=6); info['lavaflow'] = {'w': round(W / PX, 4), 'h': round(H / PX, 4)}
json.dump(info, open(O + '/_sprites.json', 'w'), indent=1); print(json.dumps(info))
for n in info: print(n, os.path.getsize(f'{O}/{n}.webp'))
