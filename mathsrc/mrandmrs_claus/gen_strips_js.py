"""Write the client's strips.js from this game's reel CSVs (same form as v17's front/strips.js).

The RGS serves no strips endpoint, so the blurred spin-through the client shows while the reels turn ships
with the client as STRIP_SETS. Only the strips a player can see are included (the wincap strip is the
simulator's alone).

    python gen_strips_js.py <out path, e.g. X:/math_v18/strips.js>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REELS = os.path.join(HERE, "reels")
SHIPPED = ["BR0", "BRE", "BRM", "FR0", "FRX", "FRE"]
MATH_VERSION = 18


def read_strip(name):
    with open(os.path.join(REELS, name + ".csv"), encoding="utf-8") as fh:
        rows = [line.strip().split(",") for line in fh if line.strip()]
    return [list(r) for r in zip(*rows)]


def main():
    out = sys.argv[1]
    sets = {name: read_strip(name) for name in SHIPPED}
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"/* Reel strips for the 7 x 5 board (math v{MATH_VERSION}), from math-sdk/games/mrandmrs_claus/reels/*.csv.\n")
        fh.write("   The RGS serves no strips endpoint, so the blurred spin-through ships with the client.\n")
        fh.write("   BR0 base, BRE base with Frost Scatters, BRM Christmas Miracle, FR0 Snowed In, FRX Christmas Morning,\n")
        fh.write("   FRE The Blizzard. New in v18: W, the Star Wild. */\n")
        fh.write("const STRIP_SETS = " + json.dumps(sets, separators=(",", ":")) + ";\n")
    print("wrote", out, {k: (len(v), len(v[0])) for k, v in sets.items()})


if __name__ == "__main__":
    main()
