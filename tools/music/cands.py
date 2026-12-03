import sys, json
from mlib import *
key, bpm, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
print(key, "self-likeness by bars:", structure(key, bpm))
y, m, bt, rms, info, top = candidates(key, bpm, lo, hi, top=4000, every=16)
ph = info["phase"]; rows = [r for r in top if r["down"]]
print(" phase", ph, "first downbeat", [round(float(t), 2) for t in bt[ph::4][:3]], "bpm", info["bpm_med"])
for r in rows[:int(sys.argv[5]) if len(sys.argv) > 5 else 14]:
    print(f"  bar {(r['i'] - ph) // 4 + 1:3d} -> {(r['j'] - ph) // 4 + 1:3d}  a={r['a']:7.2f} b={r['b']:7.2f} bars={r['bars']:4.0f} dur={r['dur']:5.1f}s mel={r['mel']:.3f} chroma={r['chroma']:.3f} dE={r['dE']:.2f} score={float(r['score']):.3f}")
