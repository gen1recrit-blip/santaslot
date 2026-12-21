#!/usr/bin/env python3
"""The Lava Flow's pour, second design (owner, 2026-12-20: "i dont like how this looks come up with a new design for it"):
cartoon pieces painted by OpenArt in the lava symbol's own style - a stream, the round drop at its front, a pool that
fills a cell, a splash, droplets - cut from the sheet."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from keylib import *
A = '/home/claude/work/fix/art'; O = '/home/claude/work/fix/out/symfx'; PX = 256
info = json.load(open(O + '/_sprites.json'))
sh = key_green(A + '/lava2.jpg')
bx = comps(sh, 3000, 8, 44); print(len(bx), bx)
def pick(x0, y0, x1, y1): return [b for b in bx if x0 <= (b[0] + b[2]) / 2 <= x1 and y0 <= (b[1] + b[3]) / 2 <= y1]
cut = lambda b: sh[b[1]:b[3], b[0]:b[2]]
def save(name, rgba, wcells, hcells=None):
    w = round(wcells * PX); h = round(rgba.shape[0] * w / rgba.shape[1]) if hcells is None else round(hcells * PX)
    pre = rgba.astype(np.float32); pre[..., :3] *= pre[..., 3:4] / 255
    r = cv2.resize(pre, (w, h), interpolation=cv2.INTER_AREA); a = r[..., 3:4]
    out = np.dstack([np.where(a > 0, r[..., :3] / np.maximum(a, 1) * 255, 0), a]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).save(f'{O}/{name}.webp', quality=90, method=6); info[name] = {'w': round(w / PX, 4), 'h': round(h / PX, 4)}; return out
stream = trim(cut(pick(0, 0, 800, 1664)[0]), 0)
# the stream, long: its picture three times over, each join cross-faded; a rounded tail at the top
seg = stream[20:-20]; H0, W0 = seg.shape[:2]; X = 70
parts = [seg.astype(np.float32)]
for _ in range(2):
    prev = parts[-1]; nxt = seg.astype(np.float32).copy(); t = np.linspace(0, 1, X)[:, None, None]
    prev[-X:] = prev[-X:] * (1 - t) + nxt[:X] * t; parts.append(nxt[X:])
tall = np.vstack(parts)
Ht = tall.shape[0]; Y = np.arange(Ht)[:, None]; Xc = np.arange(W0)[None, :]
cap = 0.55 * W0; r2 = ((Xc - W0 / 2) / (W0 / 2)) ** 2
edge = cap * (1 - np.sqrt(np.clip(1 - r2, 0, 1)))          # the top end rounded off, like the last of a pour
tall[..., 3] *= np.clip((Y - edge) / 3, 0, 1)
save('lstream', tall.clip(0, 255).astype(np.uint8), 0.58, 7.6)
save('lhead', trim(cut(pick(800, 0, 1600, 900)[0]), 2), 0.80)
save('lpool', trim(cut(pick(1600, 0, 2496, 900)[0]), 2), 1.06)
sp = pick(700, 900, 1700, 1664); x0 = min(b[0] for b in sp); y0 = min(b[1] for b in sp); x1 = max(b[2] for b in sp); y1 = max(b[3] for b in sp)
save('lsplash', trim(sh[y0:y1, x0:x1], 2), 1.05)
dr = sorted(pick(1700, 900, 2496, 1664), key=lambda b: b[0])
for i, b in enumerate(dr[:3]): save(f'lavadrop{i + 1}', trim(cut(b), 2), 0.2 if i else 0.24)
for n in ('lavaflow',): info.pop(n, None)
json.dump(info, open(O + '/_sprites.json', 'w'), indent=1); print({k: v for k, v in info.items() if k[0] == 'l'})
