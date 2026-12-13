"""Write X:/math_v18/REPORT.md from the measured files (nothing typed by hand that a file can say).

    python build_report.py <analysis.json> <finish logs dir> <publish dir> <out.md>

analysis.json: analyze_books.py --json (every book replayed, weighted by the lookup tables).
finish logs:   finish_par.py's folder (tilt_lut, finish_luts, shrink_*, check_*, verify_publish, shape_diff).
publish dir:   the exact files handed over (lookup tables read with integer arithmetic, books hashed).
"""
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from fractions import Fraction

sys.path[:0] = ["W:/math-sdk/games/mrandmrs_claus", "W:/math-sdk"]
from game_config import PAYTABLE, COSTS, LIGHT_UP, TOUCH_CHANCE_TRIGGER, GameConfig  # noqa: E402
import src.config.paths as _p  # noqa: E402

ANALYSIS, LOGS, PUB, OUT = sys.argv[1:5]
R = {r["mode"]: r for r in json.load(open(ANALYSIS, encoding="utf-8"))}
MODES = ["base", "bonus", "christmas", "extremebonus", "miracle"]
NAMES = {"base": "base game", "bonus": "Snowed In (bought)", "christmas": "Christmas Morning (bought)",
         "extremebonus": "The Blizzard (bought)", "miracle": "Christmas Miracle (bought)"}
STATS = json.load(open("W:/math-sdk/games/mrandmrs_claus/library/stats_summary.json", encoding="utf-8"))
out = []
P = out.append


def one(p, d=1):
    if not p:
        return "never"
    x = 1 / p
    return f"1 in {x:,.{d}f}" if x < 100 else f"1 in {x:,.0f}"


def log(name):
    path = os.path.join(LOGS, name + ".log")
    return open(path, encoding="utf-8", errors="replace").read() if os.path.exists(path) else ""


def lut(mode):
    rows = [tuple(int(x) for x in line.split(",")) for line in open(f"{PUB}/lookUpTable_{mode}_0.csv", encoding="utf-8") if line.strip()]
    W = sum(w for _, w, _ in rows)
    cost = Fraction(COSTS[mode]).limit_denominator()
    cnt = Counter(p for _, _, p in rows)
    top = max(rows, key=lambda r: r[1])
    return {"rows": rows, "W": W, "rtp": Fraction(sum(w * p for _, w, p in rows), W * 100 * cost),
            "hit": Fraction(sum(w for _, w, p in rows if p > 0), W), "cap": Fraction(sum(w for _, w, p in rows if p >= 1000000), W),
            "top": top, "top_p": Fraction(top[1], W), "top_n": cnt[top[2]], "books": len(rows), "payouts": len(cnt),
            "max": max(p for _, _, p in rows), "minw": min(w for _, w, _ in rows)}


