import sys, json, numpy as np
from mlib import *
key, bpm, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
y, m, bt, rms, info, top = candidates(key, bpm, lo, hi, top=int(sys.argv[5]) if len(sys.argv) > 5 else 8)
print(json.dumps(info))
# loudness by 4-beat block, to see intros / outros / changes
blk = []
for k in range(0, len(bt) - 4, 4):
    a, b = int(bt[k] * SRA / 512), int(bt[k + 4] * SRA / 512); blk.append(20 * np.log10(rms[a:b].mean() + 1e-9))
print("level per 4 beats (dB):", " ".join(f"{v:.0f}" for v in blk))
print("silence at start: %.2fs, at end: %.2fs" % (np.argmax(np.abs(y.mean(1)) > 10 ** (-50 / 20)) / SR, np.argmax(np.abs(y.mean(1))[::-1] > 10 ** (-50 / 20)) / SR))
for r in top: print(r)
