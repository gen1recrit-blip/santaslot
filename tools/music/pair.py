import sys
from mlib import *
key, bpm = sys.argv[1], float(sys.argv[2])
y, m, bt, rms, info, top = candidates(key, bpm, 5, 200, top=100000, every=16)
ph = info["phase"]; want = [tuple(map(int, p.split("-"))) for p in sys.argv[3:]]
D = {((r["i"] - ph) // 4 + 1, (r["j"] - ph) // 4 + 1): r for r in top if r["down"]}
for w in want:
    r = D.get(w)
    print(key, w, "none" if not r else f"a={r['a']:.2f} b={r['b']:.2f} dur={r['dur']:.1f}s mel={r['mel']:.3f} chroma={r['chroma']:.3f} dE={r['dE']:.2f} score={float(r['score']):.3f}")
