"""Makes the files for Stake Engine out of the model:  python3 make_books.py [modes ...]   ->  publish/
  1. scan   plays millions of numbered rounds and notes only their number and pay
  2. choose picks rounds of every size, also the rare big ones, and gives each a weight: its true share of all rounds
  3. fix    bends the weights a hair so that the mode pays back exactly RTP, with the top win as often as set in CAP_EVERY
  4. write  plays the chosen rounds again from their numbers and writes them down as events (EVENTS.md), packed with zstd
Weights are whole numbers that add up to about 10^15."""
import json, math, os, subprocess, sys, time, io
import numpy as np
import zstandard as zstd

H = os.path.dirname(os.path.abspath(__file__))
CFG = f'{H}/configs/A.json'
OUT = f'{H}/publish'
TMP = f'{H}/runs/scan'
RTP = 0.965
C = json.load(open(CFG))
COST = dict(base=1, boost=C['boost']['cost'], **C['prices'])
CAP = C['cap'] * 10                                     # in tenths of a bet, like all pays here
BOOKS = dict(base=500_000, boost=250_000, random=100_000, night=100_000, flood=100_000, free=100_000)
SCAN = dict(base=60_000_000, boost=20_000_000, random=5_000_000, night=5_000_000, flood=5_000_000, free=5_000_000)
ORD = 4_000_000                                         # this many ordinary spins are noted one by one
CAP_EVERY = dict(base=8_000_000, boost=1_800_000, random=55_000, night=5_000_000, flood=2_500_000, free=5_500)      # the rates of the long count, rounded; base a little more often (its own is 1 in 9.6 million), night set by hand
EDGES = [0, 1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000, 250_000, CAP, CAP + 1]      # tenths
REC = np.dtype([('no', '<u8'), ('pay', '<u4'), ('k', 'u1'), ('s', 'u1'), ('a', 'u1'), ('b', 'u1')])
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def scan(mode):
    f = f'{TMP}/{mode}.bin'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(CFG):
        os.makedirs(TMP, exist_ok=True)
        t = time.time()
        with open(f + '.part', 'wb') as o:
            subprocess.run(['nice', '-n', '15', f'{H}/model', CFG, 'scan', mode, str(SCAN[mode]), '0', str(ORD)], stdout=o, check=True)
        os.replace(f + '.part', f)
        log(mode, 'scanned', f'{SCAN[mode]:,} rounds in {time.time() - t:.0f}s')
    rec = np.fromfile(f, REC)
    more = f'{TMP}/{mode}_caps.bin'                       # top-win rounds from a much longer search, for variety: they share the weight of the top win
    return np.concatenate([rec, np.fromfile(more, REC)]) if os.path.exists(more) else rec


def top_rounds(mode, want):
    """rounds that really reach the top win, played by the same rules; found by letting big numbers come more often while searching"""
    n = 400_000
    have = np.zeros(0, REC)
    start = 1 << 62
    while len(have) < want:
        o = subprocess.run(['nice', '-n', '15', f'{H}/model', CFG, 'scan', mode, str(n), str(start), 'x', str(C['cap'])], stdout=subprocess.PIPE, check=True).stdout
        have = np.concatenate([have, np.frombuffer(o, REC)])
        start += n
        if start - (1 << 62) > 4e8:
            raise SystemExit(f'{mode}: no top win found')
    return have[:want]


def spread(pay, n, rng, power=.72):
    """which of the scanned rounds to keep: n in all, big wins in greater numbers than their share. gives index and share of each"""
    total = len(pay)
    if total <= n:
        return np.arange(total), np.full(total, 1 / total)
    b = np.digitize(pay, EDGES) - 1
    cnt = np.bincount(b, minlength=len(EDGES))
    want = np.where(cnt > 0, np.maximum(cnt, 1.) ** power, 0)
    take = np.zeros(len(cnt), int)
    left = n
    todo = [i for i in range(len(cnt)) if cnt[i]]
    while todo:                                         # small groups are taken whole, the rest is shared out
        s = want[todo].sum()
        full = [i for i in todo if cnt[i] <= left * want[i] / s]
        if not full:
            for i in todo:
                take[i] = max(1, int(left * want[i] / s))
            break
        for i in full:
            take[i] = cnt[i]
            left -= cnt[i]
            todo.remove(i)
    short = n - int(take.sum())                         # what rounding left over goes to the biggest groups
    for i in np.argsort(take - cnt):
        add = min(short, cnt[i] - take[i])
        take[i] += add
        short -= add
    idx, share = [], []
    for i in range(len(cnt)):
        if take[i]:
            w = np.flatnonzero(b == i)
            idx.append(rng.choice(w, take[i], replace=False) if take[i] < cnt[i] else w)
            share.append(np.full(take[i], cnt[i] / total / take[i]))
    return np.concatenate(idx), np.concatenate(share)