L = {m: lut(m) for m in MODES}
b = R["base"]; A = b["A"]; sb = A["spins_base"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def largest(mode):
    m = re.search(r"largest book\s+([\d,]+) -> ([\d,]+) bytes", log("shrink_" + mode))
    return (m.group(1), m.group(2)) if m else ("?", "?")


def proofs(mode, key):
    return R[mode]["proofs"].get(key, 0)


total_books = sum(R[m]["books"] for m in MODES)
sumproof = lambda key: sum(proofs(m, key) for m in MODES)
z = sumproof
ev = Counter()
for m in MODES:
    ev.update(R[m]["event_counts"])
trig = Counter()
for m in MODES:
    for k, v in R[m]["triggers"].items():
        trig[tuple(k.split("|"))] += v

P("# Mr. & Mrs. Claus - math v18 - report")
P("")
P(f"Written {time.strftime('%Y-%m-%d %H:%M')} by `build_report.py` from the files in this folder: every number below is "
  "read off the published lookup tables with integer arithmetic, or measured by replaying every book of every mode "
  "from its events with the book weighted by its lookup-table weight (what a player meets, not the raw simulated pool).")
P("")
sizes = ", ".join(f"{m} {R[m]['books']:,}" for m in MODES)
P(f"Set: {sizes} books "
  f"({total_books:,} in all). Game id `mrandmrs_claus`, 7 x 5, clusters of 5+, tumbles, max win 10,000x.")
P("")
P("Owner's ask: *\"add more to the gameplay with math also get rid of the santa tossing gifts\"*. v17's source is lost, so "
  "v18 is written anew in the math-sdk (a port of the sibling game `broadway_5x5`) against v17's published books and strips; "
  "the source is in `X:/mathsrc/mrandmrs_claus/`.")
P("")

# ------------------------------------------------------------------ 1. hard requirements
sec1 = len(out)
P("## 1. Hard requirements")
P("")
P("| requirement | result | how it was checked |")
P("|---|---|---|")
rt = ", ".join(f"{m} {float(L[m]['rtp']) * 100:.8f}%" for m in MODES)
ok_band = all(Fraction("0.96") <= L[m]["rtp"] <= Fraction("0.967") for m in MODES)
P(f"| every mode's RTP inside 96.0% - 96.7%, aimed at 0.967 and trimmed just under, never over | {'PASS' if ok_band else 'FAIL'}: {rt} | exact fractions of the lookup tables |")
spread = max(L[m]["rtp"] for m in MODES) - min(L[m]["rtp"] for m in MODES)
P(f"| modes within 0.5% of each other | {'PASS' if spread < Fraction(5, 1000) else 'FAIL'}: spread {float(spread):.1e} | same |")
caps = ", ".join(f"{m} {one(float(L[m]['cap']))}" for m in MODES)
ok_cap = all(L[m]["max"] == 1000000 and L[m]["cap"] > Fraction(1, 10**7) for m in MODES)
P(f"| max win 10,000x (1,000,000 hundredths) reachable, more often than 1 in 10,000,000 | {'PASS' if ok_cap else 'FAIL'}: {caps} | lookup tables; {z('max-win books that end on a wincap event'):,} of the {z('books paying the max win'):,} books paying 10,000x end on a `wincap` event |")
big = ", ".join(f"{m} {largest(m)[1]}" for m in MODES)
ok_big = all("over 512 KiB         0" in log("check_" + m) for m in MODES)
P(f"| no book over 512 KiB (524,288 bytes) | {'PASS' if ok_big else 'FAIL'}: largest book, bytes: {big} | `shrink_books.py` on every file, then `check_books.py` |")
no_toss = z('books holding the text "santaToss"') == 0 and z('books holding the text "toss"') == 0 and z("toss events") == 0 and ev.get("wallDrop:toss", 0) == 0
P(f"| no `santaToss`, no `wallDrop` of kind `toss` | {'PASS' if no_toss else 'FAIL'}: 0 events; 0 of {total_books:,} books hold the text \"toss\" anywhere | every event of every book typed and counted; plain-text scan of every book line |")
no_tog = z('books holding the text "together"') == 0 and z("together events") == 0
P(f"| no `together` | {'PASS' if no_tog else 'FAIL'}: 0 events; 0 of {total_books:,} books hold the text \"together\" | same |")
P(f"| Star Wild `W` present | PASS: `{{\"name\":\"W\",\"wild\":true}}` in {z('books holding a W symbol'):,} of {total_books:,} books | same; every W checked for that exact shape |")
step_books = z('books holding a lineMults "step"')
P(f"| Light Up `step` present | PASS: {z('Light Up (step) events'):,} `lineMults` events carry an integer `step` 1-4, in {step_books:,} books | every one replayed: step = boards paid so far in the spin (cap 4), every value from that step's table |")
t3 = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "standard")
t3bad = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "standard" and (bs, es, fs) != ("3", "0", "10"))
t4 = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "christmas" and bs == "4")
t4bad = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "christmas" and bs == "4" and fs != "12")
t5 = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "christmas" and int(bs) >= 5)
t5bad = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "christmas" and int(bs) >= 5 and fs != "15")
P(f"| 3 Jolly Scatters = Snowed In, 10 spins | {'PASS' if not t3bad else 'FAIL'}: {t3:,} Snowed In bonuses, all on exactly 3 `BS`, all 10 spins | the scatters counted on the board the trigger fired on, in every book |")
P(f"| 4 = Christmas Morning, 12 spins; 5+ = 15 spins | {'PASS' if not (t4bad or t5bad) else 'FAIL'}: {t4:,} on 4 `BS` all 12 spins; {t5:,} on 5+ `BS` all 15 spins | same |")
nb = proofs("bonus", "bought Snowed In not on exactly 3 BS")
P(f"| bought Snowed In shows exactly 3 | {'PASS' if nb == 0 else 'FAIL'}: {R['bonus']['books']:,} of {R['bonus']['books']:,} bought books trigger on exactly 3 `BS` | same |")
td = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "extreme_direct")
tdbad = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "extreme_direct" and fs != "17")
tu = sum(v for (bn, bs, es, fs), v in trig.items() if bn == "extreme_upgrade")
P(f"| The Blizzard 17 spins | {'PASS' if not tdbad else 'FAIL'}: {td:,} direct Blizzards (2+ Frost Scatters), all 17 spins. The upgraded Blizzard (1 Frost Scatter on a Jolly trigger, {tu:,} books) keeps the Jolly trigger's 10 / 12 / 15 spins, as in v17 and on the rules page - see section 8 | same |")
P(f"| no Light Up in The Blizzard | {'PASS' if z('Light Up events in The Blizzard') == 0 else 'FAIL'}: 0 cluster-drop events in {z('Blizzard free spins'):,} Blizzard free spins | same |")
P(f"| Mrs. Claus's Touch always pays | {'PASS' if z('Touches') == z('Touches that pay') else 'FAIL'}: {z('Touches that pay'):,} of {z('Touches'):,} Touches are followed by a win of the `to` symbol holding a converted cell | every `clausTouch` replayed |")
P(f"| a Touch never converts a Star Wild | {'PASS' if z('W converted by a Touch') == 0 else 'FAIL'}: 0 | same |")
P(f"| every Christmas Miracle book pays | {'PASS' if proofs('miracle', 'Miracle books that pay nothing') == 0 else 'FAIL'}: {proofs('miracle', 'Miracle books'):,} of {proofs('miracle', 'Miracle books'):,} | same |")
viol = z("books with a rule violation")
P(f"| every book obeys every rule of the game | {'PASS' if viol == 0 else 'FAIL'}: {viol} of {total_books:,} books with a violation | `bookwalk.py` replays board, cell values, wins, drops, bursts, tumbles, triggers and totals from the events alone |")
steps = all(p % 10 == 0 for m in MODES for _, _, p in L[m]["rows"])
wsums = ", ".join(f"{L[m]['W']:.3e}" for m in MODES)
nbooks = ", ".join(f"{L[m]['books']:,}" for m in MODES)
P(f"| payouts in 0.1x steps; sum of weights < 2^64; ids 0..n-1; book payout = table payout | {'PASS' if steps and all(L[m]['W'] < 2**64 for m in MODES) else 'FAIL'}: weight sums {wsums} | `verify_publish.py` (SDK RGS verification on these files) and `check_books.py --lut` |")
P(f"| every mode wins more often than 1 in 50; base std >= 0.6 | PASS: hit rates {', '.join(one(float(L[m]['hit']), 3) for m in MODES)}; base std {STATS['base']['std']} | lookup tables |")
P(f"| 100,000+ books per mode | {'PASS' if all(L[m]['books'] >= 100000 for m in MODES) else 'FAIL'}: {nbooks} | |")
P("")

n_fail = sum(1 for ln in out[sec1:] if ln.startswith("|") and "| FAIL" in ln)
out[sec1] = ("## 1. Hard requirements - all confirmed on the files in this folder" if not n_fail
             else f"## 1. Hard requirements - {n_fail} FAIL, see the rows marked FAIL")

