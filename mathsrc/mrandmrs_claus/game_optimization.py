"""Optimization parameters for the Mr. & Mrs. Claus bet modes (mrandmrs_claus, math v18).

RTP allocation (0.967 per mode - the top of the 3-star band; tools/finish_luts.py trims each table 1e-10
under it). v17's shares, measured on its published tables, are kept so the info page's odds hardly move:

    base:  wincap 0.002 (1 in 5,000,000) | Snowed In 0.197 (1 in 516) | Christmas Morning 0.157 (1 in 1,610)
           | The Blizzard 0.087 (1 in 3,270) | Present Avalanche 0.008 (1 in 21,600)
           | Mrs. Claus's Touch 0.05 (1 in 60) | basegame 0.466 (the rest of a 1 in 2.5 hit rate)
    bonus 100x:        wincap 0.004  | freegame 0.963
    christmas 250x:    wincap 0.003  | freegame 0.964
    extremebonus 400x: wincap 0.0018 | extremegame 0.9652
    miracle 600x:      wincap 0.0012 | miracle 0.9658

v17 had Snowed In 0.2305 + Christmas Morning 0.1249 = 0.3554 at the same odds; v18 keeps the sum (0.354)
and moves 0.03 from the first to the second, so each fence asks about the same fraction of its pool's own
mean (natural pools, scratch tune.py: Snowed In ~131x for 101.7x asked, Christmas Morning ~345x for 252.8x,
The Blizzard ~404x for 284.5x, the Avalanche ~243x for 172.8x; the bought modes 1.35 / 1.43 / 1.36 / 1.42
of their targets). v17's Touch came 1 spin in 30 and paid a third of the time (0.021 of the return, inside
the basegame fence); v18's always pays, is a fence of its own (1 in 60, 3.0x on average = 0.05) and the
basegame fence gives up that share.

The base game's winning spins and the Touch spins are weighted per BOOK, not per payout (book_scaling).
The bought free-spin modes are weighted by payout, as v17's were. Christmas Miracle's table is NOT the
optimiser's: tilt_lut.py replaces it with a closed-form per-book table (same max-win share), because a
quarter of its pool pays exactly 300x and the optimiser piles ~2% of all buys on each of a handful of
single books beside it (v17's published table: one board 1 buy in 42).
"""

import json
import os
from collections import Counter

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

# Base-game targets: criteria -> (rtp, hr). basegame takes what is left of the mode's rtp and hit rate.
BASE_TARGETS = {
    "wincap": 0.002,
    "freegame": (0.197, 516),
    "christmas": (0.157, 1610),
    "extremegame": (0.087, 3270),
    "wallcover": (0.008, 21600),
    "touch": (0.05, 60),
    "hit_rate": 2.5,
}
BUY_TARGETS = {
    "bonus": ("freegame", 0.004),
    "christmas": ("freegame", 0.003),
    "extremebonus": ("extremegame", 0.0018),
    "miracle": ("miracle", 0.0012),
}

# The win profile of a per-book fence once the table is weighted: how often (1 in N base spins) a win
# lands in each band above 5x; the wins up to 5x take the rest of the fence's hit rate and RTP, leaning
# toward the bottom (a v^-a tilt, a solved to fit). v17's published table had 5-20x 1 in 112, 20-100x
# 1 in 282, 100x+ 1 in 8,958 base spins (0.226 of the return) and its wins up to 5x averaged 0.75x. The
# Touch fence now brings about 0.03 of such wins itself, so basegame's are thinned by that much: together
# they come about as often as in v17 (5-20x 1 in ~102, 20-100x 1 in ~302) and the small wins still
# average ~0.73x.
TAILS = {
    "basegame": ((5, 20, 130), (20, 100, 330), (100, None, 10500)),
    # of the 1-in-60 Touch spins: 5-20x one in 8, 20-100x one in 60, 100x+ one in 3,000
    "touch": ((5, 20, 480), (20, 100, 3600), (100, None, 180000)),
}
# The tail is asked for at this share (the optimiser then lands the RTP by mixing in more high wins), and
# the 100x+ band, which its curves thin most, at TOP_LIFT times that (both from the sibling game's runs).
TAIL_ASK = 0.8
TOP_LIFT = 3.0


