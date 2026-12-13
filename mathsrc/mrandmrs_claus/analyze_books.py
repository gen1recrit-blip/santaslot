"""What a player meets, by the lookup tables: every book weighted by its LUT weight, and every book replayed
from its events (bookwalk.walk) so the rules are proven on the exact published files.

    python analyze_books.py [mode ...] [--dir library/publish_files] [--json out.json] [--equal] [--limit N]

Prints per mode: RTP, hit rate, std, max-win odds, the most-drawn book; the feature odds (bonuses, the
Avalanche, the Touch, Light Up steps, Star Wild wins, Multis), the bonus statistics (spins, retriggers, the
Multi values that landed) and the proof lists (rule violations, toss / together events, W converted by a
Touch, Miracle books that pay nothing, bought Snowed In not on exactly 3 Jolly Scatters).
--equal weights every book 1 (the raw pool).
"""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, SDK]
import bookwalk  # noqa: E402

try:
    from game_config import LIGHT_UP, COSTS
except Exception:   # run from a copy of the source without the SDK: the tables are in game_config.py
    LIGHT_UP, COSTS = None, None
bookwalk.LIGHT_UP = LIGHT_UP


def one_in(p):
    return "never" if not p else f"1 in {1 / p:,.1f}" if 1 / p < 1000 else f"1 in {1 / p:,.0f}"