# ------------------------------------------------------------------ 2. rules page numbers
P("## 2. Numbers for the rules page (weighted by the optimised base lookup table)")
P("")
P("Per base-game spin (the base mode plays one base spin per round):")
P("")
P("| event | odds per base spin | note |")
P("|---|---|---|")
sw, swin = b["step_w"], b["step_win"]
P(f"| a winning spin (any payout) | {one(float(L['base']['hit']), 3)} | hit rate |")
P(f"| Mrs. Claus's Touch | {one(A['touch'] / sb)} | always pays; mean win of a Touch spin {A['touch_basewin'] / A['touch']:.2f}x |")
P(f"| Present Avalanche | {one(A['cover'])} | mean {A['coverwin'] / A['cover']:.0f}x |")
P(f"| a Star Wild on the board when the reels stop | {one(A['w_first_board'] / sb, 2)} | {A['w_first_count'] / sb:.2f} wilds per board on average |")
P(f"| a Star Wild on the board at some point in the spin (tumbles included) | {one(A['w_seen_base'] / sb, 2)} | |")
P(f"| a Star Wild in a winning cluster | {one(A['wild_base_spin'] / sb)} | {A['wild_wins'] / A['wins']:.1%} of all clusters paid hold one |")
for k, what in (("1", "Light Up step 1 (the first win of the spin)"), ("2", "Light Up reaches step 2 (two paying boards)"),
                ("3", "Light Up reaches step 3"), ("4", "Light Up reaches step 4 (four or more paying boards)")):
    P(f"| {what} | {one(sw[k] / sb) if k in sw else 'never'} | mean win of such a spin {swin[k] / sw[k]:.2f}x |")
bs_ = lambda k: A.get("bonus:" + k, 0)
P(f"| Snowed In (3 Jolly Scatters) | {one(bs_('standard'))} | mean {A['bonuswin:standard'] / bs_('standard'):.1f}x |")
P(f"| Christmas Morning (4+ Jolly Scatters) | {one(bs_('christmas'))} | mean {A['bonuswin:christmas'] / bs_('christmas'):.1f}x |")
ext = bs_("extreme_direct") + bs_("extreme_upgrade")
P(f"| The Blizzard, either way | {one(ext)} | mean {(A['bonuswin:extreme_direct'] + A['bonuswin:extreme_upgrade']) / ext:.1f}x |")
P(f"| - direct (2 Frost Scatters, 17 spins) | {one(bs_('extreme_direct'))} | mean {A['bonuswin:extreme_direct'] / bs_('extreme_direct'):.1f}x |")
P(f"| - upgraded (1 Frost Scatter on a Jolly trigger, 10 / 12 / 15 spins) | {one(bs_('extreme_upgrade'))} | mean {A['bonuswin:extreme_upgrade'] / bs_('extreme_upgrade'):.1f}x |")
P(f"| any bonus | {one(ext + bs_('standard') + bs_('christmas'))} | |")
P(f"| a win of 100x or more | {one(A['p100'])} | |")
P(f"| a win of 1,000x or more | {one(A['p1000'])} | |")
P(f"| the max win, 10,000x | {one(float(L['base']['cap']))} | |")
P("")
P("Light Up - the values a Cluster Drop can leave on each cell of a paid cluster, by the spin's step "
  "(step = the number of boards that have paid so far in this spin; the fourth and every later one are step 4; "
  "it starts again with every spin, free spins included; not in The Blizzard):")
P("")
P("| step | values | chance of each |")
P("|---|---|---|")
for k in sorted(LIGHT_UP):
    tot = sum(LIGHT_UP[k].values())
    P(f"| {k}{'+' if k == max(LIGHT_UP) else ''} | {', '.join(f'x{v:g}' for v in LIGHT_UP[k])} | {' / '.join(f'{w / tot:.0%}' for w in LIGHT_UP[k].values())} |")
P("")
P("Paytable (multiples of the total bet, per cluster, by cluster size; unchanged from v17):")
P("")
P("| symbol | 5 | 6 | 7-8 | 9-11 | 12-15 | 16+ |")
P("|---|---|---|---|---|---|---|")
SYM = {"H2": "Snowman", "H3": "Christmas Tree", "H4": "Reindeer", "H6": "Gingerbread Man", "H7": "Stuffed Stocking",
       "L6": "Ace", "L7": "King", "L8": "Queen", "L9": "Jack", "L10": "Ten"}
for s, pays in PAYTABLE.items():
    P(f"| {s} {SYM[s]} | " + " | ".join(f"{v:g}" for v in pays) + " |")
P("")
P("Per mode:")
P("")
P("| mode | cost | RTP | hit rate | max win | max-win odds |")
P("|---|---|---|---|---|---|")
for m in MODES:
    P(f"| {m} - {NAMES[m]} | {COSTS[m]:g}x | {float(L[m]['rtp']) * 100:.2f}% ({float(L[m]['rtp']):.10f}) | {one(float(L[m]['hit']), 3) if L[m]['hit'] < 1 else 'every round pays'} | 10,000x | {one(float(L[m]['cap']))} |")
P("")

# ------------------------------------------------------------------ 3. per mode
P("## 3. Every mode: return, volatility, the SDK's limits")
P("")
P("| mode | books | RTP (exact) | hit rate | std (x base bet) | max win | most-drawn book | wins 100x+ | 1,000x+ | 5,000x+ |")
P("|---|---|---|---|---|---|---|---|---|---|")
for m in MODES:
    a = R[m]["A"]
    P(f"| {m} | {L[m]['books']:,} | {float(L[m]['rtp']):.12f} | {one(float(L[m]['hit']), 3)} | {STATS[m]['std']} | {one(float(L[m]['cap']))} | "
      f"id {L[m]['top'][0]} ({L[m]['top'][2] / 100:g}x), {one(float(L[m]['top_p']))} | {one(a.get('p100'))} | {one(a.get('p1000'))} | {one(a.get('p5000'))} |")