def bend(pay, w, mean):
    """w ~ (1 + pay)^t with the t that gives this mean"""
    x = np.log1p(pay / 10.)
    lo, hi = -1., 1.
    for _ in range(80):
        t = (lo + hi) / 2
        q = w * np.exp(t * x)
        q /= q.sum()
        if (q * pay).sum() / 10 < mean:
            lo = t
        else:
            hi = t
    return q, t


def group(rec, prob, mean, n, rng, cap_prob=0., label=''):
    """one kind of round: rounds kept, their probabilities (adding up to prob) and pays. The top win has its own probability"""
    cap = rec['pay'] >= CAP
    r = rec[~cap]
    i, s = spread(r['pay'], n, rng)
    r = r[i]
    p, t = bend(r['pay'].astype(float), s, (mean * prob - cap_prob * C['cap']) / (prob - cap_prob))
    log(f'   {label}: {len(r):,} rounds, probability {prob:.6g}, mean {mean:.4f}x, bent by {t:+.4f}')
    return r, p * (prob - cap_prob)


def make(mode):
    from report import data
    rng = np.random.default_rng(20261227)
    d = data('A')
    rec = scan(mode)
    cost, n = COST[mode], BOOKS[mode]
    parts = []                                          # (records, probabilities)
    if mode in ('base', 'boost'):
        r = d[mode]
        runs = json.load(open(f'{H}/runs/A_{mode}_2.json'))
        N = runs['rounds']
        nb = sum(runs[k]['bonuses'] for k in ('night', 'flood', 'free'))
        ordinary = r['spins_only']
        lose = 1 - 1 / r['hit']
        P = {k: runs[k]['bonuses'] / nb * sum(r['trig']) for k in ('night', 'flood', 'free')}
        od = C['bonus_odds']
        so = sum(od.values())
        P = {k: od[k] / so * sum(r['trig']) for k in P}
        share = [q / sum(r['trig']) for q in r['trig']]
        own = {k: runs['part_sum_tenths'][k] for k in P}
        # what a bonus is worth when it comes by itself: 10, 12 or 15 spins by the number of gates (the long bonus runs)
        val = {k: sum(q * a for q, a in zip(share, (d[k]['avg'], d[k]['avg2']['avg'], d[k]['avg5']['avg']))) for k in P}
        both = sum(P[k] * val[k] for k in P)
        log(mode, f'ordinary {100 * ordinary:.3f} + bonuses {100 * both:.3f} = {100 * (ordinary + both):.3f} of one bet, price {cost}, wanted {100 * RTP * cost:.3f}')
        lift = (RTP * cost - ordinary) / both           # the last hair goes into the bonuses
        log(mode, f'bonus pays x{lift:.5f}')
        o = rec[rec['k'] == 0]
        win = o[o['pay'] > 0]
        los = o[o['pay'] == 0]
        nbk = {k: int(n * .1 * f) for k, f in (('night', .45), ('flood', .28), ('free', .27))}
        # the opening spin of a bonus round can pay too: that money is in the ordinary part of the count
        open_pay = {}
        for i, k in enumerate(('night', 'flood', 'free'), 1):
            x = rec[rec['k'] == i]
            open_pay[k] = 0.
        p_bonus = sum(P.values())
        p_win = 1 - lose - p_bonus * float((rec[rec['k'] > 0]['pay'] > 0).mean())
        cap_total = 1 / CAP_EVERY[mode]
        caps = {k: P[k] * sum(q * c / m for q, (c, m) in zip(share, ((d[k]['caps'], d[k]['n']), d[k]['capn2'], d[k]['capn5']))) for k in P}
        cs = sum(caps.values())
        caps = {k: v / cs * cap_total for k, v in caps.items()}
        m_open = opening_share(mode)
        nw = int(n * .36)
        parts.append(group(win, p_win, (ordinary - p_bonus * m_open) / p_win, nw, rng, label='ordinary wins'))
        for i, k in enumerate(('night', 'flood', 'free'), 1):
            parts.append(group(rec[rec['k'] == i], P[k], val[k] * lift + m_open, nbk[k], rng, caps[k], label=k))
            if caps[k] > 0:
                have = rec[(rec['k'] == i) & (rec['pay'] >= CAP)][:40]
                if len(have):
                    parts.append((have, np.full(len(have), caps[k] / len(have))))
                else:                                   # give its share to the bonus that does reach it in the scan
                    log('   no top win of', k, 'in the scan, its share goes to free')
                    caps['free'] += caps[k]
                    caps[k] = 0.
                    parts[-1] = group(rec[rec['k'] == i], P[k], val[k] * lift + m_open, nbk[k], rng, 0., label=k + ' again')
        kept = sum(len(p[0]) for p in parts)
        i = rng.choice(len(los), n - kept, replace=False)
        parts.append((los[i], np.full(len(i), (1 - sum(p[1].sum() for p in parts)) / len(i))))
    else:
        cap = rec[rec['pay'] >= CAP]
        rate = 1 / CAP_EVERY[mode] if mode in CAP_EVERY else len(cap) / len(rec)
        k = min(len(cap), 40 if mode in ('night', 'flood') else 400)
        cap = cap[:k] if k >= 12 else np.concatenate([cap[:k], top_rounds(mode, 12 - k)])
        parts.append(group(rec, 1., RTP * cost, n - len(cap), rng, rate, label=mode))
        parts.append((cap, np.full(len(cap), rate / len(cap))))
    r = np.concatenate([p[0] for p in parts])
    p = np.concatenate([p[1] for p in parts])
    q = rng.permutation(len(r))
    return r[q], p[q]


