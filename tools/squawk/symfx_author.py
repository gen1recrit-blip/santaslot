#!/usr/bin/env python3
"""Squawk Rock: the special symbols' effect clips (assets/symfx/symfx.json, played by symfx.js).
  lava_pour    the Lava Flow hops to the top of its column, lava pours down cell by cell, fills the column, drains away
  cannon_fire  the Coconut Cannon turns to each symbol round it in turn and fires a golden coconut at it
  crab_*       the crab digs into the sand, burrows, pops up (the old motion, new sand)
  pearl_*      the pearls' landing sparkle (unchanged motion)
Frames are 30 a second; a track's frame = [a, b, c, d, tx, ty, alpha(, u)] - a 2D matrix, a position in cells, opacity."""
import json, math, sys
SRC = sys.argv[1]; DST = sys.argv[2]; SPR = json.load(open(sys.argv[3]))
old = json.load(open(SRC)); oc = old['clips']
def R(v): return round(float(v), 4)
def mat(s=1.0, rot=0.0, tx=0.0, ty=0.0, al=1.0, m=1.0, sy=None, u=None):
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot)); sy = s if sy is None else sy
    f = [m * s * c, m * s * sn, -sy * sn, sy * c, tx, ty, al]
    if u is not None: f.append(u)
    return [R(v) for v in f]
def track(s, z, piv, f0, frames, tag=None, mask=None, rad=None):
    k = len(frames[0]); t = {'s': s, 'z': z, 'piv': piv, 'f0': f0, 'k': k, 'm': [v for fr in frames for v in fr]}
    if tag: t['tag'] = tag
    if mask: t['mask'] = mask
    if rad: t['rad'] = rad
    return t