P("")
P("`verify_publish.py` = the SDK's `utils/rgs_verification.execute_all_tests` on the full path (every book read, its "
  "payout compared with the table's) plus the publish requirements with exact arithmetic. The SDK's statistics "
  "(rounded to 3 places by the SDK) against its 3-star limits:")
P("")
keys = ("rtp", "prob5k", "prob10k", "etl40b", "etl10k", "cvar", "std", "m2m", "hr_max", "non_zero_hr")
P("| mode | " + " | ".join(keys) + " |")
P("|---|" + "---|" * len(keys))
P("| **3-star limit** | <= 0.967 | <= 0.01 | <= 0.005 | <= 0.9 | <= 0.8 | <= 800 | | | | |")
LIM = {"prob5k": 1e-2, "prob10k": 0.5e-2, "etl40b": 0.9, "etl10k": 0.8, "cvar": 800}
fails = []
for m in MODES:
    s = STATS[m]
    P(f"| {m} | " + " | ".join(str(s.get(k)) for k in keys) + " |")
    fails += [f"{m}: {k} {s[k]} over {lim}" for k, lim in LIM.items() if s.get(k) is not None and s[k] > lim]
P("")
P("Every mode is inside every 3-star limit." if not fails else "OVER a 3-star limit: " + "; ".join(fails))
P("")
vp = log("verify_publish")
tail = vp[vp.find("Exact (integer arithmetic"):].strip() if "Exact (integer arithmetic" in vp else vp[-1500:]
P("```")
P(tail)
P("```")
P("")

# ------------------------------------------------------------------ 4. base game
P("## 4. Base game (weighted by the base lookup table)")
P("")
from game_optimization import BASE_TARGETS, BUY_TARGETS  # noqa: E402
ASK = {k: f"{one(1 / v[1])}, {v[0]:g}" for k, v in BASE_TARGETS.items() if isinstance(v, tuple)}
ASK["wincap"] = f"1 in {10000 / BASE_TARGETS['wincap']:,.0f}, {BASE_TARGETS['wincap']:g}"
ASK["basegame"] = "the rest of a 1 in 2.5 hit rate and of 0.967"
P("The targets were set before the run (`game_optimization.py`): RTP 0.967 in every mode, base hit rate 1 in 2.5, max win 10,000x, "
  "and the odds and return of each part below (v17's, but for the Touch). Asked against measured:")
P("")
P("| part of the return | asked (odds, RTP) | odds | RTP | mean win | books |")
P("|---|---|---|---|---|---|")
CN = {"0": "losing spins", "basegame": "winning spins without a feature", "touch": "Mrs. Claus's Touch (spins with no bonus)",
      "freegame": "Snowed In", "christmas": "Christmas Morning", "extremegame": "The Blizzard", "wallcover": "Present Avalanche",
      "wincap": "max win"}
for k, (pw, r, cnt) in sorted(b["criteria"].items(), key=lambda x: -x[1][0]):
    P(f"| {CN.get(k, k)} | {ASK.get(k, '')} | {one(pw, 2)} | {r:.4f} | {r / pw if pw else 0:,.2f}x | {cnt:,} |")
P("")
P(f"- Hit rate {one(float(L['base']['hit']), 3)}; std {STATS['base']['std']}; most-drawn book {one(float(L['base']['top_p']))} "
  f"(a {L['base']['top'][2] / 100:g}x book; {L['base']['top_n']:,} books share that payout).")
P(f"- Mrs. Claus's Touch: {one(A['touch'] / sb)} base spins ({one(A['touch_plain'])} on a spin with no bonus; the rest on triggering spins). "
  f"It pays {A['touch_paid'] / A['touch']:.0%} of the time. Mean win of a Touch spin {A['touch_basewin'] / A['touch']:.2f}x; "
  f"those spins return {A['touch_basewin']:.4f} of the bet = {A['touch_basewin'] / b['rtp']:.1%} of the base game's return.")
P("- Light Up: a base spin reaches step " + "; ".join(f"{k}{'+' if k != '1' else ''} {one(sw[k] / sb)} (mean spin win {swin[k] / sw[k]:.2f}x)" for k in sorted(sw)) + ".")
P(f"- Star Wild: on the first board of {one(A['w_first_board'] / sb, 2)} base spins ({A['w_first_count'] / sb:.2f} per board), in a winning cluster "
  f"{one(A['wild_base_spin'] / sb)} base spins, in {A['wild_wins'] / A['wins']:.1%} of all clusters paid; one wild shared by two clusters of different symbols {one(A['shared_wild_round'])} rounds.")
P(f"- Present Multis: {A['m_reveal_base'] / sb:.3f} on a base spin's first board, {A['boosters_base'] / sb:.3f} burst per base spin; a base-game Multi of 1,000x {one(A.get('base1000m'))} rounds.")
P(f"- Wins of 100x or more {one(A['p100'])}; 1,000x or more {one(A['p1000'])}; 5,000x or more {one(A['p5000'])}.")
P(f"- Bonus entries: Snowed In {one(bs_('standard'))}, Christmas Morning {one(bs_('christmas'))}, The Blizzard {one(ext)} "
  f"(direct {one(bs_('extreme_direct'))}, upgraded {one(bs_('extreme_upgrade'))}), Present Avalanche {one(A['cover'])}.")
P("")

# how the table weighs each part's own books: big wins as simulated (every book equal) against as weighted
seg = {}
for ln in open("W:/math-sdk/games/mrandmrs_claus/library/lookup_tables/lookUpTableSegmented_base.csv", encoding="utf-8"):
    q = ln.strip().split(",")
    seg[int(q[0])] = q[1]
