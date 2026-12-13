"""How the weight of a lookup table sits on its books: most-drawn books, crowded payouts, quantiles.
    python lutbooks.py <dir with lookUpTable_<mode>_0.csv> [mode ...]"""
import sys
from collections import Counter, defaultdict
d = sys.argv[1]
for mode in sys.argv[2:] or ("base", "bonus", "christmas", "extremebonus", "miracle"):
    rows = [tuple(int(x) for x in l.split(",")) for l in open(f"{d}/lookUpTable_{mode}_0.csv") if l.strip()]
    W = sum(w for _, w, _ in rows)
    cnt = Counter(p for _, _, p in rows)
    wsum = defaultdict(int)
    for i, w, p in rows: wsum[p] += w
    top = sorted(rows, key=lambda r: -r[1])[:5]
    print(f"{mode}: {len(rows):,} books, {len(cnt):,} distinct payouts, {sum(1 for v in cnt.values() if v == 1):,} reached by one book; rtp {sum(w * p for _, w, p in rows) / W / 100:.4f}x")
    print("   heaviest books: " + "; ".join(f"id {i} {p/100:g}x 1 in {W/w:,.0f} ({cnt[p]} books pay it)" for i, w, p in top))
    tp = sorted(wsum.items(), key=lambda x: -x[1])[:6]
    print("   heaviest payouts: " + "; ".join(f"{p/100:g}x {w/W:.2%} over {cnt[p]} books" for p, w in tp))
    srt = sorted(wsum.items()); acc = 0; qs = [0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 0.999]; out = []
    for p, w in srt:
        acc += w / W
        while qs and acc >= qs[0]:
            out.append(f"q{qs.pop(0):g}={p/100:g}x")
    pool = sorted(p for _, _, p in rows)
    print("   weighted: " + " ".join(out))
    print("   pool:     " + " ".join(f"q{q:g}={pool[min(len(pool) - 1, int(q * len(pool)))]/100:g}x" for q in (0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 0.999)) + f"  mean {sum(pool)/len(pool)/100:.1f}x")