def book_scaling(game_config, conditions, criteria, mode="base"):
    """One scaling entry per payout of the `criteria` fence, read off the simulated pool.

    The optimiser builds each fence's distribution as smooth curves over its PAYOUT VALUES and splits each
    value's weight evenly over the books that pay it, so a payout few books reach is drawn as often as one
    thousands reach. Scaling each payout by its book count makes the curves weigh BOOKS instead, and on top
    of that sits the win profile (TAILS), so the curves start from the shape wanted and the optimiser only
    has to fit the RTP. Returns [] when there is no pool yet (run.py builds the setup after the sims).
    """
    lut = os.path.join(game_config.library_path, "lookup_tables", f"lookUpTable_{mode}.csv")
    forces = os.path.join(game_config.library_path, "forces", f"force_record_{mode}.json")
    if not (os.path.exists(lut) and os.path.exists(forces)):
        return []

    # which fence takes each book: fences are filled in order, a search fence takes every book recorded
    # under its key that is still free, an exact-payout fence (wincap, 0) every free book of that payout
    names = list(conditions)
    force = json.load(open(forces, encoding="UTF-8"))
    payouts = {}
    with open(lut, encoding="UTF-8") as f:
        for line in f:
            book, _, payout = (int(x) for x in line.split(","))
            payouts[book] = payout
    free = set(payouts)
    mine = set()
    for name in names:
        cond = conditions[name]
        if cond["force_search"]:
            took = set()
            for option in force:
                keys = {(k["name"], k["value"]) for k in option["search"]}
                if all((str(n), str(v)) in keys for n, v in cond["force_search"].items()):
                    took.update(b for b in option["bookIds"] if b in free)
        elif cond["search_range"][0] == cond["search_range"][1] != -1:
            fixed = round(cond["search_range"][0] * 100)
            took = {b for b in free if payouts[b] == fixed}
        else:
            took = set(free)
        free -= took
        if name == criteria:
            mine = took
            break
    counts = Counter(payouts[b] / 100 for b in mine)
    if not counts:
        return []

    tail = TAILS[criteria]
    share = 1 / conditions[criteria]["hr"]    # the fence's share of all rounds
    mean = conditions[criteria]["rtp"] * conditions[criteria]["hr"]
    split = tail[0][0]
    bands = []
    for lo, hi, one_in in tail:
        books = {v: n for v, n in counts.items() if lo < v <= (hi or float("inf"))}
        size = sum(books.values())
        if not size:
            continue
        bands.append((lo, hi or float("inf"), (1 / one_in) / share, size, sum(v * n for v, n in books.items()) / size))
    tail_mass = sum(m for _, _, m, _, _ in bands)
    small_mean = (mean - sum(m * avg for _, _, m, _, avg in bands)) / (1 - tail_mass)
    small = {v: n for v, n in counts.items() if v <= split}
    lo_a, hi_a = -5.0, 10.0
    for _ in range(100):
        a = (lo_a + hi_a) / 2
        tilted = sum(n * v**-a for v, n in small.items())
        if sum(n * v**-a * v for v, n in small.items()) / tilted > small_mean:
            lo_a = a
        else:
            hi_a = a
    assert abs(sum(n * v**-a * v for v, n in small.items()) / tilted - small_mean) < 1e-6, (
        f"{criteria}: the tail leaves the small wins a {small_mean:.3f}x mean the pool cannot tilt to")
    total = tilted / (1 - tail_mass)          # the per-book weights' sum, small part included
    levels = [(lo, hi, TAIL_ASK * m * total / size * (TOP_LIFT if lo >= 100 else 1.0))
              for lo, hi, m, size, _ in bands]

    most = max(counts.values())
    scaling = []
    for v, n in sorted(counts.items()):
        per_book = v**-a if v <= split else next((level for lo, hi, level in levels if lo < v <= hi), 0.0)
        scaling.append({
            "criteria": criteria,
            "scale_factor": n / most * per_book,
            "win_range": (round(v - 0.005, 3), round(v + 0.005, 3)),
            "probability": 1.0,
        })
    print(f"  [{mode}/{criteria}] {sum(counts.values()):,} books, {len(counts):,} payouts, pool mean "
          f"{sum(v * n for v, n in counts.items()) / sum(counts.values()):.2f}x, asked {mean:.3f}x; "
          f"small wins (<= {split}x) mean {small_mean:.3f}x, tilt a = {a:.3f}")
    return scaling