def opening_share(mode):
    """what the opening spin itself pays, on average, when it starts a bonus"""
    f = f'{TMP}/{mode}_open.json'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(CFG):
        rec = scan(mode)
        b = rec[rec['k'] > 0][:20000]
        o = subprocess.run(['nice', '-n', '15', f'{H}/model', CFG, 'book', mode], input='\n'.join(f'{i} {x}' for i, x in enumerate(b['no'])), stdout=subprocess.PIPE, text=True, check=True).stdout
        s = 0
        for line in o.splitlines():
            head = line[:line.index('{"t":"gates"')]
            j = head.rfind('"total":')
            if j > 0:
                s += int(head[j + 8:head.index('}', j)])
        json.dump(dict(mean=s / 100 / len(b)), open(f, 'w'))
    return json.load(open(f))['mean']


def whole(p, pay, cost):
    """whole-number weights that pay back RTP to about one part in 10^12"""
    w = np.maximum(1, np.rint(p / p.sum() * 1e15)).astype(object)
    pay100 = [int(x) * 10 for x in pay]
    target = lambda: sum(a * b for a, b in zip(w, pay100)) - RTP_N * cost * sum(w) * 100 // RTP_D
    RTP_N, RTP_D = 965, 1000
    small = max((i for i in range(len(w)) if 0 < pay100[i] < 100 * cost * RTP), key=lambda i: w[i])      # one light round and one heavy one take up the rest
    zero = max((i for i in range(len(w)) if pay100[i] < pay100[small]), key=lambda i: w[i])
    for _ in range(4):
        w[small] -= target() // (pay100[small] - pay100[zero])
        w[zero] += 0
        d = target()
        k = d // (pay100[small] - pay100[zero])
        w[small] -= k
        w[zero] += k
    return [int(x) for x in w], pay100


def write(mode, r, p):
    os.makedirs(OUT, exist_ok=True)
    w, pay100 = whole(p, r['pay'], COST[mode])
    lut = f'{OUT}/lookUpTable_{mode}_0.csv'
    with open(lut + '.part', 'w') as f:
        f.writelines(f'{i},{a},{b}\n' for i, (a, b) in enumerate(zip(w, pay100)))
    t = time.time()
    lst = f'{TMP}/{mode}.list'
    with open(lst, 'w') as f:
        f.writelines(f'{i} {x}\n' for i, x in enumerate(r['no'].tolist()))
    proc = subprocess.Popen(['nice', '-n', '15', f'{H}/model', CFG, 'book', mode], stdin=open(lst), stdout=subprocess.PIPE, bufsize=1 << 20)
    out = f'{OUT}/books_{mode}.jsonl.zst'
    raw = 0
    with open(out + '.part', 'wb') as f, zstd.ZstdCompressor(level=9).stream_writer(f) as z:
        while True:
            b = proc.stdout.read(1 << 20)
            if not b:
                break
            raw += len(b)
            z.write(b)
    if proc.wait():
        raise SystemExit(f'{mode}: writing the rounds failed')
    os.replace(lut + '.part', lut)
    os.replace(out + '.part', out)
    log(mode, f'{len(w):,} rounds written, {raw / 1e9:.2f} GB, packed {os.path.getsize(out) / 1e6:.0f} MB, {time.time() - t:.0f}s')


def index():
    order = ['base', 'boost', 'random', 'night', 'flood', 'free']
    json.dump(dict(modes=[dict(name=m, cost=float(COST[m]), events=f'books_{m}.jsonl.zst', weights=f'lookUpTable_{m}_0.csv') for m in order]), open(f'{OUT}/index.json', 'w'), indent=1)


if __name__ == '__main__':
    for m in sys.argv[1:] or ['night', 'flood', 'free', 'random', 'base', 'boost']:
        r, p = make(m)
        write(m, r, p)
    index()
