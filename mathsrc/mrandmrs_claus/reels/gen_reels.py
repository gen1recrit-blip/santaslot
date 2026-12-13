"""Generate the Mr. & Mrs. Claus v18 reel-strip CSVs (deterministic; stdlib only).

The v17 math's source is lost; its strips survive in the published client (front/strips.js, copied here
as v17_strips.json: STRIP_SETS, 7 reels x 120 stops). v18 keeps every one of them and changes only what
the new math needs:

    W   Star Wilds are written over card symbols (L6..L10), WILDS[strip] per reel, never next to a
        scatter (BS/ES), a Multi (M) or another wild on the strip (so never stacked), circularly.
    M   Multis per reel can be changed per strip (MULTIS[strip]; None keeps v17's): extra ones are
        written over card symbols away from scatters, Multis and wilds; surplus ones become card symbols.

Strips:
    BR0     base game                                   (v17: 4 M a reel, 1 BS a reel)
    BRE     base game with Frost Scatters (ES on reels 1, 3, 5) - forced Blizzard entries
    BRM     Christmas Miracle (no scatters)
    FR0     Snowed In free spins        (BS on reels 0, 2, 4, 6)
    FRX     Christmas Morning free spins
    FRE     The Blizzard free spins
    FRWCAP  Multi-rich free-spin strip for the wincap simulations only (built from FR0; never shipped)

Run:  python gen_reels.py
"""

import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = ("L6", "L7", "L8", "L9", "L10")
SPECIAL = ("BS", "ES", "M", "W")

# Wilds per reel (an int for every reel, or one count per reel). Tuned on the natural (unoptimised) mean
# of each bought mode against its target of cost x 0.967 (scratch tune.py, 4,000-8,000 buys each; the
# optimiser wants a pool at about 1.15-1.5 of the target). v17's strips with v17's flat cluster drops
# give Snowed In 0.97, Christmas Morning 1.19, The Blizzard 1.22, the Miracle 1.29. With Light Up:
#     wilds a reel      Snowed In   Christmas Morning   The Blizzard
#         3               1.76           1.95              1.74
#         2               1.37           1.46              1.59
#         1                -              -                1.39
#         1                -          1.43 (8,000)        1.36-1.39
# (Christmas Morning with 2 a reel measured 1.46 to 1.53 over three placements of the wilds: where a
# wild lands on the strip matters about as much there as one wild more or less.) So Snowed In keeps
# 2 a reel like the base game (3 was the first try), and Christmas Morning and The Blizzard 1 a reel:
# every cluster there lands on x5+ / x20+ values, so each extra cluster is dear. The Miracle's strip
# (2 a reel) gives 1.42. The Multi value tables and the Light Up tables are untouched.
WILDS = {"BR0": 2, "BRE": 2, "BRM": 2, "FR0": 2, "FRX": 1, "FRE": 1, "FRWCAP": 3}
# Multis per reel (None = as v17)
MULTIS = {"BR0": None, "BRE": None, "BRM": None, "FR0": None, "FRX": None, "FRE": None, "FRWCAP": 14}
SEEDS = {"BR0": 1801, "BRE": 1802, "BRM": 1803, "FR0": 1804, "FRX": 1805, "FRE": 1806, "FRWCAP": 1807}
SOURCE = {"FRWCAP": "FR0"}   # strips built from another v17 strip
DROP_SCATTERS = {"FRWCAP"}   # the wincap strip holds no scatters (no retriggers while forcing the cap)


def per_reel(count):
    return list(count) if isinstance(count, (list, tuple)) else [count] * 7


def free_card_stops(reel):
    """Stops holding a card symbol whose two neighbours (circular) are not special."""
    n = len(reel)
    return [i for i in range(n) if reel[i] in CARDS and reel[i - 1] not in SPECIAL and reel[(i + 1) % n] not in SPECIAL]


def card_for(reel, i, rng):
    """A card symbol for stop i: its neighbour's when that is a card (keeps v17's short stacks), else random."""
    n = len(reel)
    near = [reel[j % n] for j in (i - 1, i + 1) if reel[j % n] in CARDS]
    return rng.choice(near) if near else rng.choice(CARDS)


def build(name, v17):
    rng = random.Random(SEEDS[name])
    reels = [list(r) for r in v17[SOURCE.get(name, name)]]
    for r, reel in enumerate(reels):
        if name in DROP_SCATTERS:
            for i, s in enumerate(reel):
                if s in ("BS", "ES"):
                    reel[i] = card_for(reel, i, rng)
        want = MULTIS[name]
        if want is not None:
            have = [i for i, s in enumerate(reel) if s == "M"]
            for i in rng.sample(have, max(0, len(have) - want)):
                reel[i] = card_for(reel, i, rng)
            for _ in range(max(0, want - len(have))):
                stops = free_card_stops(reel)
                assert stops, f"{name}: no room for another Multi"
                reel[rng.choice(stops)] = "M"
        for _ in range(per_reel(WILDS[name])[r]):
            stops = free_card_stops(reel)
            assert stops, f"{name}: no room for another wild"
            reel[rng.choice(stops)] = "W"
    return reels


def check(name, reels):
    for r, reel in enumerate(reels):
        n = len(reel)
        for i, s in enumerate(reel):
            if s == "W":
                assert reel[i - 1] not in SPECIAL and reel[(i + 1) % n] not in SPECIAL, (name, r, i)


def build_all():
    v17 = json.load(open(os.path.join(HERE, "v17_strips.json"), encoding="utf-8"))
    return {name: build(name, v17) for name in WILDS}


def main():
    for name, reels in build_all().items():
        check(name, reels)
        path = os.path.join(HERE, f"{name}.csv")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for row in range(len(reels[0])):
                f.write(",".join(reels[r][row] for r in range(len(reels))) + "\n")
        counts = {}
        for reel in reels:
            for s in reel:
                counts[s] = counts.get(s, 0) + 1
        print(f"{name}: {len(reels)} reels x {len(reels[0])}  totals {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()
