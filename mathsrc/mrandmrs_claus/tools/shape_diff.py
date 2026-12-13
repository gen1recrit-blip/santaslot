"""Diff the event shapes of two published book sets (v17 reference vs a new set), per mode.

For every event type: every key path (nested, lists as []), the JSON types seen at it, whether the key is
always present, the values of the enum-like string fields, and the event-type bigrams (what follows what).
Compact winInfo wins (arrays) are described by index.

    python shape_diff.py <ref dir> <new dir> [--modes base bonus ...] [--max N]   (N books per mode per side; 0 = all)
    python shape_diff.py --dump <dir> [--modes ...]                               (print one side's shapes)
"""
import argparse, io, json, sys, collections
import zstandard

ENUM_KEYS = {"gameType", "reason", "kind", "from", "to", "name"}

def books(d, mode, limit=0):
    with open(f"{d}/books_{mode}.jsonl.zst", "rb") as f:
        r = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f, read_across_frames=True), encoding="utf-8")
        for n, line in enumerate(r):
            if limit and n >= limit:
                break
            if line.strip():
                yield json.loads(line)

def tname(v):
    if v is None: return "null"
    if isinstance(v, bool): return "bool"
    if isinstance(v, int): return "int"
    if isinstance(v, float): return "float"
    if isinstance(v, str): return "str"
    if isinstance(v, list): return "list"
    return "obj"

def walk(v, path, acc, enums):
    acc[path][tname(v)] += 1
    if isinstance(v, dict):
        acc[path + "{keys}"][",".join(sorted(v))] += 1
        for k, x in v.items():
            if k in ENUM_KEYS and isinstance(x, str):
                enums[path + "." + k][x] += 1
            walk(x, path + "." + k, acc, enums)
    elif isinstance(v, list):
        fixed = path.endswith("wins[]") and v and isinstance(v[0], str)   # a compact win: positional
        for i, x in enumerate(v):
            walk(x, path + (f"[{i}]" if fixed else "[]"), acc, enums)

def shapes(d, mode, limit):
    acc = collections.defaultdict(collections.Counter)
    enums = collections.defaultdict(collections.Counter)
    bigr = collections.Counter(); top = collections.Counter(); n_ev = collections.Counter()
    for b in books(d, mode, limit):
        top[",".join(b.keys())] += 1
        for k, x in b.items():
            if k != "events":
                acc["<book>." + k][tname(x)] += 1
        prev = "<start>"
        for i, e in enumerate(b["events"]):
            t = e["type"] + (":" + e["kind"] if e["type"] == "wallDrop" else "")
            assert e["index"] == i, f"event index not sequential in {mode} book {b['id']}"
            n_ev[t] += 1
            walk(e, e["type"], acc, enums)
            bigr[(prev, t)] += 1
            prev = t
        bigr[(prev, "<end>")] += 1
    return acc, enums, bigr, top, n_ev

def describe(acc, enums, top, n_ev):
    out = {}
    for p, c in acc.items():
        out[p] = "|".join(sorted(c))
    for p, c in enums.items():
        out["enum " + p] = "|".join(sorted(c))
    out["<book keys in order>"] = " ; ".join(sorted(top))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="*")
    ap.add_argument("--dump")
    ap.add_argument("--modes", nargs="+", default=["base", "bonus", "christmas", "extremebonus", "miracle"])
    ap.add_argument("--max", type=int, default=0)
    a = ap.parse_args()
    if a.dump:
        for m in a.modes:
            acc, enums, bigr, top, n_ev = shapes(a.dump, m, a.max)
            print(f"===== {m}")
            for p, v in sorted(describe(acc, enums, top, n_ev).items()):
                print(f"  {p}: {v}")
            print("  bigrams:", ", ".join(f"{x}>{y}" for (x, y) in sorted(bigr)))
        return
    ref, new = a.dirs
    bad = 0
    for m in a.modes:
        ra, re_, rb, rt, rn = shapes(ref, m, a.max)
        na, ne, nb, nt, nn = shapes(new, m, a.max)
        rd, nd = describe(ra, re_, rt, rn), describe(na, ne, nt, nn)
        print(f"===== {m}: event types ref {sorted(rn)}")
        print(f"      event types new {sorted(nn)}")
        print(f"  only in ref: {sorted(set(rn) - set(nn))}   only in new: {sorted(set(nn) - set(rn))}")
        diffs = []
        gone = set(rn) - set(nn) | set(nn) - set(rn)          # event types on one side only: one line above
        rbase, nbase = {t.split(":")[0] for t in rn}, {t.split(":")[0] for t in nn}
        gone_types = rbase ^ nbase                              # e.g. wallDrop where the only kind was toss
        allowed = 0
        for p in sorted(set(rd) | set(nd)):
            if rd.get(p) != nd.get(p):
                ev = p.replace("enum ", "").split(".")[0].split("{")[0].split("[")[0]
                if ev in gone_types:
                    continue
                x, y = rd.get(p, "-"), nd.get(p, "-")
                ok = ""
                if p.endswith(".name") and set(y.split("|")) - set(x.split("|")) <= {"W"} and (set(x.split("|")) <= set(y.split("|")) or a.max):
                    ok = "allowed: the Star Wild W"
                elif p.endswith(".wild") or (p.endswith("[][]{keys}") and set(y.split("|")) - set(x.split("|")) == {"name,wild"}):
                    ok = "allowed: W symbols carry wild:true"
                elif p == "lineMults.step" or (p == "lineMults{keys}" and all("step" in k or k in x.split("|") for k in y.split("|"))):
                    ok = "allowed: step on cluster-drop lineMults"
                elif p == "enum wallDrop.kind" and set(y.split("|")) <= {"cover", "-"}:
                    ok = "allowed: no toss"
                elif p.startswith("enum ") and set(y.split("|")) <= set(x.split("|")):
                    ok = "subset of v17's values (sample)"
                elif y == "-" and (p.endswith(".scatter_extreme") or p.endswith(".scatter")):
                    ok = "no such symbol met in this sample"
                elif p.endswith("[][]{keys}") and set(y.split("|")) - {"name,wild"} <= set(x.split("|")):
                    ok = "allowed: W symbols carry wild:true (and a v17 shape not met in this sample)"
                diffs.append((p, x, y, ok))
                allowed += bool(ok)
        for p, x, y, ok in diffs:
            print(f"  {'ok  ' if ok else 'DIFF'} {p}: ref [{x}] new [{y}]{'   <- ' + ok if ok else ''}")
        diffs = [d for d in diffs if not d[3]]
        nbg = sorted(set(nb) - set(rb)); rbg = sorted(set(rb) - set(nb))
        print(f"  bigrams only in new: {', '.join(f'{x}>{y} ({nb[(x, y)]})' for x, y in nbg) or 'none'}")
        print(f"  bigrams only in ref: {', '.join(f'{x}>{y} ({rb[(x, y)]})' for x, y in rbg) or 'none'}")
        print(f"  {len(diffs)} shape differences")
        bad += len(diffs)
    print(f"\nTOTAL shape differences: {bad}")

if __name__ == "__main__":
    main()