ease = lambda t: t * t * (3 - 2 * t)
lerp = lambda a, b, t: a + (b - a) * t
def frames_of(t): k = t['k']; return [t['m'][i * k:(i + 1) * k] for i in range(len(t['m']) // k)]

sprites = {n: {'w': v['w'], 'h': v['h']} for n, v in SPR.items()}
for n in ('smoke', 'spark'): sprites[n] = old['sprites'][n]
sprites['hpetal'] = old['sprites']['clover']
clips = {}

# ---------------- lava_pour ----------------
gp = frames_of([t for t in oc['mower']['tr'] if t['s'] == '$GP'][0])
N = 104; fr = []
for f in range(N):
    if f <= 34:
        a, b, c, d, tx, ty, al, u = gp[f]
        ty = ty + 0.5 * ease(min(1, max(0, (f - 12) / 6)))            # it lands ON the top cell, in full view
        fr.append([R(a), R(b), R(c), R(d), R(tx), R(ty), 1.0, R(u)])
    else:
        w = ease(min(1, (f - 34) / 4)); a, b, c, d, tx, ty, al, u = gp[34]
        pour = 37 <= f <= 86
        s = 1 + (0.035 * math.sin((f - 37) * 0.9) if pour else 0)
        rot = 1.6 * math.sin((f - 37) * 1.7) if pour else 0
        g = mat(s, rot, 0, -0.05, 1.0, u=0)
        g = [lerp(x0, x1, w) for x0, x1 in zip([a, b, c, d, tx, ty + 0.5, 1.0, 0], g)]
        if f >= 97: g[6] = max(0, 1 - (f - 96) / 7); g[0] *= 1 + (f - 96) * .02; g[3] *= 1 + (f - 96) * .02
        fr.append([R(v) for v in g])
tr = [track('lavasym', 40, [0.5, 0.5], 0, fr)]   # the symbol's own picture, its pour fading into the stream below
for t in oc['mower']['tr']:
    if t['s'] == 'smoke' and t['f0'] < 30: tr.append(dict(t))                 # its puffs of smoke as it lands
# (owner, 2026-12-20, second design: "i dont like how this looks come up with a new design for it") a thick cartoon stream
# runs out of the symbol down the middle of the column, a round molten drop at its front; as the front reaches each cell
# the cell floods with its own pool of lava (a splash, a couple of drops); the pools stand, gently swelling, under the
# multiplier; then the last of the stream runs through and the pools drain away one after another, top to bottom.
UYS = 1.09                                       # cells of travel for one cell of sprite size (the board's pitch)
SLEN = SPR['lstream']['h'] / UYS
def front(f):                                    # where the front of the pour is, in cells below the top cell's middle
    if f <= 61: return (f - 41) / 4
    if f <= 84: return 5.0 + (f - 61) * 0.06
    t = (f - 84) / 14; return 6.38 + (SLEN + 0.2) * t * t
GS = json.load(open('/home/claude/work/fix/out/gp_stream.json'))        # how wide the stream is on the symbol itself (cells): the pour is that wide
SW_ = GS['w'] / SPR['lstream']['w']; HWM = GS['w'] / 2 / UYS + 0.04
tr.append(track('lstream', 22, [0.5, 1.0], 37, [mat(SW_, 0, GS['cx'] / UYS, front(f) - 0.3, 1.0, sy=1.0) for f in range(37, 99)], mask=[-HWM, 0.02, HWM, 4.5]))
tr.append(track('lhead', 23, [0.5, 1.0], 37, [mat(SW_ * 0.8 + 0.03 * math.sin(f * 1.3), 0, GS['cx'] / UYS, (f - 41) / 4 + 0.14, 1.0, sy=SW_ * 0.8 - 0.03 * math.sin(f * 1.3)) for f in range(37, 67)], mask=[-0.5, -0.5, 0.5, 4.5]))
for y in range(5):
    f0 = 41 + 4 * y; d0 = 86 + 2 * y; frs = []
    for f in range(f0, d0 + 8):
        i = f - f0
        if i < 5: s_ = (0.2, 0.62, 0.98, 1.07, 1.02)[i]; a_ = 1.0
        elif f < d0: s_ = 1 + 0.016 * math.sin((f + 3 * y) * 0.7); a_ = 1.0
        else: j = (f - d0) / 7; s_ = 1 - 0.75 * j * j; a_ = max(0, 1 - j * j)
        frs.append(mat(s_, 0, 0, y, a_))
    tr.append(track('lpool', 18, [0.5, 0.5], f0, frs))
    tr.append(track('lsplash', 24, [0.5, 0.85], f0 - 1, [mat(0.45 + 0.11 * i, 0, 0, y + 0.3, 1.0 if i < 4 else max(0, 1 - (i - 3) / 4)) for i in range(8)]))
    for sgn in (-1, 1):
        n = 2 * y + (0 if sgn < 0 else 1); frs = []
        for i in range(10):
            t = i / 9; x = sgn * (0.2 + 0.5 * t); yy = y + 0.1 - 0.5 * math.sin(math.pi * min(1, t * 1.1)) + 0.5 * t * t
            frs.append(mat(0.6 + 0.2 * t, sgn * (20 + 200 * t), x, yy, 1.0 if i < 6 else max(0, 1 - (i - 5) / 4)))
        tr.append(track(f'lavadrop{n % 3 + 1}', 25, [0.5, 0.5], f0, frs))
for y in range(5):                                                              # MAX: a burst of sparks on every cell
    tr.append(track('spark', 36, [0.5, 0.5], 41 + 4 * y, [mat(0.5 + 0.22 * i, 18 * i, 0, y - 0.04 * i, max(0, 1 - i / 9)) for i in range(10)], tag='max'))
    tr.append(track('spark', 36, [0.5, 0.5], 44 + 4 * y, [mat(0.4 + 0.16 * i, -22 * i, 0.26 * (1 if y % 2 else -1), y + 0.2 - 0.05 * i, max(0, 1 - i / 8)) for i in range(9)], tag='max'))
clips['lava_pour'] = {'n': N, 'hold': None, 'ev': {'hop': 6, 'land': 18, 'rev': 26, 'go': 38, 'row0': 41, 'row1': 45, 'row2': 49, 'row3': 53, 'row4': 57, 'drain': 84, 'hold': 84}, 'tr': tr}
del clips['lava_pour']['hold']

# ---------------- cannon_fire ----------------
ORDER = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
NAT = -14.0                                   # where the barrel points in the picture (degrees; up-right)
MZ = (0.406, -0.310)                          # the muzzle from the cannon's pivot, in cells (the picture is 1.14 cells)
PITCH = 1.08
def aim(dx, dy):
    al = math.degrees(math.atan2(dy, dx))
    if dx < 0: return -1.0, ((al - (180 - NAT) + 180) % 360) - 180          # facing left: the picture is flipped
    return 1.0, ((al - NAT + 180) % 360) - 180
states = [aim(dx, dy) for dx, dy in ORDER]
A = [14 + 8 * k for k in range(8)]; F = [a + 4 for a in A]; L = [a + 7 for a in A]
REST0, REST1, POP, HOLD, NZ = 80, 85, 88, 90, 95
def state(f):
    if f < A[0]:
        t = f / 12; return 1.0, -7 * math.sin(math.pi * 2 * min(1, t)) * (1 - min(1, t) * .3)
    prev = (1.0, 0.0)
    for k in range(8):
        if f < A[k]: break
        w = ease(min(1, (f - A[k]) / 3)); cur = states[k]
        st = (lerp(prev[0], cur[0], w), lerp(prev[1], cur[1], w)); prev = cur
    if f >= REST0:
        w = ease(min(1, (f - REST0) / (REST1 - REST0))); st = (lerp(states[7][0], 1.0, w), lerp(states[7][1], 0.0, w))
    return st
def xf(m, rot, s=1.0):
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return (m * s * c, m * s * sn, -s * sn, s * c)
def muzzle(k):
    a, b, c, d = xf(*states[k]); return ((a * MZ[0] + c * MZ[1]) / PITCH, (b * MZ[0] + d * MZ[1]) / PITCH)
fr = []
for f in range(NZ):
    m, rot = state(f); s = 1.0; tx = ty = 0.0; al = 1.0
    if f < 12: s = 1 + 0.07 * math.sin(math.pi * f / 6) * (1 if f < 6 else -0.6)
    for k in range(8):
        dx, dy = ORDER[k]; ln = math.hypot(dx, dy); j = f - F[k]
        if 0 <= j <= 2: kick = (0.13, 0.07, 0.025)[j]; tx -= dx / ln * kick; ty -= dy / ln * kick; s *= (0.93, 0.97, 1.0)[j]
    ty -= 0.12 * (1 - abs(m))                                                  # a little hop as it swings round
    if f >= POP: j = f - POP; s *= 1 + 0.07 * j; al = max(0, 1 - j / 6)
    a, b, c, d = xf(m, rot, s); fr.append([R(a), R(b), R(c), R(d), R(tx), R(ty), R(al)])
tr = [track('$ZP', 30, [0.5, 0.55], 0, fr)]
ev = {'stab': 6, 'whirl': 12}
for k, (dx, dy) in enumerate(ORDER):
    tag = f'{dx}:{dy}'; mx, my = muzzle(k); al = math.degrees(math.atan2(dy, dx)); ln = math.hypot(dx, dy)
    ev[f'fire:{tag}'] = F[k]; ev[f'land:{tag}'] = L[k]
    tr.append(track('mflash', 32, [0.2, 0.72], F[k], [mat(s_, al + 32, mx, my, a_) for s_, a_ in ((0.7, 1), (1.05, .9), (0.9, .35))], tag='n:' + tag))
    tr.append(track('gcoco', 33, [0.5, 0.5], F[k], [mat(0.85 + 0.1 * i, 110 * i, lerp(mx, dx, i / 3), lerp(my, dy, i / 3), 1.0) for i in range(4)], tag='n:' + tag))
    tr.append(track('smoke', 31, [0.5, 0.5], F[k] + 1, [mat(0.5 + 0.09 * i, 12 * i, mx + dx / ln * 0.03 * i, my + dy / ln * 0.03 * i - 0.015 * i, max(0, 0.8 - i * 0.1)) for i in range(8)], tag='n:' + tag))
    tr.append(track('gburst', 24, [0.5, 0.5], L[k], [mat(s_, 6 * i, dx, dy, a_) for i, (s_, a_) in enumerate(((.4, 1), (.75, 1), (1.0, .9), (1.12, .7), (1.18, .5), (1.22, .3), (1.25, .1)))], tag='n:' + tag))
    for sgn in (-1, 1):
        tr.append(track('gbits', 23, [0.5, 0.5], L[k], [mat(0.55 + 0.03 * i, sgn * 35 * i, dx + sgn * 0.05 * i, dy - 0.3 * math.sin(math.pi * i / 8) + 0.03 * i, 1.0 if i < 6 else (9 - i) / 4) for i in range(9)], tag='n:' + tag))
    hf = []; end = 108
    for f in range(L[k] + 1, end):
        i = f - (L[k] + 1); s_ = (0.35, 0.8, 1.08, 1.0)[i] if i < 4 else 1.0; a_ = 1.0
        if f >= 96: a_ = max(0, 1 - (f - 95) / 12); s_ *= 1 - (f - 95) * 0.02
        hf.append(mat(s_, 0, dx, dy + 0.16, a_))
    tr.append(track('ghalves', 10, [0.5, 0.6], L[k] + 1, hf, tag='d:' + tag))
ev['land:0:0'] = POP; ev['hold'] = HOLD
tr.append(track('gburst', 34, [0.5, 0.5], POP, [mat(s_, 8 * i, 0, 0, a_) for i, (s_, a_) in enumerate(((.5, 1), (.95, 1), (1.3, .9), (1.5, .7), (1.6, .5), (1.68, .3), (1.72, .1)))], tag='n:0:0'))
for sgn in (-1, 1):
    tr.append(track('gbits', 33, [0.5, 0.5], POP, [mat(0.7, sgn * 40 * i, sgn * 0.07 * i, -0.34 * math.sin(math.pi * i / 8) + 0.03 * i, 1.0 if i < 6 else (9 - i) / 4) for i in range(9)], tag='n:0:0'))
clips['cannon_fire'] = {'n': 110, 'hold': HOLD, 'ev': ev, 'tr': tr}

# ---------------- crab (the old motion on new sand) ----------------
SW = {'splash': 'sandburst', 'gcoin': 'sclump1', 'gcoin2': 'sclump3', 'gnug1': 'sclump1', 'gnug2': 'sclump2', 'pile': 'sandpile', 'clod1': 'sclump1', 'clod2': 'sclump2', 'clod3': 'sclump3'}
hole = SPR['hill']['hole']
for o, n in (('mole_dive', 'crab_dive'), ('mole_burrow', 'crab_burrow'), ('mole_pop', 'crab_pop'), ('mole_exit', 'crab_exit')):
    c = json.loads(json.dumps(oc[o]))
    for t in c['tr']:
        if t['s'] in ('hill', 'hill_lip'): t['piv'] = hole
        t['s'] = SW.get(t['s'], t['s'])
    clips[n] = c
# ---------------- pearls ----------------
c = json.loads(json.dumps(oc['clover_sprout']))
for t in c['tr']:
    if t['s'] == 'clover': t['s'] = 'hpetal'
clips['pearl_petals'] = c; clips['pearl_glow'] = oc['house_glow']

used = {t['s'] for c in clips.values() for t in c['tr'] if t['s'][0] != '$'}
sprites = {n: v for n, v in sprites.items() if n in used}
missing = used - set(sprites); assert not missing, missing
json.dump({'fps': 30, 'sprites': sprites, 'clips': clips}, open(DST, 'w'), separators=(',', ':'))
print('sprites', sorted(sprites)); print({n: (c['n'], len(c['tr'])) for n, c in clips.items()})
print('cannon events', ev)