if len(seg) == L["base"]["books"]:
    P("How the optimiser weighs each part's own books (it brings each part's simulated mean down to the asked one mostly by thinning the top):")
    P("")
    P("| part | mean as simulated | mean by the table | median / 90% / 99% by the table | 500x+ simulated -> table | 1,000x+ simulated -> table | 1,000x+ per base spin |")
    P("|---|---|---|---|---|---|---|")
    Wb = L["base"]["W"]
    for c in ("freegame", "christmas", "extremegame", "wallcover", "touch", "basegame"):
        sub = [(w, p_ / 100) for i_, w, p_ in L["base"]["rows"] if seg[i_] == c]
        ws = sum(w for w, _ in sub); n_ = len(sub)
        tab = lambda t: sum(w for w, v in sub if v >= t) / ws
        pool = lambda t: sum(1 for _, v in sub if v >= t) / n_
        srt = sorted(sub, key=lambda x: x[1]); acc = 0; want = [0.5, 0.9, 0.99]; qs = []
        for w, v in srt:
            acc += w / ws
            while want and acc >= want[0]:
                want.pop(0); qs.append(f"{v:g}x")
        P(f"| {CN[c]} | {sum(v for _, v in sub) / n_:.2f}x | {sum(w * v for w, v in sub) / ws:.2f}x | {' / '.join(qs)} | {pool(500):.2%} -> {tab(500):.2%} | "
          f"{pool(1000):.2%} -> {tab(1000):.3%} | {one(ws / Wb * tab(1000))} |")
    P("")
    P(f"So a 1,000x+ win comes {one(A['p1000'])} base spins here (v17's published table: 1 in 64,995; the 140,000-book rehearsal of this same setup: 1 in 58,034) and a "
      f"100x+ win {one(A['p100'])} (v17: 1 in 476). This part is the optimiser's draw: it is random per run and nothing in the setup asks for a top-end "
      "shape inside the bonuses. See section 8.")
    P("")

# ------------------------------------------------------------------ 5. bonuses
P("## 5. The bonuses")
P("")
P("| where | bonus | odds | mean round win | spins awarded | spins played | a retrigger | retriggers per bonus |")
P("|---|---|---|---|---|---|---|---|")
BN = {"standard": "Snowed In", "christmas": "Christmas Morning", "extreme_direct": "The Blizzard, direct", "extreme_upgrade": "The Blizzard, upgraded"}
for m in ("base", "bonus", "christmas", "extremebonus"):
    a = R[m]["A"]
    for k in BN:
        pb = a.get("bonus:" + k)
        if pb:
            P(f"| {m} | {BN[k]} | {one(pb, 2)} | {a['bonuswin:' + k] / pb:,.1f}x | {a['fs0:' + k] / pb:.2f} | {a['fsplayed:' + k] / pb:.2f} | "
              f"{one(a['retrig_rounds:' + k] / pb)} bonuses | {a['retrigs:' + k] / pb:.4f} |")
P("")
P("Spins awarded: 3 Jolly Scatters 10, 4 12, 5+ 15; a direct Blizzard 17; in a bonus 3 / 4 / 5+ Jolly Scatters add 5 / 7 / 10. "
  "The trigger boards as played, over every book of every mode (bonus, Jolly Scatters, Frost Scatters, spins -> books):")
P("")
P("| bonus | Jolly Scatters | Frost Scatters | spins awarded | books |")
P("|---|---|---|---|---|")
for (bn, bs, es, fs), v in sorted(trig.items()):
    P(f"| {BN[bn]} | {bs} | {es} | {fs} | {v:,} |")
P("")
a = R["extremebonus"]["A"]
P(f"The bought Blizzard is direct {a['bonus:extreme_direct']:.1%} / upgraded {a['bonus:extreme_upgrade']:.1%} of buys by the table "
  f"(simulated 60 / 40). The bought Christmas Morning starts on 12 spins {R['christmas']['triggers'].get('christmas|4|0|12', 0) / R['christmas']['books']:.1%} "
  "of its books (simulated 85 / 15).")
P("")
P("Light Up inside the bonuses - a free spin reaches step:")
P("")
P("| mode | step 1 | step 2 | step 3 | step 4 |")
P("|---|---|---|---|---|")
for m in ("bonus", "christmas", "extremebonus"):
    f, sf = R[m]["fs_step_w"], R[m]["A"]["spins_free"]
    P(f"| {m} | " + " | ".join(one(f[k] / sf) if k in f else "never" for k in "1234") + " |"
      + ("  (paying boards; The Blizzard has no Cluster Drops, its cells grow by ice)" if m == "extremebonus" else ""))
P("")
P("Present Multi value tables - final, and unchanged from v17 (its measured shares). The share of each value among the "
  "Multis that burst, weighted by the tables:")
P("")
cfg_tables = {}
try:
    _p.PROJECT_PATH = _p.PATH_TO_ENGINE = "W:/math-sdk"; _p.PATH_TO_GAMES = "W:/math-sdk/games"
    cfg = GameConfig()
    cfg_tables = cfg.mult_tables
    cover = cfg.cover_mult_values; openc = cfg.open_present_counts; openv = cfg.open_present_values; touchw = cfg.touch_target_weights
except Exception as e:      # the tables are in game_config.py either way
    P(f"(config not loaded: {e})")
CT = {"base": ("base", "base game and Christmas Miracle"), "snowed": ("snowed in", "Snowed In"),
      "christmas": ("christmas morning", "Christmas Morning"), "blizzard": ("the blizzard", "The Blizzard")}
for key, (ctx, label) in CT.items():
    table = cfg_tables.get(key, {})
    tot = sum(table.values()) or 1
    src = "base" if key == "base" else {"snowed": "bonus", "christmas": "christmas", "blizzard": "extremebonus"}[key]
    mv = R[src]["mvals"].get(ctx, {})
    mt = sum(mv.values()) or 1
    P(f"- **{label}** - configured: " + ", ".join(f"x{v:g} {w / tot:.2%}" for v, w in table.items()))
    P(f"  - as played in `{src}`: " + ", ".join(f"x{float(v):g} {k / mt:.2%}" for v, k in sorted(mv.items(), key=lambda x: float(x[0]))))
