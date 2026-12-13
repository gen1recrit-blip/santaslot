"""Builds the private test page: the engine front as it ships, plus the in-browser stand-in RGS
(mockrgs.js) and a sample of real rounds per mode (data/books_<mode>.json). TEST ONLY: none of
this goes to engine.io.

    python tools/test_page.py <publish_files dir> <out dir>

The sample is stratified by payout: the mode's optimised table is cut into N slices of equal
probability, and one book is drawn from each slice by its weight. Picked evenly (as mockrgs.js
does), the sample then plays like the real table.
"""
import bisect, io, json, os, random, shutil, sys
import zstandard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT = os.path.join(ROOT, "front")
N = {"base": 340, "bonus": 220, "christmas": 220, "extremebonus": 220, "miracle": 180}
CAP = 15 * 1024 * 1024          # per data file
TAG = '<script src="mockrgs.js"></script>'
BEFORE = '<script src="rgs.js"></script>'

MOCK = r'''/* TEST ONLY - an in-browser stand-in RGS for the private test page. Never ships to engine.io.
   Plays real rounds from data/books_<mode>.json (a weighted sample of the v18 math). */
(() => {
  const q = new URLSearchParams(location.search);
  if (q.get("rgs_url")) return;   // a real RGS was given: stay out of the way
  const HOST = "https://mock.rgs.local";
  q.set("rgs_url", HOST); if (!q.get("sessionID")) q.set("sessionID", "test"); if (!q.get("currency")) q.set("currency", "USD");
  history.replaceState(null, "", location.pathname + "?" + q.toString() + location.hash);
  const UNIT = 1000000, COST = { base: 1, bonus: 100, christmas: 250, extremebonus: 400, miracle: 600 };
  const books = {};
  const load = m => books[m] || (books[m] = fetch("data/books_" + m + ".json").then(r => r.json()));
  let balance = 1000 * UNIT, open = null;
  const wallet = () => ({ amount: balance, currency: "USD" });
  const reply = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
  const realFetch = window.fetch.bind(window);
  window.fetch = async (url, init) => {
    const u = String(url && url.url || url);
    if (!u.startsWith(HOST)) return realFetch(url, init);
    const path = u.slice(HOST.length).split("?")[0];
    const body = init && init.body ? JSON.parse(init.body) : {};
    await new Promise(r => setTimeout(r, 60));
    if (path === "/wallet/authenticate") return reply({ balance: wallet(), round: null, config: {
      minBet: 100000, maxBet: 1000 * UNIT, stepBet: 10000, defaultBetLevel: UNIT,
      betLevels: [100000, 200000, 400000, 600000, 800000, UNIT, 2 * UNIT, 4 * UNIT, 10 * UNIT, 20 * UNIT, 50 * UNIT, 100 * UNIT],
      jurisdiction: { socialCasino: q.get("social") === "true" } } });
    if (path === "/wallet/balance") return reply({ balance: wallet() });
    if (path === "/wallet/play") {
      const mode = body.mode || "base", amt = Math.round(body.amount), cost = Math.round(amt * (COST[mode] || 1));
      if (cost > balance) return reply({ code: "ERR_IPB", message: "Insufficient balance" }, 400);
      balance -= cost;
      const list = await load(mode), b = (window.__pick && window.__pick(list, mode)) || list[Math.floor(Math.random() * list.length)];
      const pm = b.payoutMultiplier || 0, payout = Math.round(amt * pm / 100);
      const round = { betID: Math.floor(Math.random() * 1e9), amount: amt, payout, payoutMultiplier: pm / 100, active: pm > 0, mode, state: b.events };
      open = pm > 0 ? round : null;
      return reply({ balance: wallet(), round });
    }
    if (path === "/wallet/end-round") {
      if (!open) return reply({ code: "ERR_VAL", message: "no active round" }, 400);
      balance += open.payout; open = null;
      return reply({ balance: wallet() });
    }
    if (path === "/bet/event") return reply({ event: body.event });
    return reply({ code: "ERR_VAL", message: "unknown" }, 404);
  };
})();
'''


def lut(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            i, w, p = line.strip().split(",")
            rows.append((int(i), int(w), int(p)))
    return rows


def pick_ids(rows, n, rng):
    """One book from each of n equal-probability slices of the table sorted by payout."""
    rows = sorted(rows, key=lambda r: (r[2], r[0]))
    cum, t = [], 0
    for r in rows:
        t += r[1]; cum.append(t)
    ids = []
    for k in range(n):
        x = (k + rng.random()) / n * t
        ids.append(rows[min(bisect.bisect_right(cum, x), len(rows) - 1)][0])
    return ids, sum(rows[min(bisect.bisect_right(cum, (k + .5) / n * t), len(rows) - 1)][2] for k in range(n)) / n / 100


def books_of(path, want):
    out = {}
    with open(path, "rb") as fh:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="utf-8"):
            if not line.strip():
                continue
            b = json.loads(line)
            if b["id"] in want:
                out[b["id"]] = b
                if len(out) == len(want):
                    break
    return out


def main():
    pub, out = sys.argv[1], sys.argv[2]
    if os.path.isdir(out):
        shutil.rmtree(out)
    shutil.copytree(FRONT, out)
    page = os.path.join(out, "index.html")
    src = open(page, encoding="utf-8", newline="").read()
    assert src.count(BEFORE) == 1 and TAG not in src
    nl = "\r\n" if "\r\n" in src else "\n"
    open(page, "w", encoding="utf-8", newline="").write(src.replace(BEFORE, TAG + nl + BEFORE))
    open(os.path.join(out, "mockrgs.js"), "w", encoding="utf-8", newline="\n").write(MOCK)
    os.makedirs(os.path.join(out, "data"))
    modes = json.load(open(os.path.join(pub, "index.json"), encoding="utf-8"))["modes"]
    rng = random.Random(18)
    for m in modes:
        name = m["name"]
        rows = lut(os.path.join(pub, m["weights"]))
        n = N[name]
        while True:
            ids, mean = pick_ids(rows, n, rng)
            got = books_of(os.path.join(pub, m["events"]), set(ids))
            sample = [got[i] for i in ids]            # a book twice if its slice is wide (the dead spin)
            rng.shuffle(sample)
            blob = json.dumps(sample, separators=(",", ":"))
            if len(blob) <= CAP or n <= 60:
                break
            n = int(n * .8)
        open(os.path.join(out, "data", "books_" + name + ".json"), "w", encoding="utf-8").write(blob)
        pays = [b["payoutMultiplier"] / 100 for b in sample]
        print(f"{name:13s} books {len(sample):3d} distinct {len(set(ids)):3d} bytes {len(blob):9d} "
              f"sample mean {sum(pays) / len(pays):8.2f}x (cost {m['cost']}) max {max(pays):.1f}x zero {sum(p == 0 for p in pays)}")
    files = sum(len(fs) for _, _, fs in os.walk(out))
    print("files", files)


if __name__ == "__main__":
    main()
