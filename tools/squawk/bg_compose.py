#!/usr/bin/env python3
"""Squawk Rock background: the approved animated volcano loop (lava, smoke, torches, clouds) with the parrot
from each OpenArt/Kling clip laid over it. The parrot is cut out of his clip by comparing every frame with a
clean plate of the same scene (the middle value of each pixel over the flying clip, where he is away from every
spot most of the time)."""
import cv2, numpy as np, subprocess, sys, os
W, H = 1920, 1080
V3 = '/mnt/user-data/outputs/squawk/background_loop_v3.mp4'
SRC = '/home/claude/work/fix/vid2'; OUT = '/home/claude/work/fix/bg2'

def frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    return out

v3 = frames(V3); print('v3', len(v3), flush=True)
fly = frames(f'{SRC}/fly.mp4')
# Clean plate: in this flying clip he first stands his drink on the sand, so the plate is the middle value over
# the frames where he is away (92..212), and the patch of sand where the drink stands comes from the earlier clean
# plate (the same picture with nobody and nothing on that sand). 2026-12-21: that patch was first taken from the
# standing clip, whose picture has his left foot's toes in it - so the toes counted as background and were cut off
# in every clip (owner: "his left foot is cut off"). Fixed here.
plate = np.median(np.stack(fly[92:213:3]), axis=0).astype(np.uint8)
_sand = cv2.imread('/home/claude/work/fix/bg/plate.png')
_m = np.zeros((H, W), np.float32); cv2.ellipse(_m, (1522, 962), (104, 100), 0, 0, 360, 1.0, -1); _m = cv2.GaussianBlur(_m, (0, 0), 9)[..., None]
plate = (_sand.astype(np.float32) * _m + plate.astype(np.float32) * (1 - _m)).astype(np.uint8)
cv2.imwrite(f'{OUT}/plate.png', plate)
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); k9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

def matte(f):
    d = cv2.absdiff(f, plate).astype(np.uint16).sum(2)
    hard = (d > 46).astype(np.uint8)
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, k3)
    hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, k9)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    keep = np.zeros_like(hard)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 900: keep[lab == i] = 1
    # fill holes inside the bird
    inv = 1 - keep; ff = inv.copy(); m = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 0)
    keep = keep | ff
    near = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    soft = np.clip((d.astype(np.float32) - 14) / 40, 0, 1) * near      # his soft shadow on the sand, only near him
    a = np.maximum(cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2) * 1.15, soft)
    return np.clip(a, 0, 1)

def build(name, src, pad=0):
    fr = src + [src[-1]] * pad
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                            '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                            '-g', '48', f'{OUT}/parrot_{name}.mp4'], stdin=subprocess.PIPE)
    cover = 0
    for i, f in enumerate(fr):
        a = matte(f); cover = max(cover, float(a.mean()))
        b = v3[i % len(v3)]
        a3 = cv2.merge([a, a, a])
        o = (f.astype(np.float32) * a3 + b.astype(np.float32) * (1 - a3)).astype(np.uint8)
        enc.stdin.write(o.tobytes())
        if name == 'idle' and i in (0, 60): cv2.imwrite(f'{OUT}/chk_{name}_{i}.jpg', o); cv2.imwrite(f'{OUT}/chk_{name}_{i}_a.jpg', (a * 255).astype(np.uint8))
        if name == 'fly' and i in (30, 60, 110, 150, 250): cv2.imwrite(f'{OUT}/chk_{name}_{i}.jpg', o); cv2.imwrite(f'{OUT}/chk_{name}_{i}_a.jpg', (a * 255).astype(np.uint8))
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/parrot_{name}.mp4', '-vf', 'scale=1280:720:flags=lanczos', '-an', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '48', f'{OUT}/parrot_{name}_720.mp4'])
    print(name, len(fr), 'frames, widest cover', round(cover, 4), os.path.getsize(f'{OUT}/parrot_{name}.mp4'), os.path.getsize(f'{OUT}/parrot_{name}_720.mp4'), flush=True)

for nm in (sys.argv[1:] or ['idle', 'sip', 'wing', 'dance', 'fly']):
    if nm == 'fly': build('fly', fly, pad=1)
    else: build(nm, frames(f'{SRC}/{nm}.mp4'))
