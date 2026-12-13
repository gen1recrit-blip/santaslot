"""The SDK's risk statistics for the lookup tables in a folder (no books read).  python lutstats.py <dir>"""
import sys, json
sys.path.insert(0, "W:/math-sdk")
from utils.analysis.distribution_functions import make_win_distribution, get_etl_cvar_p5k_10k_vales, get_distribution_moments
d = sys.argv[1]
idx = json.load(open(d + "/index.json"))
print(f"{'mode':13s} {'rtp':>12s} {'hit 1 in':>9s} {'std':>8s} {'cap 1 in':>10s} {'prob5k':>8s} {'prob10k':>8s} {'etl40b':>7s} {'etl10k':>7s} {'cvar':>7s}   (limits .01 .005 .9 .8 800)")
for m in idx["modes"]:
    cost = float(m["cost"])
    dist = make_win_distribution(f"{d}/{m['weights']}")
    p5k, p10k, etl10k, etl40, cvar = get_etl_cvar_p5k_10k_vales(dist, cost, sum(dist.values()))
    var, std, skew, kurt = get_distribution_moments(dist, cost)
    rtp = sum(w * p for w, p in dist.items()) / cost
    hit = 1 - dist.get(0.0, 0)
    cap = dist.get(10000.0, 0)
    flag = lambda v, lim: f"{v:.4f}{'!' if v > lim else ''}"
    print(f"{m['name']:13s} {rtp:12.9f} {1 / hit:9.3f} {std:8.2f} {1 / cap if cap else float('inf'):10.0f} {flag(p5k, .01):>8s} {flag(p10k, .005):>8s} {flag(etl40, .9):>7s} {flag(etl10k, .8):>7s} {cvar:7.1f}{'!' if cvar > 800 else ''}")
