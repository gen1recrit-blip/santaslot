#!/usr/bin/env python3
"""The total win screen's scene (owner, 2026-12-21): the OpenArt eruption of the volcano (Wan 2.7, from the empty beach),
with the parrot from his party clip (drink down, both wings up) laid in for the first three seconds and his standing
sway after it. Outputs erupt.mp4 (1080p) and erupt_720.mp4 at 24 fps."""
import cv2, numpy as np, subprocess
W, H = 1920, 1080
def frames(p):
    c = cv2.VideoCapture(p); o = []
    while True:
        ok, f = c.read()
        if not ok: break
        o.append(f if f.shape[:2] == (H, W) else cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
    return o, c.get(cv2.CAP_PROP_FPS) or 24
er, efps = frames('/home/claude/work/fix/erupt/raw.mp4')
party, pfps = frames('/home/claude/work/fix/wan/party.mp4')
sway, sfps = frames('/home/claude/work/fix/vid2/dance.mp4')
plate = cv2.imread('/home/claude/work/fix/bg2/plate.png')
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); k9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); k61 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))
def matte(f, prev):
    d = cv2.absdiff(f, plate).astype(np.uint16).sum(2)
    hard = (d > 46).astype(np.uint8); hard[:, :1100] = 0
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, k3); hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, k9)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    keep = np.zeros_like(hard); zone = cv2.dilate(prev, k61) if prev is not None else None
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 900: continue
        m = lab == i
        if zone is None:
            if st[i, cv2.CC_STAT_AREA] > 40000: keep[m] = 1
        elif (zone[m] > 0).mean() > 0.6: keep[m] = 1
    inv = 1 - keep; ff = inv.copy(); mm = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, mm, (0, 0), 0); keep = keep | ff
    near = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    soft = np.clip((d.astype(np.float32) - 14) / 40, 0, 1) * near
    return np.clip(np.maximum(cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2) * 1.15, soft), 0, 1), keep
N = int(round(len(er) * 24 / efps))                    # the eruption's length at 24 fps
P = int(round(len(party) * 24 / pfps))                 # the party's length
enc = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-an', *vf,
                         '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '24', out], stdin=subprocess.PIPE)
       for out, vf, crf in (('/home/claude/work/fix/erupt/erupt.mp4', [], '22'), ('/home/claude/work/fix/erupt/erupt_720.mp4', ['-vf', 'scale=1280:720:flags=lanczos'], '24'))]
prevP = prevS = None; lastP = lastS = -1; aP = aS = None
for i in range(N):
    bg = er[min(int(round(i * efps / 24)), len(er) - 1)].astype(np.float32)
    if i < P:
        j = min(int(round(i * pfps / 24)), len(party) - 1)
        for q in range(lastP + 1, j + 1): aP, prevP = matte(party[q], prevP)
        lastP = j; src, a = party[j], aP
    else:
        j = (i - P) % len(sway)
        aS, prevS = matte(sway[j], prevS if j else None); src, a = sway[j], aS
    a3 = a[..., None]; o = (src.astype(np.float32) * a3 + bg * (1 - a3)).astype(np.uint8)
    for e in enc: e.stdin.write(o.tobytes())
    if i in (20, 50, 100): cv2.imwrite(f'/home/claude/work/fix/erupt/chk_{i}.jpg', cv2.resize(o, (960, 540)))
for e in enc: e.stdin.close(); e.wait()
print('frames', N, 'party', P)
