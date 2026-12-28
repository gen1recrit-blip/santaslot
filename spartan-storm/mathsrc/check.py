"""A second, slow and simple version of the whole game, written from the rules and not from model.c, to catch mistakes in the fast one.
python3 check.py B 300000 : plays the ordinary spins, the boost spins and the three bonuses in both programs and puts the numbers side by side
(z = how many standard errors apart; nearly everything should be within 3)."""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS = 6, 5
SYMS = ['helmet', 'shield', 'sword', 'trident', 'cup', 'jug', 'horn', 'torch', 'shackles']


class Game:
    def __init__(self, cfg, seed):
        self.c = cfg
        self.r = random.Random(seed)

    # a list of (symbol, weight) for one spin: thick symbols first chosen, then the fixed chances for wild, gate, challenger
    def bag(self, weights, thick, times, wild=0., gate=0., chal=0.):
        hot = self.r.sample(SYMS, thick) if thick else []
        w = {s: weights[s] * (times if s in hot else 1) for s in SYMS}
        rest = (1 - wild - gate - chal) / sum(w.values())
        names = SYMS + ['wild', 'gate', 'chal']
        probs = [w[s] * rest for s in SYMS] + [wild, gate, chal]
        return names, probs

    def pull(self, bag, n):
        return self.r.choices(bag[0], bag[1], k=n)

    def pay(self, sym, count):
        p = 0
        for low, value in zip(self.c['bands'], self.c['pay'][sym]):
            if count >= low:
                p = value
        return p

    def number(self, odds):
        return self.r.choices(self.c['multipliers'][:len(odds)], odds)[0]

    def spin(self, first, falls, challengers, odds, step=1, stay=None, may_come=0):
        """one spin. stay: {(col,row): number} wilds that never leave. returns win, tumbles, beaten, gates, wins seen"""
        fixed = stay is not None
        grid = [[None] * ROWS for _ in range(COLS)]
        fresh = iter(self.pull(first, COLS * ROWS))
        for x in range(COLS):
            for y in range(ROWS):
                grid[x][y] = (next(fresh), 0)
        if fixed:
            for (x, y), m in stay.items():
                grid[x][y] = ('wild', m)
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if not (fixed and (x, y) in stay)]
        for x, y in self.r.sample(free, challengers):
            grid[x][y] = ('chal', self.c['health'])
        total, tumbles, beaten = 0., 0, 0
        while True:
            cells = [(x, y) for x in range(COLS) for y in range(ROWS)]
            wilds = [p for p in cells if grid[p[0]][p[1]][0] == 'wild']
            helping = min(len(wilds), self.c['wilds_that_count'])
            winners = {}
            for s in SYMS:
                mine = [p for p in cells if grid[p[0]][p[1]][0] == s]
                if mine and len(mine) + helping >= 8:
                    winners[s] = mine
            if not winners:
                break
            times = step
            for x, y in wilds:
                times *= max(1, grid[x][y][1])
            total += sum(self.pay(s, len(mine) + helping) for s, mine in winners.items()) * times
            tumbles += 1
            for x, y in cells:
                if grid[x][y][0] != 'chal':
                    continue
                beside = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
                hits = sum(1 for mine in winners.values() if any(p in mine or p in wilds for p in beside))
                if not hits:
                    continue
                left = grid[x][y][1] - hits
                if left > 0:
                    grid[x][y] = ('chal', left)
                else:
                    m = self.number(odds(len(stay) if fixed else 0))
                    grid[x][y] = ('wild', m)
                    beaten += 1
                    if fixed:
                        stay[(x, y)] = m
            gone = {p for mine in winners.values() for p in mine}
            if not fixed:
                gone |= set(wilds)
            for x in range(COLS):
                spots = [y for y in range(ROWS) if not (fixed and (x, y) in stay)]
                kept = [grid[x][y] for y in spots if (x, y) not in gone]
                new = []
                while len(new) + len(kept) < len(spots):
                    s = self.pull(falls, 1)[0]
                    if s == 'chal':
                        if may_come <= 0:
                            continue
                        may_come -= 1
                        new.append(('chal', self.c['health']))
                    else:
                        new.append((s, 0))
                for y, v in zip(spots, new + kept):
                    grid[x][y] = v
        gates = sum(grid[x][y][0] == 'gate' for x in range(COLS) for y in range(ROWS))
        return total, tumbles, beaten, gates

    def ordinary(self, boost=False):
        b = self.c['base']
        o = self.c['boost'] if boost else b
        gate = o['gate_per_cell']
        if self.r.random() < b['challenger_spin']['chance']:
            q = b['challenger_spin']
            n = 1 + (self.r.random() < q['second_challenger'])
            bag = self.bag(q['weights'], q['thick_symbols'], q['thick_times'], b['wild_per_cell'], gate)
        else:
            n = 0
            bag = self.bag(b['weights'], b['thick_symbols'], o.get('thick_times', b['thick_times']), b['wild_per_cell'], gate)
        return self.spin(bag, bag, n, lambda _: b['multiplier_odds']) + (n,)

    def night(self):
        q = self.c['night']
        left, step, count, total, beaten, played = q['spins'], 1, 0, 0., 0, 0
        while left:
            left -= 1
            played += 1
            hot = self.bag(q['weights'], q['thick_symbols'], q['thick_times'], q.get('wild_per_cell', 0.), q['gate_per_cell'])
            n = self.r.choices(range(len(q['challengers_per_spin'])), q['challengers_per_spin'])[0]
            w, _, b, g = self.spin(hot, hot, n, lambda _: q['multiplier_odds'], step)
            total += w
            beaten += b
            count += b
            while count >= q['beaten_for_a_round']:
                count -= q['beaten_for_a_round']
                if step <= q['max_rounds']:
                    step += 1
                    left += q['extra_spins']
            if g >= self.c['gates_in_a_bonus']['needed']:
                left += self.c['gates_in_a_bonus']['extra_spins']
        return min(total, self.c['cap']), beaten, played

    def sticky(self, name):
        q = self.c[name]
        stay, left, total, played = {}, q['spins'], 0., 0
        by = lambda key, i: q[key][min(i, len(q[key]) - 1)]
        while left:
            left -= 1
            played += 1
            if name == 'flood':
                spots = self.r.sample([(x, y) for x in range(COLS) for y in range(ROWS)], len(stay))
                stay = dict(zip(spots, stay.values()))
            k = len(stay)
            hot = self.bag(q['weights'], q['thick_symbols'], by('thick_times_by_wilds', k), 0., q['gate_per_cell'])
            odds = by('challengers_per_spin_by_wilds', k)
            n = min(self.r.choices(range(len(odds)), odds)[0], q['max_wilds'] - k) if k < q['max_wilds'] else 0
            w, _, _, g = self.spin(hot, hot, n, lambda i: by('multiplier_odds_by_wilds', i), 1, stay)
            total += w
            if g >= self.c['gates_in_a_bonus']['needed']:
                left += self.c['gates_in_a_bonus']['extra_spins']
        return min(total, self.c['cap']), len(stay), played


