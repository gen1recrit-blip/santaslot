"""A few rounds of every kind for the game bot and for replays:  python3 sample.py   ->  publish/sample/<mode>.jsonl  and  publish/sample/index.json
index.json names them: [{"mode":"base","id":3,"what":"..."}]. id = line number in <mode>.jsonl.
The same search gives publish/cases.json for the big files:  python3 sample.py big"""
import io, json, os, subprocess, sys
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
CFG = f'{H}/configs/A.json'
MODEL = f'{H}/model'
REC = np.dtype([('no', '<u8'), ('pay', '<u4'), ('k', 'u1'), ('s', 'u1'), ('a', 'u1'), ('b', 'u1')])
C = json.load(open(CFG))
BON = {1: 'night', 2: 'flood', 3: 'free'}


def scan(mode, n, start=0, ordinary=None, over=None):
    a = [MODEL, CFG, 'scan', mode, str(int(n)), str(start), str(int(ordinary if ordinary is not None else n))]
    if over:
        a.append(str(over))
    return np.frombuffer(subprocess.run(['nice', '-n', '15'] + a, stdout=subprocess.PIPE, check=True).stdout, REC)


def book(mode, numbers):
    o = subprocess.run(['nice', '-n', '15', MODEL, CFG, 'book', mode], input=''.join(f'{i} {n}\n' for i, n in enumerate(numbers)), stdout=subprocess.PIPE, text=True, check=True).stdout
    return [json.loads(x) for x in o.splitlines()]


def kinds(b):
    """what happens in a round, in words"""
    e = b['events']
    k = set()
    t = [x['t'] for x in e]
    pay = b['payoutMultiplier']
    bonus = next((x['winner'] for x in e if x['t'] == 'fight'), None)
    cap = 'max' in t
    first = t.index('gates') if bonus else len(t)
    wins = [x for x in e[:first] if x['t'] == 'win']
    turned = [x for x in e[:first] if x['t'] == 'beaten']
    if not bonus and not cap:
        if pay == 0:
            stands = any(c.startswith('ch') for col in e[0]['grid'] for c in col)
            k.add('losing spin with a challenger on the board' if stands else 'losing spin')
            if sum(c == 'gate' for col in e[-2]['grid'] for c in col) == 3 if 'grid' in e[-2] else False:
                k.add('losing spin with 3 gates, one short')
        elif len(wins) == 1 and not turned and len(wins[0]['wins']) == 1 and not wins[0]['wilds']:
            k.add('plain win, one tumble')
        if len(wins) >= 4:
            k.add('four wins in a row')
        if any(len(w['wins']) >= 2 for w in wins):
            k.add('two symbols win at once')
        if any(w['wilds'] and w['mult'] == 1 for w in wins):
            k.add('a wild without a number helps a win')
        if any(x['t'] == 'hurt' and all(q['hp'] for q in x['list']) for x in e) and not turned:
            k.add('challenger hurt but not beaten')
        if turned and not any(w['mult'] > 1 for w in wins):
            k.add('challenger beaten, his wild finds no win')
        if turned and any(w['mult'] > 1 for w in wins):
            k.add('challenger beaten, his number multiplies the next win')
        if any(len(x['list']) == 2 for x in turned):
            k.add('two challengers beaten at once')
        if pay >= 2000:
            k.add('big win in an ordinary spin (20x or more)')
        if any(any(q['n'] >= 15 for q in w['wins']) for w in wins):
            k.add('15 or more of one symbol')
    if bonus and not cap:
        name = dict(night='Night Tournament', flood='Flooded Arena', free='Fight for Freedom')[bonus]
        k.add(f'{name}, 10 spins' if next(x['spins'] for x in e if x['t'] == 'gates') == 10 else name)
        g = len(next(x['at'] for x in e if x['t'] == 'gates'))
        if g == 5:
            k.add('5 gates: 12 spins')
        if g >= 6:
            k.add('6 gates: 15 spins')
        if 'more' in t:
            k.add(f'{name} with 3 gates inside: 5 more spins')
        if 'round' in t:
            k.add('Night Tournament, a round is won')
        if any(a == b_ == 'round' for a, b_ in zip(t, t[1:])):
            k.add('two rounds won after one spin')
        if any(a == 'more' and b_ == 'round' for a, b_ in zip(t, t[1:])):
            k.add('3 gates and a round won after the same spin')
        if t.count('round') >= 4:
            k.add('four rounds won or more')
        if not any(x['t'] == 'beaten' for x in e[first:]):
            k.add(f'{name}, nobody beaten')
        if bonus in ('flood', 'free'):
            stand = max((sum(c.startswith('wild') for col in x['grid'] for c in col) for x in e if x['t'] == 'reveal'), default=0)
            if stand >= 4:
                k.add(f'{name} with 4 wilds standing')
        if pay >= 100000:
            k.add(f'{name}, 1,000x or more')
        if wins:
            k.add('the opening spin pays too, then the bonus')
    if cap:
        k.add('max win, 50,000x' + (f' in the {dict(night="Night Tournament", flood="Flooded Arena", free="Fight for Freedom")[bonus]}' if bonus else ''))
    return k


def main():
    out = f'{H}/publish/sample'
    os.makedirs(out, exist_ok=True)
    names = []
    for mode in ('base', 'boost', 'random', 'night', 'flood', 'free'):
        found, keep = {}, []

        def look(numbers, most=3):
            for no, b in zip(numbers, book(mode, numbers)):
                new = [k for k in kinds(b) if len(found.get(k, [])) < (most if k in ('losing spin', 'plain win, one tumble') else 1)]
                if new:
                    keep.append((no, b, sorted(new)))
                    for k in new:
                        found.setdefault(k, []).append(no)
        if mode in ('base', 'boost'):
            r = scan(mode, 2_500_000, 0, 20_000)
            look([int(x) for x in r['no'][r['k'] == 0][:20_000]])
            for s in (10, 12, 15):
                look([int(x) for x in r['no'][(r['k'] > 0) & (r['s'] == s)][:700]])
        else:
            look(list(range(4_000)))
        n, start = 200_000, 1 << 62
        while not any(k.startswith('max win') for k in found) and start - (1 << 62) < 3e8:
            r = scan(mode, n, start, n, C['cap'])
            look([int(x) for x in r['no'][:2]])
            start += n
        keep.sort(key=lambda x: (min(['losing' not in x[2][0], 'plain' not in x[2][0]]), len(json.dumps(x[1]))))
        with open(f'{out}/{mode}.jsonl', 'w') as f:
            for i, (no, b, what) in enumerate(keep):
                b['id'] = i
                f.write(json.dumps(b, separators=(',', ':')) + '\n')
                names += [dict(mode=mode, id=i, pays=b['payoutMultiplier'], what=w) for w in what]
        print(mode, len(keep), 'rounds,', len(found), 'kinds', flush=True)
    json.dump(names, open(f'{out}/index.json', 'w'), indent=0)
    print('written', out)


if __name__ == '__main__':
    main()
