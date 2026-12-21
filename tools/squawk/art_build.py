#!/usr/bin/env python3
"""Squawk Rock fix list: turn the OpenArt pictures into the game's files (frame, logo, bonus button, bonus buy
cards, cannon symbol cut-out, effect sprites). Nothing is drawn here: pictures are keyed off their green
background, cut apart, resized and laid out."""
import sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from keylib import *
A = '/home/claude/work/fix/art'; O = '/home/claude/work/fix/out'
os.makedirs(O + '/symfx', exist_ok=True); os.makedirs(O + '/menu', exist_ok=True)

# ---------- board frame ----------
g = key_green(A + '/frame_v3.jpg')      # the skinny lava rock frame: no flowers, no mask (owner, 2026-12-20)
IN = (396, 407, 2099, 1341)          # the frame's opening in the OpenArt picture
BAR = 86                              # its stone bar's thickness
OUTB = (247, 255, 2247, 1492)         # outer box of bars + bamboo ends

def build_frame(W, H, op, name):
    ol, ot, orr, ob = op[0] * W, op[1] * H, op[2] * W, op[3] * H
    inn = 12.0                                    # the bar reaches this far into the opening (the 6 px gap round the grid)
    T = ol + inn                                  # so the bar is as thick as the frame's side band + that
    s = T / BAR
    m = round(0.021 * W); mb = round(0.028 * H)   # room outside the board's box for the bamboo ends
    CW, CH = W + 2 * m, H + mb
    C = 215                                       # corner tile (source px)
    sx = [OUTB[0], OUTB[0] + C, OUTB[2] - C, OUTB[2]]; sy = [OUTB[1], OUTB[1] + C, OUTB[3] - C, OUTB[3]]
    dx0 = m + ol + inn - (IN[0] - OUTB[0]) * s; dx1 = m + orr - inn + (OUTB[2] - IN[2]) * s
    dy0 = ot + inn - (IN[1] - OUTB[1]) * s;     dy1 = ob - inn + (OUTB[3] - IN[3]) * s
    dxs = [dx0, dx0 + C * s, dx1 - C * s, dx1]; dys = [dy0, dy0 + C * s, dy1 - C * s, dy1]
    mapx = np.interp(np.arange(CW), dxs, sx, left=-10, right=-10).astype(np.float32)
    mapy = np.interp(np.arange(CH), dys, sy, left=-10, right=-10).astype(np.float32)
    MX, MY = np.meshgrid(mapx, mapy)
    pre = g.astype(np.float32); pre[..., :3] *= pre[..., 3:4] / 255          # premultiplied, so edges stay clean
    out = cv2.remap(pre, MX, MY, cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = cv2.remap(pre, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = out[..., 3:4]; rgb = np.where(a > 0, out[..., :3] / np.maximum(a, 1) * 255, 0)
    res = np.dstack([rgb, a]).clip(0, 255).astype(np.uint8)
    Image.fromarray(res).save(f'{O}/{name}.webp', quality=90, method=6)
    info = {'canvas': [CW, CH], 'box': [W, H], 'margin_x': m, 'margin_bottom': mb, 'bar': round(T, 1), 'scale': round(s, 3),
            'bar_top_above_opening': round(T - inn, 1)}
    print(name, info); return res

fw = build_frame(2340, 1757, [0.0241, 0.19092, 0.97565, 0.96761], 'frame_wide')
fs = build_frame(1882, 1750, [0.02455, 0.17593, 0.97553, 0.97309], 'frame_sq')

# ---------- logo (no hat, no feather) ----------
lg = trim(key_green(A + '/logo.jpg'), 10)
im = fit(lg, 1600, 600, pad=14)
c = Image.new('RGBA', (1600, 600), (0, 0, 0, 0)); c.paste(im, ((1600 - im.width) // 2, 600 - im.height - 14)); c.save(O + '/logo.webp', quality=92, method=6)
print('logo letters', im.size)

# ---------- bonus button (blank lava rock pill) ----------
bt = trim(key_green(A + '/btn.jpg'), 4)
im = fit(bt, 528, 352, pad=6)
for n in ('bonus_btn', 'bonus_btn_social'):
    c = Image.new('RGBA', (528, 352), (0, 0, 0, 0)); c.paste(im, ((528 - im.width) // 2, (352 - im.height) // 2)); c.save(f'{O}/{n}.webp', quality=92, method=6)
print('button', im.size)

# ---------- bonus buy cards ----------
def card(src, name, size, box=None):
    im = Image.open(f'{A}/{src}').convert('RGB')
    if box: im = im.crop(box)
    r = max(size[0] / im.width, size[1] / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l = (im.width - size[0]) // 2; t = (im.height - size[1]) // 2
    im.crop((l, t, l + size[0], t + size[1])).save(f'{O}/menu/{name}.webp', quality=86, method=6)
card('card_fillup.png', 'fillup', (427, 640))
card('card_premium.jpg', 'premium', (427, 640))
card('card_midnight.jpg', 'midnight', (427, 640))
card('card_nitro.jpg', 'nitro', (640, 360))
print('done')