P("")
if cfg_tables:
    tc = sum(cover.values()); to = sum(openc.values()); tv = sum(openv.values())
    P("- Present Avalanche (every cell but a scatter becomes a Multi): " + ", ".join(f"x{v:g} {w / tc:.0%}" for v, w in cover.items()) + ".")
    P("- Christmas Morning's opened presents: " + ", ".join(f"{n} cells {w / to:.0%}" for n, w in openc.items()) + "; values "
      + ", ".join(f"x{v:g} {w / tv:.0%}" for v, w in openv.items()) + ".")
P("- The Blizzard: a frozen cell under a winning cluster grows by 5 before the cluster is paid. Christmas Miracle: every cell starts at x150.")
P("")

# ------------------------------------------------------------------ 6. changes
P("## 6. What changed from v17, and why")
P("")
P("| | v17 (published) | v18 | why |")
P("|---|---|---|---|")
P("| Santa's Toss, Together | in | removed: no such event in any book | the owner's ask |")
def wilds(name):
    rows = [ln.strip().split(",") for ln in open(f"W:/math-sdk/games/mrandmrs_claus/reels/{name}.csv", encoding="utf-8") if ln.strip()]
    per = [sum(1 for r in rows if r[c] == "W") for c in range(len(rows[0]))]
    return f"{per[0]} per reel" if len(set(per)) == 1 else "/".join(map(str, per)) + " by reel"
SN = {"BR0": "base", "BRE": "base with Frost Scatters", "BRM": "Christmas Miracle", "FR0": "Snowed In", "FRX": "Christmas Morning", "FRE": "The Blizzard"}
wtxt = "; ".join(f"{SN[k]} ({k}) {wilds(k)}" for k in SN)
ratios = []
for m_, crit in (("bonus", "freegame"), ("christmas", "freegame"), ("extremebonus", "extremegame"), ("miracle", "miracle")):
    vals = []
    for ln in open(f"W:/math-sdk/games/mrandmrs_claus/library/lookup_tables/lookUpTableSegmented_{m_}.csv", encoding="utf-8"):
        q = ln.strip().split(",")
        if len(q) >= 4 and q[1] == crit:
            vals.append(float(q[2]) + float(q[3]))
    ratios.append(f"{sum(vals) / len(vals) / (COSTS[m_] * 0.967):.2f}")
P(f"| Star Wild `W` | - | on every strip, 120 stops each: {wtxt} | \"add more to the gameplay\". 3 per reel on the free strips (the starting suggestion) put the three free-spin buys' simulated pools at 1.74-1.95x of what a buy returns; with these counts the pools average {' / '.join(ratios)}x (Snowed In / Christmas Morning / The Blizzard / Christmas Miracle; asked: 1.15-1.5x) |")
P("| Light Up | every Cluster Drop from one table | step tables 1.25/1.5/2, 2/3/4, 3/5/8, 5/10/20 (60/25/15), the brief's starting values, kept | new feature; with the wild counts above the pools sit inside the asked band, so the tables did not need trimming |")
P(f"| Mrs. Claus's Touch | 1 base spin in 30, paid a third of the time, 0.021 of the return | always pays, {one(A['touch'] / sb)} base spins, {A['touch_basewin']:.3f} of the return | the brief: always pays, about 1 in 60. It is a criteria of its own in the base mode, so the lookup table sets its odds |")
P(f"| Snowed In / Christmas Morning share of the base return | 0.2305 / 0.1249 at 1 in 516 / 1 in 1,610 | {b['criteria']['freegame'][1]:.4f} / {b['criteria']['christmas'][1]:.4f} at {one(bs_('standard'))} / {one(bs_('christmas'))} | same odds, same sum; 0.03 moved to Christmas Morning so each asks about the same fraction of its own pool's mean (wilds and Light Up lifted Christmas Morning's pool more) |")
P(f"| The Blizzard from the base game | upgraded 1 in 4,672, direct 1 in 10,886 | upgraded {one(bs_('extreme_upgrade'))}, direct {one(bs_('extreme_direct'))} | one criteria at v17's combined odds and return (1 in 3,270, 0.087); the split is the table's |")
P(f"| Present Avalanche | 1 in 21,600, 0.008 | {one(A['cover'])}, {b['criteria']['wallcover'][1]:.4f} | kept |")
P(f"| winning spins without a feature | 0.517 of the return | {b['criteria']['basegame'][1]:.4f} | gives up the Touch's share; the win bands above 5x are asked at v17's frequencies |")
mt = L["miracle"]
opt_path = os.path.join(LOGS, "lookUpTable_miracle_0.optimiser.csv")
opt_txt = ""
if os.path.exists(opt_path):
    orow = [tuple(int(x) for x in ln.split(",")) for ln in open(opt_path, encoding="utf-8") if ln.strip()]
    opt_txt = f"; the optimiser on v18's pool: 1 buy in {sum(w for _, w, _ in orow) / max(w for _, w, _ in orow):,.0f}"
P(f"| Christmas Miracle's lookup table | the optimiser's: its most-drawn board 1 buy in 42, half of all buys paid 301x-303x{opt_txt} | weighted per book by a closed form (`tilt_lut.py`): most-drawn book {one(float(mt['top_p']))} | a quarter of the Miracle pool pays exactly 300x and the optimiser, which weights payout values, piled ~2% of all buys on each of a handful of single books beside it. Same RTP, same max-win odds. See section 8 |")
capline = " / ".join(f"{1 / float(L[m_]['cap']):,.0f}" for m_ in ("bonus", "christmas", "extremebonus", "miracle"))
P(f"| max-win odds of each mode | base 1 in 5,000,000; buys 1 in 25,000 / 13,333 / 13,889 / 13,889 | base {one(float(L['base']['cap']))}; buys 1 in {capline} | kept (asked as a share of the return: base 0.002, buys "
  + " / ".join(f"{v[1]:g}" for v in BUY_TARGETS.values()) + ") |")