def buy_parameters():
    return ConstructParameters(
        num_show=1500, num_per_fence=2000, min_m2m=1, max_m2m=400, pmb_rtp=1.0, sim_trials=5000,
        test_spins=[10, 20, 50], test_weights=[0.6, 0.2, 0.2], score_type="rtp",
    ).return_dict()


class OptimizationSetup:
    """Handle all game mode optimization parameters."""

    def __init__(self, game_config):
        self.game_config = game_config
        wincaps = {bm.get_name(): bm.get_wincap() for bm in game_config.bet_modes}
        T = BASE_TARGETS
        featured = ("freegame", "christmas", "extremegame", "wallcover", "touch")
        base_rest = round(game_config.rtp - T["wincap"] - sum(T[k][0] for k in featured), 6)
        cap_hr = wincaps["base"] / T["wincap"]
        base_hr = 1 / (1 / T["hit_rate"] - sum(1 / T[k][1] for k in featured) - 1 / cap_hr)
        base_conditions = {
            "wincap": ConstructConditions(
                rtp=T["wincap"], av_win=wincaps["base"], search_conditions=wincaps["base"]
            ).return_dict(),
            "0": ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict(),
            "freegame": ConstructConditions(
                rtp=T["freegame"][0], hr=T["freegame"][1], search_conditions={"symbol": "scatter"}
            ).return_dict(),
            "christmas": ConstructConditions(
                rtp=T["christmas"][0], hr=T["christmas"][1], search_conditions={"symbol": "scatter_christmas"}
            ).return_dict(),
            "extremegame": ConstructConditions(
                rtp=T["extremegame"][0], hr=T["extremegame"][1], search_conditions={"symbol": "scatter_extreme"}
            ).return_dict(),
            "wallcover": ConstructConditions(
                rtp=T["wallcover"][0], hr=T["wallcover"][1], search_conditions={"symbol": "wallcover"}
            ).return_dict(),
            "touch": ConstructConditions(
                rtp=T["touch"][0], hr=T["touch"][1], search_conditions={"symbol": "touch"}
            ).return_dict(),
            "basegame": ConstructConditions(hr=round(base_hr, 6), rtp=base_rest).return_dict(),
        }
        base_scaling = []
        for criteria in ("touch", "basegame"):
            base_scaling += book_scaling(game_config, base_conditions, criteria)
        params = {
            "base": {
                "conditions": base_conditions,
                "scaling": ConstructScaling(base_scaling).return_dict(),
                "parameters": ConstructParameters(
                    num_show=1500, num_per_fence=2000, min_m2m=1, max_m2m=400, pmb_rtp=1.0, sim_trials=5000,
                    test_spins=[50, 100, 200], test_weights=[0.3, 0.4, 0.3], score_type="rtp",
                ).return_dict(),
            },
        }
        for mode, (criteria, cap_rtp) in BUY_TARGETS.items():
            params[mode] = {
                "conditions": {
                    "wincap": ConstructConditions(
                        rtp=cap_rtp, av_win=wincaps[mode], search_conditions=wincaps[mode]
                    ).return_dict(),
                    criteria: ConstructConditions(rtp=round(game_config.rtp - cap_rtp, 6), hr="x").return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": buy_parameters(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, self.game_config.opt_params)
