"""The finishing steps after an optimisation, on the exact files in library/publish_files, at most 2
processes at a time (one per mode where a step works per mode). No shell backgrounding: a thread pool
starts the children and waits for every one of them.

    python finish_par.py <tag> [--shape-max N] [--skip-analysis]

Order: tilt_lut (Christmas Miracle's per-book table) -> finish_luts (twice: the second run must change nothing) -> shrink_books + --check per mode, .orig
moved to library/books_orig (skipped for modes already shrunk since the last simulation) -> check_books
per mode -> verify_publish (one process) alongside analyze_books per mode -> shape diff against v17.
Every child's output goes to finish_<tag>/<step>_<mode>.log and is echoed here when it ends.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PY = sys.executable
G = "W:/math-sdk/games/mrandmrs_claus"
P = G + "/library/publish_files"
S = os.path.dirname(os.path.abspath(__file__))
TOOLS = "W:/tools"
MODES = ["bonus", "christmas", "extremebonus", "base", "miracle"]   # the big files first
ENV = {**os.environ, "PYTHONPATH": "W:/math-sdk", "PYTHONUNBUFFERED": "1"}
FAILED = []


def run(name, cmds, cwd=None):
    """Run the commands one after another; stop at the first that fails. Returns (name, ok, seconds)."""
    t0 = time.time()
    log = os.path.join(LOGS, name + ".log")
    ok = True
    with open(log, "w", encoding="utf-8") as fh:
        for cmd in cmds:
            fh.write("$ " + " ".join(cmd) + "\n"); fh.flush()
            if cmd[0] == "MOVE":
                os.replace(cmd[1], cmd[2])
                continue
            r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=cwd, env=ENV)
            if r.returncode != 0:
                fh.write(f"EXIT CODE {r.returncode}\n")
                ok = False
                break
    return name, ok, time.time() - t0


def stage(title, jobs, workers=2):
    print(f"\n===== {title}  [{time.strftime('%H:%M:%S')}]", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for name, ok, secs in pool.map(lambda j: run(*j), jobs):
            print(f"--- {name}: {'ok' if ok else 'FAILED'} in {secs:.0f} s", flush=True)
            print(open(os.path.join(LOGS, name + ".log"), encoding="utf-8", errors="replace").read().rstrip(), flush=True)
            if not ok:
                FAILED.append(name)


ap = argparse.ArgumentParser()
ap.add_argument("tag")
ap.add_argument("--shape-max", type=int, default=20000)
ap.add_argument("--skip-analysis", action="store_true")
ap.add_argument("--shrink-check", action="store_true", help="also run shrink_books.py --check against the originals")
ap.add_argument("--luts-twice", action="store_true", help="run finish_luts.py a second time (it must change nothing)")
a = ap.parse_args()
LOGS = os.path.join(S, "finish_" + a.tag)
os.makedirs(LOGS, exist_ok=True)
os.makedirs(G + "/library/books_orig", exist_ok=True)

# Christmas Miracle's table is weighted per book by tilt_lut.py (the optimiser's own Miracle table is kept
# beside the logs for the report); it depends only on the payouts, so running it again changes nothing.
import shutil
if not os.path.exists(os.path.join(LOGS, "lookUpTable_miracle_0.optimiser.csv")):
    shutil.copy2(P + "/lookUpTable_miracle_0.csv", os.path.join(LOGS, "lookUpTable_miracle_0.optimiser.csv"))
stage("tilt_lut (Christmas Miracle, per book)", [("tilt_lut", [[PY, "tilt_lut.py"], [PY, "tilt_lut.py", "--dry-run"]], G)], 1)
lut = [PY, TOOLS + "/finish_luts.py", P, "--rare-wall-modes", "base"]
stage("finish_luts", [("finish_luts", [lut, lut] if a.luts_twice else [lut])], 1)

jobs = []
for m in MODES:
    book = f"{P}/books_{m}.jsonl.zst"
    kept = f"{G}/library/books_orig/books_{m}.jsonl.zst.orig"
    if os.path.exists(kept):
        print(f"already shrunk since the last simulation: {m}")
        continue
    jobs.append((f"shrink_{m}", [[PY, TOOLS + "/shrink_books.py", book]]
                 + ([[PY, TOOLS + "/shrink_books.py", book, "--check"]] if a.shrink_check else [])
                 + [["MOVE", book + ".orig", kept]]))
if jobs:
    stage("shrink_books, originals moved out of publish_files", jobs)
if FAILED:
    sys.exit("stopped: " + ", ".join(FAILED))

stage("check_books", [(f"check_{m}", [[PY, TOOLS + "/check_books.py", f"{P}/books_{m}.jsonl.zst",
                                       "--lut", f"{P}/lookUpTable_{m}_0.csv"]]) for m in MODES])

jobs = [("verify_publish", [[PY, "verify_publish.py"]], G)]
if not a.skip_analysis:
    jobs += [(f"analyze_{m}", [[PY, "analyze_books.py", m, "--json", f"{LOGS}/analysis_{m}.json"]], G) for m in MODES]
stage("verify_publish + analyze_books", jobs)
if not a.skip_analysis:
    merged = []
    for m in ["base", "bonus", "christmas", "extremebonus", "miracle"]:
        f = f"{LOGS}/analysis_{m}.json"
        if os.path.exists(f):
            merged += json.load(open(f, encoding="utf-8"))
    json.dump(merged, open(os.path.join(S, f"analysis_{a.tag}.json"), "w", encoding="utf-8"), indent=1)

stage("shape diff against v17's published books", [("shape_diff", [[PY, S + "/shape_diff.py", "X:/math", P, "--max", str(a.shape_max)]])], 1)
print("\npublish_files:")
for f in sorted(os.listdir(P)):
    print(f"  {os.path.getsize(os.path.join(P, f)):>14,}  {f}")
print("\n===== finish done" + (" - FAILED: " + ", ".join(FAILED) if FAILED else " - every step ok") + f"  [{time.strftime('%H:%M:%S')}]")
sys.exit(1 if FAILED else 0)
