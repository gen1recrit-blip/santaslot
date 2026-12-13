"""Run the SDK's RGS verification on the exact files in library/publish_files - after finish_luts.py and
shrink_books.py have rewritten them - and print the limits table per mode.

run.py --checks reads books_<mode>.verification.json, a sidecar written by the sims with the SHA-256 of the
books as they were simulated; shrink_books.py rewrites the books (same ids, payouts and events, compact
winInfo), so that hash no longer matches. This moves the stale sidecars aside, runs
utils/rgs_verification.execute_all_tests on its full path (every book read, its payoutMultiplier compared
with the lookup table's), writes fresh sidecars for the files as they are, and then checks the publish
requirements itself with exact integer arithmetic: RTP under the ceiling, modes within 0.5% of each other,
max win reachable, base std, hit rates, 0.1x payout steps, the weight sum, ids 0..n-1 in order.

    python verify_publish.py [--dir library/publish_files]          (PYTHONPATH = math-sdk)
"""
import argparse
import hashlib
import io
import json
import os
import pickle
import sys
from fractions import Fraction

import zstandard

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, SDK]

# The SDK resolves its own location to the real path (Path(__file__).resolve()); where the checkout is
# reached through a short drive or a link because the real path is too long for Windows, every file under
# it then "does not exist". Pin the SDK's paths to the folder this script was started from, as given.
import src.config.paths as _paths  # noqa: E402

_paths.PROJECT_PATH = _paths.PATH_TO_ENGINE = SDK
_paths.PATH_TO_GAMES = os.path.join(SDK, "games")
_paths.OPTIMIZATION_PATH = os.path.join(SDK, "optimization_program")
_paths.SETUP_PATH = os.path.join(_paths.OPTIMIZATION_PATH, "src", "setup.toml")

from game_config import GameConfig  # noqa: E402
from src.write_data.write_data import get_sha_256  # noqa: E402
from utils.rgs_verification import execute_all_tests  # noqa: E402

KEYS = ("rtp", "std", "non_zero_hr", "prob_nil", "hr_max", "max_win", "prob5k", "prob10k", "etl40b",
        "etl10k", "cvar", "m2m", "num_non_zero_payouts")
LIMITS = {"prob5k": 1e-2, "prob10k": 0.5e-2, "etl40b": 0.9, "etl10k": 0.8, "cvar": 800}
RTP_CEILING = Fraction("0.967")


