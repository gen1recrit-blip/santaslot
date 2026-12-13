"""Tuning harness: natural (unoptimised) statistics of one mode/criteria, no books written.

    python tune.py <mode> <criteria> <sims> [--set key=json ...] [--procs 4] [--tag name]

Overrides (--set): wilds={"FR0":2}  multis={"FR0":3}  light_up={"1":{"1.25":60,..},..}  table.snowed={...}
                   open_counts={...} open_values={...}  touch_chance=0.03  ice_grow=5 miracle_value=150
"""
import sys, time, json, argparse, importlib.util, statistics
from multiprocessing import Pool
sys.path.insert(0, "W:/math-sdk"); sys.path.insert(0, "W:/math-sdk/games/mrandmrs_claus")
import src.config.paths as P
P.PROJECT_PATH = P.PATH_TO_ENGINE = "W:/math-sdk"; P.PATH_TO_GAMES = "W:/math-sdk/games"


def num(k):
    f = float(k)
    return int(f) if f == int(f) else f


def build(over):
    from gamestate import GameState
    from game_config import GameConfig
    from src.wins.win_manager import WinManager
    cfg = GameConfig()
    if "wilds" in over or "multis" in over:
        spec = importlib.util.spec_from_file_location("gen_reels", "W:/math-sdk/games/mrandmrs_claus/reels/gen_reels.py")
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        g.WILDS.update(over.get("wilds", {})); g.MULTIS.update(over.get("multis", {}))
        for name, reels in g.build_all().items():
            cfg.reels[name] = reels
    if "light_up" in over:
        cfg.light_up = {int(s): {num(k): w for k, w in t.items()} for s, t in over["light_up"].items()}
        cfg.light_up_max_step = max(cfg.light_up)
    for k, v in over.items():
        if k.startswith("table."):
            t = cfg.mult_tables[k[6:]]; t.clear(); t.update({num(a): b for a, b in v.items()})
    if "open_counts" in over: cfg.open_present_counts = {int(k): w for k, w in over["open_counts"].items()}
    if "open_values" in over: cfg.open_present_values = {num(k): w for k, w in over["open_values"].items()}
    for k in ("ice_grow", "miracle_value"):
        if k in over: setattr(cfg, k, over[k])
    if "touch_chance" in over:
        for bm in cfg.bet_modes:
            for d in bm.get_distributions():
                if 0 < d._conditions.get("touch_chance", 0) < 1: d._conditions["touch_chance"] = over["touch_chance"]
    gs = GameState(cfg)
    gs.win_manager = WinManager(cfg.basegame_type, cfg.freegame_type, cfg.wincap)
    return cfg, gs


def work(a):
    mode, crit, lo, hi, over = a
    cfg, gs = build(over)
    gs.betmode = mode; gs.criteria = crit
    out = []; reps = [0, 0]   # repeats: zero-win, other
    orig = gs.check_repeat
    def cr():
        orig()
        if gs.repeat:
            reps[0 if gs.final_win == 0 and not gs.triggered_freegame else 1] += 1
    gs.check_repeat = cr
    for sim in range(lo, hi):
        gs.run_spin(sim)
        b = gs.book
        steps = 0; touch = 0; fs = 0; wildwin = 0
        for e in b.events:
            t = e["type"]
            if t == "lineMults" and "step" in e: steps = max(steps, e["step"])
            elif t == "clausTouch": touch = 1
            elif t == "updateFreeSpin": fs = e["total"]
        out.append((gs.final_win, b.basegame_wins, steps, touch, fs, gs.bonus_type, len(b.events)))
    return out, reps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode"); ap.add_argument("criteria"); ap.add_argument("sims", type=int)
    ap.add_argument("--set", nargs="*", default=[]); ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--tag", default=""); ap.add_argument("--seed0", type=int, default=0)
    a = ap.parse_args()
    over = {}
    for s in a.set:
        k, v = s.split("=", 1); over[k] = json.loads(v)
    from game_config import COSTS
    cost = COSTS[a.mode]; target = cost * 0.967
    n = a.sims // a.procs
    t = time.time()
    with Pool(a.procs) as pool:
        res = pool.map(work, [(a.mode, a.criteria, a.seed0 + i * n, a.seed0 + (i + 1) * n, over) for i in range(a.procs)])
    rows = [r for out, _ in res for r in out]; reps = [sum(r[i] for _, r in res) for i in (0, 1)]
    wins = sorted(r[0] for r in rows); N = len(wins)
    cap = sum(1 for w in wins if w >= 10000)
    nocap = [w for w in wins if w < 10000]
    mean = sum(wins) / N; mean_nc = sum(nocap) / max(len(nocap), 1)
    q = lambda p: wins[min(N - 1, int(p * N))]
    se = statistics.pstdev(wins) / N ** 0.5
    print(f"[{a.tag or a.mode + '/' + a.criteria}] {json.dumps(over) if over else ''}")
    print(f"  sims {N}  time {time.time() - t:.0f}s  mean {mean:.2f} (+-{se:.2f}) = {mean / target:.3f} of target {target:g};  without cap books {mean_nc:.2f} = {mean_nc / target:.3f}")
    print(f"  cap {cap} (1 in {N / cap if cap else float('inf'):.0f})  median {q(.5):.1f}  p10 {q(.1):.1f} p25 {q(.25):.1f} p75 {q(.75):.1f} p90 {q(.9):.1f} p99 {q(.99):.1f}  max {wins[-1]:.0f}")
    print(f"  P(win>=cost) {sum(1 for w in wins if w >= cost) / N:.3f}  P(>=1000x) {sum(1 for w in wins if w >= 1000) / N:.4f}  P(>=5000x) {sum(1 for w in wins if w >= 5000) / N:.4f}  mean/median {mean_nc / max(q(.5), 1e-9):.1f}")
    print(f"  repeats: zero-win {reps[0]} other {reps[1]}  -> natural hit rate 1 in {(N + reps[0]) / N:.2f} (plain criteria only)")
    st = [sum(1 for r in rows if r[2] >= s) / N for s in (1, 2, 3, 4)]
    print(f"  rounds reaching Light Up step>=1..4: {[round(x, 4) for x in st]}  touch {sum(r[3] for r in rows) / N:.4f}  mean events {sum(r[6] for r in rows) / N:.0f} max {max(r[6] for r in rows)}")
    fsr = [r[4] for r in rows if r[4]]
    if fsr: print(f"  mean total free spins {sum(fsr) / len(fsr):.2f}  base-spin win mean {sum(r[1] for r in rows) / N:.3f}")


if __name__ == "__main__":
    main()
