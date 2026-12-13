"""Christmas Miracle's lookup table, weighted per BOOK by a closed form instead of by the Rust optimiser.

Why: the optimiser draws smooth curves over PAYOUT VALUES and splits each value's weight evenly over the
books that pay it. A quarter of the Miracle pool pays exactly 300x (one 5-cluster on x150 cells) and next to
it sit hundreds of payouts that a single book reaches (301.7x, 302.9x ...). Weighted by payout, the thousands
of 300x books are together drawn ~2% of the time and a handful of those single books ~2% EACH: v17's
published Miracle table drew one board 1 buy in 42 and half of all buys paid 301x-303x; the same optimiser
on v18's pool gave 1 in 47. Scaling every crowded payout by its book count inside the optimiser was tried
(game_optimization) and is far too slow (payouts x gaussians x scaling entries per evaluation) and still
leaves narrow peaks on single books.

So for this mode every book gets a weight that depends only on its payout, smoothly:

    max-win books (10,000x):  together  cap_rtp x cost / 10,000        (the same share the optimiser is asked for)
    every other book:         w ~ payout^-a,  a solved so the table returns exactly the mode's RTP

a = 0 would be the pool as simulated (every board equally likely); the pool returns ~1.4x the target, so a
comes out near 0.67 and leans the table toward the smaller wins, the way the optimiser does in the other
bought modes - but no board can be drawn more often than a 300x one. Run it after the optimiser (which
writes its own Miracle table first; this replaces it) and before finish_luts.py, which trims the RTP 1e-10
under the ceiling as for every mode.

    python tilt_lut.py [--mode miracle] [--dir library/publish_files] [--dry-run]
"""
import argparse
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, SDK]

from game_config import COSTS  # noqa: E402
from game_optimization import BUY_TARGETS  # noqa: E402

RTP = Fraction("0.967")
WINCAP = 1000000          # 10,000x in hundredths
TOTAL = 2**50             # the optimiser's weight sum, so every table reads alike


def tilt(payouts, cap_rtp, cost):
    """ids -> integer weights. payouts: [(id, payout in hundredths)]."""
    caps = [i for i, p in payouts if p == WINCAP]
    rest = [(i, p / 100) for i, p in payouts if p != WINCAP]
    assert caps, "no max-win book in the pool"
    assert all(v > 0 for _, v in rest), "a power tilt needs every book to pay (true for Christmas Miracle)"
    p_cap = float(cap_rtp) * cost / (WINCAP / 100)
    mean = float(RTP - cap_rtp) * cost / (1 - p_cap)      # what the other books must average
    lo, hi = -5.0, 20.0
    for _ in range(200):
        a = (lo + hi) / 2
        w = [v**-a for _, v in rest]
        if sum(x * v for x, (_, v) in zip(w, rest)) / sum(w) > mean:
            lo = a
        else:
            hi = a
    total = sum(w)
    weights = {i: max(1, round(x / total * (1 - p_cap) * TOTAL)) for x, (i, _) in zip(w, rest)}
    for i in caps:
        weights[i] = max(1, round(p_cap * TOTAL / len(caps)))
    return weights, a, mean, p_cap


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mode", default="miracle")
    ap.add_argument("--dir", default=os.path.join(HERE, "library", "publish_files"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cost = COSTS[a.mode]
    cap_rtp = Fraction(str(BUY_TARGETS[a.mode][1]))
    path = os.path.join(a.dir, f"lookUpTable_{a.mode}_0.csv")
    text = open(path, encoding="utf-8", newline="").read()
    rows = [[int(x) for x in line.split(",")] for line in text.splitlines() if line.strip()]
    old_total = sum(w for _, w, _ in rows)
    old_top = max(w for _, w, _ in rows)
    weights, power, mean, p_cap = tilt([(i, p) for i, _, p in rows], cap_rtp, cost)
    new = [(i, weights[i], p) for i, _, p in rows]
    total = sum(w for _, w, _ in new)
    rtp = Fraction(sum(w * p for _, w, p in new), total * 100) / Fraction(cost)
    top = max(new, key=lambda r: r[1])
    pool_mean = sum(p for _, _, p in rows if p != WINCAP) / sum(1 for _, _, p in rows if p != WINCAP) / 100
    print(f"{a.mode}: {len(rows):,} books ({sum(1 for _, _, p in rows if p == WINCAP):,} at the max win, together "
          f"1 in {1 / p_cap:,.0f}); the others average {pool_mean:.2f}x as simulated, asked {mean:.2f}x: w ~ payout^-{power:.6f}")
    print(f"  rtp {float(rtp):.12f}; most-drawn book id {top[0]} ({top[2] / 100:g}x) 1 in {total / top[1]:,.0f} "
          f"(the table it replaces: 1 in {old_total / old_top:,.0f}); weight sum {total}")
    if a.dry_run:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(f"{i},{w},{p}" for i, w, p in new) + ("\n" if text.endswith("\n") else ""))
    print(f"  wrote {path}")


if __name__ == "__main__":
    main()