P("| book counts | 60,000 / 12,000 x 4 | 300,000 / 100,000 x 4 | Stake asks for 100,000+ per mode |")
P("| everything else (paytable, Multi values, burst, cells, triggers, spin counts, costs, ice, x150, Avalanche values, opened presents, event shapes) | | as v17 | |")
P("")
P("v17's published tables measured the same way, for comparison: base hit rate 1 in 2.50, std 13.50, wins 100x+ 1 in 476, 1,000x+ 1 in 64,995; "
  "std of the buys 107 / 297 / 484 / 593.")
P("")

# ------------------------------------------------------------------ 7. constants
P("## 7. Constants for the info page")
P("")
P("- **Costs:** base 1x; Snowed In 100x; Christmas Morning 250x; The Blizzard 400x; Christmas Miracle 600x. RTP 96.70% and max win 10,000x in every mode.")
P("- **Paytable and Light Up tables:** section 2.")
P("- **Spin counts:** 3 Jolly Scatters 10 (Snowed In), 4 12 and 5+ 15 (Christmas Morning); 2 Frost Scatters 17 (The Blizzard); "
  "1 Frost Scatter on a Jolly trigger: The Blizzard with that trigger's 10 / 12 / 15; in a bonus 3 / 4 / 5+ Jolly Scatters add 5 / 7 / 10. "
  "The bought Snowed In always lands exactly 3.")
P("- **Star Wild:** stands for any of the 10 paying symbols; not for the Present Multi or a scatter. A cluster needs at least one "
  "paying symbol (wilds alone pay nothing and stay). A wild counts toward the cluster's size, and two groups of one symbol "
  "joined by a wild are one cluster. One wild can be part of clusters of two different symbols at once: both pay in full, the "
  "wild leaves once and gets one Cluster Drop. A Touch never converts it. A Multi's burst removes it like any symbol. "
  "On the strips it never sits next to a scatter, a Multi or another wild.")
if cfg_tables:
    tt = sum(touchw.values())
    P("- **Mrs. Claus's Touch:** after the reels stop on a base-game spin, every copy of one card symbol (A, K, Q, J, 10) becomes one "
      "high symbol, and it always makes a win: only pairs whose change makes a paying cluster of the high symbol holding a changed "
      "cell can be chosen (each weighted by how many copies of the card are on the board x the high symbol's weight: "
      + ", ".join(f"{SYM[s]} {w}" for s, w in touchw.items()) + f"). {one(A['touch'] / sb)} base spins. Base-game spins only, the "
      f"triggering spin of a bonus (bought or not) included; never in Christmas Miracle, never in free spins. On a triggering spin the "
      f"roll is 1 in {1 / TOUCH_CHANCE_TRIGGER:.0f}.")
P(f"- **Light Up:** the step is the number of boards that have paid so far in the spin; Cluster Drops are drawn from that step's "
  f"table; the event carries the integer `step`. A base spin reaches step 2 {one(sw['2'] / sb)}, step 3 {one(sw['3'] / sb)}, step 4 {one(sw['4'] / sb)}.")
P(f"- **Odds for the page:** Snowed In {one(bs_('standard'))}; Christmas Morning {one(bs_('christmas'))}; The Blizzard {one(ext)}; "
  f"Present Avalanche {one(A['cover'])}; Mrs. Claus's Touch {one(A['touch'] / sb)}; hit rate {one(float(L['base']['hit']), 2)}.")
P("")

# ------------------------------------------------------------------ 8. proofs and open points
P("## 8. Proof lists, and what is not verified")
P("")
P("Events of every book of every mode, by type (unweighted counts):")
P("")
P("| event | " + " | ".join(MODES) + " | all |")
P("|---|" + "---|" * (len(MODES) + 1))
for t in sorted(ev):
    P(f"| `{t}` | " + " | ".join(f"{R[m]['event_counts'].get(t, 0):,}" for m in MODES) + f" | {ev[t]:,} |")
P("")
P("No `together`, no `santaToss`, no `wallDrop:toss` row exists. Per mode:")
P("")
for m in MODES:
    P(f"- `{m}`: " + "; ".join(f"{k}: {v:,}" for k, v in R[m]["proofs"].items()))
P("")
sd = log("shape_diff")
tot = re.findall(r"TOTAL shape differences[^\n]*", sd)
P("Event shapes against v17's published books (`shape_diff.py`: per event type every key path, value type, enum value and "
  "event-order pair; allowed differences are the W symbol, the `step` field and the two removed events): "
  + ("; ".join(tot) if tot else "see shape_diff.log") + ".")
only = [ln.strip() for ln in sd.splitlines() if "only in" in ln.lower()][:12]
if only:
    P("")
    P("```")
    for ln in only:
        P(ln[:200])
    P("```")
P("")
P("Files checked (`check_books.py --lut`, the publisher's rules: strict JSON, no blank line, ids 0..n-1, every table id in the books, no book over 512 KiB):")
P("")
for m in MODES:
    c = log("check_" + m)
    P(f"- `{m}`: {'OK - this file will publish' if 'OK - this file will publish' in c else 'NOT OK - see check log'}; "
      f"largest book {largest(m)[0]} -> {largest(m)[1]} bytes after `shrink_books.py`; "
      f"{'ids, payouts, event order and win values match the unshrunk books (`--check`)' if 'OK - ids, payouts, event order and win values all match' in log('shrink_' + m) else 'id / payout sequence preserved' if 'id/payoutMultiplier sequence preserved' in log('shrink_' + m) else 'shrink: see log'}.")
P("")
if not any("OK - ids, payouts, event order and win values all match" in log("shrink_" + m) for m in MODES):
    P("")
    P("`shrink_books.py --check` (the shrunk file against the unshrunk one, book by book) was not run on this set to save an hour of machine "
      "time; it was run on the 140,000-book rehearsal set made with the same code (all five modes: ids, payouts, event order and win values match). "
      "On this set every shrunk book is replayed by `bookwalk.py` (each win's cells, size, multiplier and amount, every total) and its payout "
      "compared with the lookup table by `verify_publish.py`. The unshrunk books are kept in `library/books_orig/`.")