def book_payouts(path):
    out, ids = [], []
    with open(path, "rb") as fh:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh, read_across_frames=True),
                                     encoding="utf-8"):
            if line.strip():
                book = json.loads(line)
                out.append(book["payoutMultiplier"])
                ids.append(book["id"])
    return out, ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=None, help="check this folder instead of library/publish_files")
    a = ap.parse_args()
    os.chdir(SDK)   # rgs_verification writes games/<id>/library/stats_summary.json relative to the SDK root
    config = GameConfig()
    if a.dir:
        config.publish_path = os.path.abspath(a.dir)
    cfg_dir = os.path.join(config.library_path, "configs")
    for bm in config.bet_modes:
        side = os.path.join(cfg_dir, f"books_{bm.get_name()}.verification.json")
        if os.path.exists(side):
            os.replace(side, side + ".stale")
    execute_all_tests(config)
    failures = []
    exact = {}
    for bm in config.bet_modes:
        name, cost = bm.get_name(), Fraction(bm.get_cost()).limit_denominator()
        book = os.path.join(config.publish_path, f"books_{name}.jsonl.zst")
        payouts, ids = book_payouts(book)
        if not a.dir:
            side = os.path.join(cfg_dir, f"books_{name}.verification.json")
            with open(side, "w", encoding="UTF-8") as f:
                json.dump({"payout_hash": hashlib.md5(pickle.dumps(payouts)).hexdigest(),
                           "file_hash": get_sha_256(book), "num_entries": len(payouts)}, f, indent=2)
            if os.path.exists(side + ".stale"):
                os.remove(side + ".stale")
        elif os.path.exists(os.path.join(cfg_dir, f"books_{name}.verification.json.stale")):
            # another folder was checked: the library's own sidecars go back as they were
            os.replace(os.path.join(cfg_dir, f"books_{name}.verification.json.stale"),
                       os.path.join(cfg_dir, f"books_{name}.verification.json"))
        rows = [[int(x) for x in line.split(",")] for line in
                open(os.path.join(config.publish_path, f"lookUpTable_{name}_0.csv"), encoding="utf-8") if line.strip()]
        W = sum(w for _, w, _ in rows)
        rtp = Fraction(sum(w * p for _, w, p in rows), W * 100 * cost)
        mean = Fraction(sum(w * p for _, w, p in rows), W * 100)
        var = float(Fraction(sum(w * p * p for _, w, p in rows), W * 10000) - mean * mean)
        hit = Fraction(sum(w for _, w, p in rows if p > 0), W)
        cap = Fraction(sum(w for _, w, p in rows if p >= config.wincap * 100), W)
        top = max(rows, key=lambda r: r[1])
        exact[name] = {"rtp": rtp, "std": var ** 0.5, "hit": hit, "cap": cap, "weights": W, "books": len(rows),
                       "most": Fraction(top[1], W), "most_id": top[0], "max": max(p for _, _, p in rows)}
        checks = {
            "ids are 0..n-1 in order, books and table alike": ids == list(range(len(ids))) and [r[0] for r in rows] == ids,
            "book payouts == table payouts": payouts == [r[2] for r in rows],
            "100,000+ books": len(rows) >= 100000,
            "rtp <= 0.967 (never over)": rtp <= RTP_CEILING,
            "rtp >= 0.9669999": rtp >= RTP_CEILING - Fraction(1, 10**7),
            "rtp inside Stake's 96.0% - 96.7% band": Fraction("0.96") <= rtp <= RTP_CEILING,
            "max win is 1,000,000 (10,000x)": exact[name]["max"] == int(config.wincap * 100),
            "max win more often than 1 in 10,000,000": cap > Fraction(1, 10**7),
            "wins more often than 1 in 50": hit > Fraction(1, 50),
            "payouts in 0.1x steps": all(p % 10 == 0 for _, _, p in rows),
            "sum of weights < 2^64": W < 2**64,
            "no zero or negative weight": all(w > 0 for _, w, _ in rows),
        }
        if name == "base":
            checks["base std >= 0.6"] = exact[name]["std"] >= 0.6
        for what, ok in checks.items():
            if not ok:
                failures.append(f"{name}: {what}")
    rtps = [float(e["rtp"]) for e in exact.values()]
    if max(rtps) - min(rtps) > 0.005:
        failures.append(f"mode RTPs differ by {max(rtps) - min(rtps):.5f} (> 0.005)")

    stats = json.load(open(os.path.join(config.library_path, "stats_summary.json"), encoding="UTF-8"))
    print("\nSDK statistics (utils/rgs_verification, rounded to 3 places by the SDK):")
    print("mode           " + "  ".join(f"{k:>11}" for k in KEYS))
    for name, s in stats.items():
        print(f"{name:<14} " + "  ".join(f"{s.get(k) if not isinstance(s.get(k), float) else round(s.get(k), 6):>11}"
                                        for k in KEYS))
    print("\n3-star limits: rtp <= 0.967, etl10k <= 0.8, etl40b <= 0.9, prob5k <= 0.01, prob10k <= 0.005, cvar <= 800")
    for name, s in stats.items():
        over = {k: s[k] for k, lim in LIMITS.items() if s.get(k) is not None and s[k] > lim}
        print(f"  {name:<13} " + ("all within the 3-star limits" if not over else
                                  "OVER: " + ", ".join(f"{k} {v} (limit {LIMITS[k]})" for k, v in over.items())))
    print("\nExact (integer arithmetic on the tables):")
    for name, e in exact.items():
        print(f"  {name:<13} rtp {float(e['rtp']):.12f}  hit rate 1 in {float(1 / e['hit']):.3f}  std {e['std']:.2f}x  "
              f"max win 1 in {float(1 / e['cap']):,.0f}  most-drawn book id {e['most_id']} (1 in {float(1 / e['most']):,.0f})  "
              f"books {e['books']:,}  weight sum {e['weights']:.3e}")
    print(f"  mode RTP spread {max(rtps) - min(rtps):.2e}")
    print("\n" + ("ALL PUBLISH REQUIREMENTS MET" if not failures else "FAILURES:\n  " + "\n  ".join(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