def analyze(mode, cost, books_path, lut_path, equal=False, limit=0):
    lut = bookwalk.read_lut(lut_path)
    if equal:
        lut = {i: (1, p) for i, (w, p) in lut.items()}
    W = sum(w for w, _ in lut.values())
    A = defaultdict(float)          # weighted sums
    mvals = defaultdict(Counter)    # context -> value -> weighted count of Multis that burst
    crit = defaultdict(lambda: [0.0, 0.0, 0])
    heaviest = (0, None)
    proofs = Counter()
    bad_examples = []
    n = 0
    step_w = defaultdict(float); step_win = defaultdict(float)
    fs_step_w = defaultdict(float)
    totalfs = Counter()
    triggers = Counter()            # (bonus, BS on the trigger board, ES, spins awarded) -> books
    etypes = Counter()              # event type -> events, over every book (unweighted)
    for raw, book in bookwalk.read_books_raw(books_path, limit):
        n += 1
        # the removed features, by plain text: no book may hold these words anywhere
        proofs['books holding the text "santaToss"'] += "santaToss" in raw
        proofs['books holding the text "toss"'] += "toss" in raw.lower()
        proofs['books holding the text "together"'] += "together" in raw.lower()
        proofs['books holding a W symbol'] += '{"name": "W", "wild": true}' in raw
        proofs['books holding a lineMults "step"'] += '"step":' in raw
        for ev in book["events"]:
            etypes[ev["type"] if ev["type"] != "wallDrop" else "wallDrop:" + ev["kind"]] += 1
        w, p = lut[book["id"]]
        if p != book["payoutMultiplier"]:
            proofs["LUT/book payout mismatch"] += 1
        f = bookwalk.walk(book, mode)
        pw = w / W
        if w > heaviest[0]:
            heaviest = (w, book["id"])
        c = crit[book.get("criteria")]
        c[0] += pw; c[1] += pw * p / 100 / cost; c[2] += 1
        A["rtp"] += pw * p / 100 / cost
        A["sq"] += pw * (p / 100 / cost) ** 2
        A["hit"] += pw * (p > 0)
        A["p100"] += pw * (p >= 100 * 100)
        A["p1000"] += pw * (p >= 1000 * 100)
        A["p5000"] += pw * (p >= 5000 * 100)
        A["cap"] += pw * (p >= 1000000)
        # proofs
        proofs["books"] += 1
        proofs["books with a rule violation"] += 0
        if f["bad"]:
            proofs["books with a rule violation"] += 1
            if len(bad_examples) < 8:
                bad_examples.append((book["id"], f["bad"][:3]))
        proofs["toss events"] += f["toss"]
        proofs["together events"] += f["together"]
        proofs["W converted by a Touch"] += f["wild_converted"]
        proofs["Touches"] += f["touch"]
        proofs["Touches that pay"] += f["touch_paid"]
        proofs["books paying the max win"] += p >= 1000000
        proofs["max-win books that end on a wincap event"] += bool(p >= 1000000 and f["wincap"])
        proofs["wincap events in books paying less"] += bool(p < 1000000 and f["wincap"])
        proofs["Light Up (step) events"] += f["step_events"]
        proofs["Light Up events in The Blizzard"] += f["blizzard_step_events"]
        proofs["Blizzard free spins"] += f["blizzard_spins"]
        if f["trigger"]:
            triggers[f["trigger"]] += 1
        A["w_first_board"] += pw * (f["w_first_board"] > 0); A["w_first_count"] += pw * f["w_first_board"]
        A["w_seen_base"] += pw * f["w_seen_base"]
        A["free_w_spins"] += pw * f["free_w_spins"]
        if mode == "miracle":
            proofs["Miracle books"] += 1
            proofs["Miracle books that pay nothing"] += not f["miracle_pays"]
        if mode == "bonus":
            proofs["bought Snowed In not on exactly 3 BS"] += f["trigger_bs"] != 3 or f["bonus"] != "standard"
        if mode == "christmas":
            proofs["bought Christmas Morning with fewer than 4 BS"] += (f["trigger_bs"] or 0) < 4 or f["bonus"] != "christmas"
        if mode == "extremebonus":
            proofs["bought Blizzard that is no Blizzard"] += not (f["bonus"] or "").startswith("extreme")
        # features
        b = f["bonus"]
        if b:
            A["bonus:" + b] += pw; A["bonuswin:" + b] += pw * p / 100
            A["fs0:" + b] += pw * f["total_fs"]; A["fs1:" + b] += pw * f["final_fs"]
            A["fsplayed:" + b] += pw * f["free_spins_played"]
            A["retrig_rounds:" + b] += pw * (f["retriggers"] > 0); A["retrigs:" + b] += pw * f["retriggers"]
            A["freewin:" + b] += pw * f["free_win"] / 100
            totalfs[(b, f["total_fs"])] += pw
        A["cover"] += pw * (f["cover"] > 0); A["coverwin"] += pw * (p / 100) * (f["cover"] > 0)
        A["touch"] += pw * f["touch"]; A["touch_paid"] += pw * f["touch_paid"]
        A["touch_basewin"] += pw * f["touch_win"] / 100
        if f["touch"] and not b:
            A["touch_plain"] += pw; A["touch_plain_win"] += pw * p / 100
        A["spins_base"] += pw * f["spins_base"]; A["spins_free"] += pw * f["spins_free"]
        A["boosters_base"] += pw * f["boosters_base"]; A["m_reveal_base"] += pw * f["m_reveal_base"]
        A["boosters"] += pw * f["boosters"]
        A["wild_round"] += pw * (f["wild_wins"] > 0); A["wild_spins"] += pw * f["wild_win_spins"]
        A["wild_base_spin"] += pw * f["wild_base"]
        A["shared_wild_round"] += pw * (f["shared_wild"] > 0)
        A["wins"] += pw * f["wins"]; A["wild_wins"] += pw * f["wild_wins"]
        A["paying_base"] += pw * f["paying_spins_base"]
        A["base1000m"] += pw * (f["booster_max_base"] >= 1000)
        for g, s, win in f["spin_steps"]:
            if g == "basegame":
                for k in range(1, s + 1):
                    step_w[k] += pw; step_win[k] += pw * win / 100
            else:
                for k in range(1, s + 1):
                    fs_step_w[k] += pw
        for (ctx, v), k in f["mvals"].items():
            mvals[ctx][v] += pw * k
    rtp = A["rtp"]; std = (A["sq"] - rtp * rtp) ** 0.5
    out = {"mode": mode, "cost": cost, "books": n, "rtp": rtp, "hit": A["hit"], "std": std, "cap": A["cap"],
           "most_drawn": heaviest[1], "most_drawn_p": heaviest[0] / W, "A": dict(A), "proofs": dict(proofs),
           "criteria": {k: v for k, v in crit.items()}, "mvals": {c: dict(v) for c, v in mvals.items()},
           "step_w": dict(step_w), "step_win": dict(step_win), "fs_step_w": dict(fs_step_w),
           "triggers": {"|".join(map(str, k)): v for k, v in sorted(triggers.items())},
           "event_counts": dict(sorted(etypes.items()))}
    P = print
    P(f"\n===== {mode}: cost {cost:g}x, {n:,} books" + ("  [EQUAL WEIGHTS - the raw pool]" if equal else ""))
    P(f"  rtp {rtp:.10f}   hit rate {one_in(A['hit'])}   std {std:.2f} (in bets of this mode: {std * cost:.1f}x base)"
      f"   max win {one_in(A['cap'])}   most-drawn book {heaviest[1]} ({one_in(heaviest[0] / W)})")
    P(f"  wins >= 100x {one_in(A['p100'])}   >= 1000x {one_in(A['p1000'])}   >= 5000x {one_in(A['p5000'])}")
    for k, (pw, r, cnt) in sorted(crit.items(), key=lambda x: -x[1][0]):
        P(f"    criteria {str(k):12s} books {cnt:7,d}  {one_in(pw):>16s}  rtp {r:.4f}  mean {r * cost / pw if pw else 0:9.2f}x")
    for b in ("standard", "christmas", "extreme_direct", "extreme_upgrade"):
        pb = A.get("bonus:" + b)
        if pb:
            P(f"  {b:16s} {one_in(pb):>14s}  mean round win {A['bonuswin:' + b] / pb:8.2f}x (free spins {A['freewin:' + b] / pb:8.2f}x)"
              f"  spins awarded {A['fs0:' + b] / pb:.2f} -> played {A['fsplayed:' + b] / pb:.2f}"
              f"  a retrigger in {one_in(A['retrig_rounds:' + b] / pb)} bonuses")
    ext = A.get("bonus:extreme_direct", 0) + A.get("bonus:extreme_upgrade", 0)
    jolly = A.get("bonus:standard", 0) + A.get("bonus:christmas", 0)
    if jolly or ext:
        P(f"  any Jolly bonus {one_in(jolly)}   The Blizzard {one_in(ext)}   spins awarded: "
          + ", ".join(f"{b} {fs}: {v / (A['bonus:' + b]):.1%}" for (b, fs), v in sorted(totalfs.items())))
    if A["cover"]:
        P(f"  Present Avalanche {one_in(A['cover'])}  mean {A['coverwin'] / A['cover']:.1f}x")
    sb = A["spins_base"]
    P(f"  base spins/round {sb:.3f}   free spins/round {A['spins_free']:.3f}")
    if A["touch"]:
        P(f"  Touch: {one_in(A['touch'] / sb)} base spins; pays {A['touch_paid'] / A['touch']:.2%}; mean win of the Touch spin "
          f"{A['touch_basewin'] / A['touch']:.2f}x; share of the mode's return {A['touch_basewin'] / cost / rtp:.2%} "
          f"(rtp {A['touch_basewin'] / cost:.4f}); Touch on a spin with no bonus {one_in(A['touch_plain'])}")
    if step_w:
        P("  Light Up, base spin reaches step: " + "   ".join(
            f"{k}+: {one_in(step_w[k] / sb)} (mean spin win {step_win[k] / step_w[k]:.2f}x)" for k in sorted(step_w)))
    if fs_step_w and A["spins_free"]:
        P("  Light Up, free spin reaches step: " + "   ".join(
            f"{k}+: {one_in(fs_step_w[k] / A['spins_free'])}" for k in sorted(fs_step_w)))
    P(f"  Star Wild on the board: on the first board of {one_in(A['w_first_board'] / sb)} base spins ({A['w_first_count'] / sb:.3f} per board), "
      f"showing at some point in {one_in(A['w_seen_base'] / sb)} base spins"
      + (f"; on the first board of {one_in(A['free_w_spins'] / A['spins_free'])} free spins" if A["spins_free"] else ""))
    P(f"  Star Wild in a win: {one_in(A['wild_base_spin'] / sb)} base spins; rounds with one {one_in(A['wild_round'])}; "
      f"share of all clusters paid {A['wild_wins'] / A['wins'] if A['wins'] else 0:.1%}; a wild shared by two clusters in {one_in(A['shared_wild_round'])} rounds")
    P(f"  Multis: {A['m_reveal_base'] / sb:.3f} on a base reveal, {A['boosters_base'] / sb:.3f} burst per base spin; "
      f"a base Multi of 1000x in {one_in(A['base1000m'])} rounds; paying base spins {one_in(A['paying_base'] / sb)}")
    for ctx in sorted(mvals):
        tot = sum(mvals[ctx].values())
        P(f"    Multi values burst [{ctx}] {tot:.3f}/round: " + ", ".join(f"{v:g}: {k / tot:.4f}" for v, k in sorted(mvals[ctx].items())))
    if triggers:
        P("  triggers as played (bonus, Jolly Scatters, Frost Scatters, spins awarded -> books): "
          + "; ".join(f"{b} {bs} BS {es} ES {fs} spins: {v:,}" for (b, bs, es, fs), v in sorted(triggers.items())))
    P("  events (all books, unweighted): " + ", ".join(f"{k} {v:,}" for k, v in sorted(etypes.items())))
    P("  proofs: " + "; ".join(f"{k} {v:,}" for k, v in proofs.items()))
    for i, b in bad_examples:
        P(f"    VIOLATION book {i}: {b}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("modes", nargs="*")
    ap.add_argument("--dir", default=os.path.join(HERE, "library", "publish_files"))
    ap.add_argument("--json")
    ap.add_argument("--equal", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    index = json.load(open(os.path.join(a.dir, "index.json"), encoding="utf-8"))
    results = []
    for m in index["modes"]:
        if a.modes and m["name"] not in a.modes:
            continue
        results.append(analyze(m["name"], float(m["cost"]), os.path.join(a.dir, m["events"]),
                               os.path.join(a.dir, m["weights"]), a.equal, a.limit))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