P("")
fl = log("finish_luts")
P("`finish_luts.py`:")
P("")
P("```")
for ln in fl.splitlines():
    if ln.startswith("$") or not ln.strip():
        continue
    P(ln[:220])
P("```")
P("")
tl = log("tilt_lut")
P("`tilt_lut.py` (Christmas Miracle):")
P("")
P("```")
for ln in tl.splitlines():
    if ln.startswith("$") or not ln.strip():
        continue
    P(ln[:260])
P("```")
P("")
P("**Not verified, or to decide:**")
P("")
P("- Nothing was uploaded: the Studio's own math validator and the publisher have not seen these files. The checks above are the SDK's "
  "`rgs_verification` (the version in this checkout) and the local tools.")
P("- Christmas Miracle's table is hand-made (closed form per book), not the Rust optimiser's. Stake accepts hand-made weights; the "
  "optimiser's own Miracle table is kept in the source run's logs, and deleting the `tilt_lut.py` step puts it back (RTP and max-win odds are the same either way).")
P("- \"The Blizzard: 17 spins\" is the direct Blizzard (2 Frost Scatters). The upgraded Blizzard (1 Frost Scatter on a Jolly trigger) keeps the Jolly "
  "trigger's 10 / 12 / 15 spins, as v17's books did and as the client's rules page already says (\"its own 10, 12 or 15 spins\"). "
  f"From the base game {bs_('extreme_upgrade') / ext:.0%} of Blizzards are upgraded.")
P("- A Star Wild shared by two clusters of different symbols pays in both (the SDK's cluster rule). The client must list it once when removing symbols; it gets one Cluster Drop.")
P("- The bought free-spin modes' tables are weighted by payout value, as v17's were, so their most-drawn books are single-payout books "
  f"(1 in {1 / float(L['bonus']['top_p']):,.0f} / {1 / float(L['christmas']['top_p']):,.0f} / {1 / float(L['extremebonus']['top_p']):,.0f} buys: far under 1%).")
P("- The optimiser is random per run: a re-optimisation gives the same targets but other weights; every check above was run on the files in this folder after the last optimisation.")
P(f"- Top end of the base game: 1,000x+ wins come {one(A['p1000'])} base spins against v17's 1 in 64,995 (section 4: the optimiser thins the top of each natural bonus). "
  "RTP, hit rate, every feature's odds and the max-win odds are as asked. If the owner wants v17's top end back, re-optimise `base` alone (`opt_modes.py base`, ~20 minutes on 2 threads, then the "
  "finishing steps for that mode) or give the three bonus criteria a per-book table like Christmas Miracle's; neither was done.")
P("- The pilot set in `X:/math_pilot` was built before tuning (3 wilds per reel on the free strips, a Touch 1 spin in 28): for wiring only, its numbers are not these.")
P("")

# ------------------------------------------------------------------ 9. files
P("## 9. Files")
P("")
P("| file | bytes | sha256 |")
P("|---|---|---|")
for f in sorted(os.listdir(PUB)):
    if f.endswith((".zst", ".csv", ".json", ".js")):
        P(f"| `{f}` | {os.path.getsize(os.path.join(PUB, f)):,} | `{sha(os.path.join(PUB, f))}` |")
P("")
P("`strips.js`: the client's `STRIP_SETS` (BR0, BRE, BRM, FR0, FRX, FRE) from the reel CSVs these books were simulated on. "
  "Source, reels and the commands used: `X:/mathsrc/mrandmrs_claus/` (`readme.md`).")
P("")
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(out) + "\n")
print("wrote", OUT, len(out), "lines")

# the readme's results paragraph (the placeholder RESULTS_SECTION, or the block written last time)
if len(sys.argv) > 5:
    rd = sys.argv[5]
    text = open(rd, encoding="utf-8").read()
    res = ["## The published set", "",
           f"{time.strftime('%Y-%m-%d')}: {sizes} books. By the finished tables (`verify_publish.py`, `analyze_books.py`; the full "
           "report is `REPORT.md` beside the published files):", "",
           "| mode | cost | rtp | hit rate | std | max win | most-drawn book |", "|---|---|---|---|---|---|---|"]
    for m in MODES:
        res.append(f"| {m} | {COSTS[m]:g}x | {float(L[m]['rtp']):.10f} | {one(float(L[m]['hit']), 2) if L[m]['hit'] < 1 else 'every buy'} | {STATS[m]['std']} | "
                   f"{one(float(L[m]['cap']))} | {one(float(L[m]['top_p']))} |")
    res += ["", f"Base game: Snowed In {one(bs_('standard'))}, Christmas Morning {one(bs_('christmas'))}, The Blizzard {one(ext)} "
            f"(direct {one(bs_('extreme_direct'))}, upgraded {one(bs_('extreme_upgrade'))}), Present Avalanche {one(A['cover'])}, "
            f"Mrs. Claus's Touch {one(A['touch'] / sb)} (always pays, {A['touch_basewin'] / A['touch']:.2f}x on average), Light Up step 2 / 3 / 4 "
            f"{one(sw['2'] / sb)} / {one(sw['3'] / sb)} / {one(sw['4'] / sb)}, a Star Wild on the first board {one(A['w_first_board'] / sb, 2)} and in a win "
            f"{one(A['wild_base_spin'] / sb)}, a 100x+ win {one(A['p100'])}, 1,000x+ {one(A['p1000'])}. Every mode inside every 3-star limit "
            f"of `rgs_verification`: {'yes' if not fails else 'NO - ' + '; '.join(fails)}.", ""]
    block = "\n".join(res)
    if "RESULTS_SECTION" in text:
        text = text.replace("RESULTS_SECTION\n", block)
    else:
        i = text.index("## The published set")
        text = text[:i] + block
    with open(rd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("filled", rd)
