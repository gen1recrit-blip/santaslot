# every bar-to-bar loop of the given lengths, ranked by how alike all the layers are after the join (and before it)
import sys
from mlib import *
key, bpm, lens = sys.argv[1], float(sys.argv[2]), [int(v) for v in sys.argv[3].split(",")]
y = load(key); m, oenv, tempo, bt = beats(y, bpm); ph, _, _ = downbeat_phase(m, bt); per = float(np.median(np.diff(bt))); mono = y.mean(1)
rows = []
nb = (len(bt) - ph) // 4
for A in range(2, nb):
    for L in lens:
        B = A + L
        if B >= nb - 1: continue
        a, b = int(bt[ph + 4 * (A - 1)] * SR), int(bt[ph + 4 * (B - 1)] * SR)
        d = layer_diff(mono, a, b, per)
        if not d["pre"] or not d["post"]: continue
        rows.append((A, B, L, d["pre"], d["post"], max(d["post"][1:]), max(d["pre"][1:])))
print(key, "per-bar seconds %.3f" % (per * 4), "bars in take", nb)
print(" best joins by AFTER-the-join likeness (start mode):")
for r in sorted(rows, key=lambda r: r[5])[:10]: print("   bar %3d -> %3d (%2d bars)  pre %s  post %s" % r[:5])
print(" best joins by BEFORE-the-join likeness (end mode):")
for r in sorted(rows, key=lambda r: r[6])[:10]: print("   bar %3d -> %3d (%2d bars)  pre %s  post %s" % r[:5])
print(" best both:")
for r in sorted(rows, key=lambda r: max(r[5], r[6]))[:10]: print("   bar %3d -> %3d (%2d bars)  pre %s  post %s" % r[:5])
