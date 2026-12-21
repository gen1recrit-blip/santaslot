#!/usr/bin/env python3
"""Squawk Rock parrot reactions (OpenArt, Wan 2.7 clips at 30 fps): the parrot from each clip laid over the approved
animated background at 24 fps. Only what is joined to the parrot counts as him, so lava that the clip's own
background moved is never copied in."""
import cv2, numpy as np, subprocess, sys, os
W, H = 1920, 1080
V3 = '/mnt/user-data/outputs/squawk/background_loop_v3.mp4'
SRC = '/home/claude/work/fix/wan'; OUT = '/home/claude/work/fix/wan_bg'
def frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f if f.shape[:2] == (H, W) else cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
    return out, cap.get(cv2.CAP_PROP_FPS)
v3, _ = frames(V3)
plate = cv2.imread('/home/claude/work/fix/bg2/plate.png')
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); k9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); k61 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))
def matte(f, prev):
    d = cv2.absdiff(f, plate).astype(np.uint16).sum(2)
    hard = (d > 46).astype(np.uint8)
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, k3); hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, k9)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    keep = np.zeros_like(hard); zone = cv2.dilate(prev, k61) if prev is not None else None
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 900: continue
        m = lab == i
        if zone is None:
            if st[i, cv2.CC_STAT_AREA] > 40000 and st[i, cv2.CC_STAT_LEFT] > 1100: keep[m] = 1       # the first frame: the parrot himself
        elif (zone[m] > 0).mean() > 0.6: keep[m] = 1                                                    # after that: whatever stays with him
    inv = 1 - keep; ff = inv.copy(); mm = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, mm, (0, 0), 0); keep = keep | ff
    near = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    soft = np.clip((d.astype(np.float32) - 14) / 40, 0, 1) * near
    return np.clip(np.maximum(cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2) * 1.15, soft), 0, 1), keep
REG = None   # (x0, y0) of the part of the picture the game lays over the standing parrot; set below
def build(name, reg=None):
    src, fps = frames(f'{SRC}/{name}.mp4'); n = int(round(len(src) * 24 / fps))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-an',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '24', f'{OUT}/{name}.mp4'], stdin=subprocess.PIPE)
    prev = None; cover = 0; last = -1; box = [W, H, 0, 0]; crop = None
    if reg:
        x0, y0 = reg; cw, ch = W - x0, H - y0
        crop = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw}x{ch}', '-r', '24', '-i', '-', '-an', *vf,
                                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '24', f'{OUT}/react_{name}{suf}.mp4'], stdin=subprocess.PIPE)
                for suf, vf in (('', []), ('_720', ['-vf', f'scale={int(cw * 2 / 3) // 2 * 2}:{int(ch * 2 / 3) // 2 * 2}:flags=lanczos']))]
    for i in range(n):
        j = min(int(round(i * fps / 24)), len(src) - 1)
        for q in range(last + 1, j + 1): a, prev = matte(src[q], prev)       # every clip frame is followed, so he is never lost
        last = j; cover = max(cover, float(a.mean()))
        a3 = a[..., None]; o = src[j].astype(np.float32) * a3 + v3[i % len(v3)].astype(np.float32) * (1 - a3)
        o8 = o.astype(np.uint8); enc.stdin.write(o8.tobytes())
        ys, xs = np.where(a > 0.02); box = [min(box[0], int(xs.min())), min(box[1], int(ys.min())), max(box[2], int(xs.max())), max(box[3], int(ys.max()))]
        if crop:
            c = np.ascontiguousarray(o8[reg[1]:, reg[0]:])
            for e in crop: e.stdin.write(c.tobytes())
    for e in crop or []: e.stdin.close(); e.wait()
    enc.stdin.close(); enc.wait(); print(name, 'box', box, end=' '); print(name, len(src), 'clip frames at', fps, '->', n, 'frames, widest cover', round(cover, 4), os.path.getsize(f'{OUT}/{name}.mp4'), flush=True)
args = sys.argv[1:]; reg = None
if args and args[0].startswith('--reg='): reg = tuple(int(v) for v in args[0][6:].split(',')); args = args[1:]
for nm in args: build(nm, reg)
