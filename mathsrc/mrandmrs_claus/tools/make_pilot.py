"""Build the playable pilot bundle in X:/math_pilot from the unoptimised books in library/publish_files."""
import json, os, shutil, subprocess, sys, collections
sys.path.insert(0, "W:/math-sdk"); sys.path.insert(0, "W:/math-sdk/games/mrandmrs_claus")
import bookwalk
from game_config import LIGHT_UP, COSTS
bookwalk.LIGHT_UP = LIGHT_UP
PY = sys.executable
SRC = "W:/math-sdk/games/mrandmrs_claus/library"
OUT = sys.argv[1] if len(sys.argv) > 1 else "X:/math_pilot"
os.makedirs(OUT, exist_ok=True)
for f in ("READY",):
    if os.path.exists(os.path.join(OUT, f)): os.remove(os.path.join(OUT, f))
modes = list(COSTS)
for m in modes:
    shutil.copy2(f"{SRC}/publish_files/books_{m}.jsonl.zst", f"{OUT}/books_{m}.jsonl.zst")
    if os.path.exists(f"{OUT}/books_{m}.jsonl.zst.orig"): os.remove(f"{OUT}/books_{m}.jsonl.zst.orig")
subprocess.run([PY, "W:/tools/shrink_books.py"] + [f"{OUT}/books_{m}.jsonl.zst" for m in modes], check=True)
for m in modes:
    os.remove(f"{OUT}/books_{m}.jsonl.zst.orig")
json.dump({"modes": [{"name": m, "cost": COSTS[m], "events": f"books_{m}.jsonl.zst", "weights": f"lookUpTable_{m}_0.csv"} for m in modes]},
          open(f"{OUT}/index.json", "w"), indent=4)
notes = ["# Mr. & Mrs. Claus math v18 - PILOT set (unoptimised, untuned, equal weights)", "",
         "Event contract as v17 plus: `W` symbols (`{\"name\":\"W\",\"wild\":true}`), `step` (1-4) on cluster-drop `lineMults`,",
         "no `wallDrop` toss, no `together`. Every book below was replayed from its events (board, cell values, wins) without a rule violation.", "",
         "Notes for the client:",
         "- A Star Wild can sit in two clusters of different symbols on the same board (its cell is then listed in both wins of that `winInfo`); it leaves once and gets ONE cluster drop.",
         "- `clausTouch` is always followed by a `winInfo` holding a cluster of `to` on a converted cell.",
         "- Light Up `step` = number of boards that have paid so far in this spin (free spins restart at 1), capped at 4.",
         "- The numbers in this set are NOT the final ones (the pools are far richer than the final tables will be).", ""]
bad_total = 0
for m in modes:
    payouts = []
    cases = collections.defaultdict(list)
    n = 0
    for b in bookwalk.read_books(f"{OUT}/books_{m}.jsonl.zst"):
        n += 1
        payouts.append((b["id"], b["payoutMultiplier"]))
        f = bookwalk.walk(b, m)
        if f["bad"]:
            bad_total += 1
            if bad_total <= 10: print("VIOLATION", m, b["id"], f["bad"][:4])
        base_only = f["bonus"] is None
        tag = lambda k: cases[k].append(b["id"])
        if f["wild_wins"]: tag("W in a winning cluster" + ("" if base_only else " (round with a bonus)"))
        if f["shared_wild"]: tag("W shared by two clusters on one board")
        for st in (2, 3, 4):
            if any(g == "basegame" and s >= st for g, s, _ in f["spin_steps"]) and (st == 4 or not any(g == "basegame" and s > st for g, s, _ in f["spin_steps"])):
                tag(f"Light Up reaches step {st} in the base spin" + ("" if base_only else " (round with a bonus)"))
            if any(g == "freegame" and s >= st for g, s, _ in f["spin_steps"]) and not (f["bonus"] or "").startswith("extreme"):
                tag(f"Light Up step {st} or more in a free spin")
        if f["touch"]: tag("clausTouch" + ("" if base_only else " (on the spin that triggers the bonus)"))
        if f["cover"]: tag("wallDrop cover (Present Avalanche)")
        if f["bonus"]: tag(f"enterBonus {f['bonus']} ({f['total_fs']} spins)")
        if f["retriggers"]: tag("freeSpinRetrigger")
        if f["ice"]: tag("iceGrow")
        if f["wincap"]: tag("wincap")
        if f["booster_max_base"] >= 100: tag("base-game Multi of 100x or more")
        if m == "base" and base_only and b["payoutMultiplier"] == 0 and f["boosters"] == 0: tag("plain losing spin")
    with open(f"{OUT}/lookUpTable_{m}_0.csv", "w", newline="") as fh:
        fh.write("\n".join(f"{i},1,{p}" for i, p in payouts) + "\n")
    notes.append(f"## {m} ({n} books, cost {COSTS[m]:g}x)")
    for k in sorted(cases):
        ids = cases[k]
        notes.append(f"- {k}: {len(ids)} books, e.g. ids {', '.join(map(str, ids[:12]))}")
    notes.append("")
    print(m, n, "books;", {k: len(v) for k, v in sorted(cases.items())})
open(f"{OUT}/NOTES.md", "w", encoding="utf-8").write("\n".join(notes))
print("rule violations:", bad_total)
if bad_total == 0 and "--ready" in sys.argv:
    open(f"{OUT}/READY", "w").close(); print("READY written")