def fast(v, mode, n):
    out = subprocess.run(['nice', '-n', '15', f'{HERE}/model', f'{HERE}/configs/{v}.json', mode, str(int(n)), '977'], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def compare(label, slow_mean, slow_se, fast_value):
    z = (slow_mean - fast_value) / slow_se if slow_se else 0.
    print(f'  {label:44s} slow {slow_mean:10.4f} +- {slow_se:.4f}   fast {fast_value:10.4f}   z {z:+.1f}{"   <-- LOOK" if abs(z) > 3.5 else ""}', flush=True)
    return abs(z) <= 3.5


def stats(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / n / n)


if __name__ == '__main__':
    v, n = sys.argv[1], int(float(sys.argv[2]))
    cfg = json.load(open(f'{HERE}/configs/{v}.json'))
    g, ok = Game(cfg, 20261227), True
    for boost in (False, True):
        rows = [g.ordinary(boost) for _ in range(n if not boost else n // 2)]
        d = fast(v, 'boostspins' if boost else 'spins', 6e7)
        N, b = d['rounds'], d['base']
        print(f'{v} {"boost" if boost else "ordinary"} spins: slow {len(rows):,}, fast {N:,}')
        small = [min(r[0], 100.) for r in rows]
        cut = {float(k): x for k, x in d['total']['sum_from'].items()}
        over = {float(k): x for k, x in d['total']['at_least'].items()}
        ok &= compare('win per spin, wins over 100x counted as 100x', *stats(small), (sum(x for k, x in cut.items() if k < 100) / 10 + 100 * over[100.]) / N)
        ok &= compare('share of spins that win', *stats([r[0] > 0 for r in rows]), over[.1] / N)
        ok &= compare('tumbles per spin', *stats([r[1] for r in rows]), b['tumbles'] / N)
        ok &= compare('challengers beaten per spin', *stats([r[2] for r in rows]), b['challengers_beaten'] / N)
        ok &= compare('spins with exactly 3 gates', *stats([r[3] == 3 for r in rows]), d['gates'][3] / N)
        ok &= compare('spins with 4 gates or more', *stats([r[3] >= 4 for r in rows]), sum(d['gates'][4:]) / N)
    for m in ('night', 'flood', 'free'):
        rows = [g.night() if m == 'night' else g.sticky(m) for _ in range(n // 12)]
        d = fast(v, m, 1.5e6)
        N, q = d['rounds'], d[m]
        print(f'{v} {m}: slow {len(rows):,}, fast {N:,}')
        top = 1000.
        cut = {float(k): x for k, x in d['total']['sum_from'].items()}
        over = {float(k): x for k, x in d['total']['at_least'].items()}
        ok &= compare('pay per bonus, over 1,000x counted as 1,000x', *stats([min(r[0], top) for r in rows]), (sum(x for k, x in cut.items() if k < top) / 10 + top * over[top]) / N)
        ok &= compare('share that pays 50x or more', *stats([r[0] >= 50 for r in rows]), over[50.] / N)
        ok &= compare('share that pays 200x or more', *stats([r[0] >= 200 for r in rows]), over[200.] / N)
        ok &= compare('challengers beaten per bonus', *stats([r[1] for r in rows]), q['beaten'] / N)
        ok &= compare('spins per bonus', *stats([r[2] for r in rows]), q['bonus_spins'] / N)
    print('ALL FINE' if ok else 'SOMETHING IS DIFFERENT')
