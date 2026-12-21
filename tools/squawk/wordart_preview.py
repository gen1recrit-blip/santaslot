#!/usr/bin/env python3
"""Preview of the word-art shine: a heat wave runs through the lava cracks left to right, then the whole word glows
and settles back - the same timing the game uses (CSS in index.html, .wa-hot)."""
import cv2, numpy as np, subprocess, sys, math
stem, out = sys.argv[1], sys.argv[2]
def rd(p):
    x = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); return x[..., :3], x[..., 3:] / 255
base, ba = rd(f'{stem}.webp'); hot, ha = rd(f'{stem}_hot.webp')
H, W = 720, 1280
bg = cv2.imread('/home/claude/santaslot/tools/squawk/media/background.jpg'); bg = cv2.resize(bg, (W, H)).astype(np.float32) * .6
s = min(1100 / base.shape[1], 300 / base.shape[0]); bw, bh = int(base.shape[1] * s), int(base.shape[0] * s)
base = cv2.resize(base, (bw, bh)); ba = cv2.resize(ba, (bw, bh))[..., None]; hot = cv2.resize(hot, (bw, bh)); ha = cv2.resize(ha, (bw, bh))[..., None]
x0, y0 = (W - bw) // 2, (H - bh) // 2 - 60
xs = np.linspace(0, 1, bw)[None, :, None]
N = 96
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for loop in range(2):
    for i in range(N):
        t = i / 30
        pop = 1 + .18 * math.exp(-((t - .15) / .12) ** 2) if t < .6 else 1          # it lands with a small pop
        wave = (t - .25) / 1.0                                                     # the heat runs across in 1 s
        band = np.exp(-((xs - wave) / .12) ** 2)
        glow = .35 + .35 * (1 + math.sin(t * 2 * math.pi / 1.6)) / 2              # then breathes
        heat = np.clip(band * 1.0 + (glow if t > 1.1 else .35 * min(1, t / .3)), 0, 1)
        f = bg.copy()
        sw, sh = int(bw * pop), int(bh * pop)
        B = cv2.resize(base, (sw, sh)); BA = cv2.resize(ba, (sw, sh))[..., None]; Hh = cv2.resize(hot, (sw, sh)); HA = cv2.resize(ha * heat, (sw, sh))[..., None]
        X0, Y0 = (W - sw) // 2, y0 + (bh - sh) // 2
        x1, y1 = max(X0, 0), max(Y0, 0); x2, y2 = min(X0 + sw, W), min(Y0 + sh, H)
        cx, cy = x1 - X0, y1 - Y0
        reg = f[y1:y2, x1:x2]
        b = B[cy:cy + y2 - y1, cx:cx + x2 - x1]; a = BA[cy:cy + y2 - y1, cx:cx + x2 - x1]
        reg = b * a + reg * (1 - a)
        hh = Hh[cy:cy + y2 - y1, cx:cx + x2 - x1]; hA = HA[cy:cy + y2 - y1, cx:cx + x2 - x1]
        reg = reg + hh * hA * .9                                                   # added light, like the symbols
        f[y1:y2, x1:x2] = reg
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
