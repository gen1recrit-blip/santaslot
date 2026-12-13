"""v18 art build: the Star Wild (flat icon + its rig in brig.json, a new atlas page at every density) and the Light Up
meter's pictures, from the raw OpenRouter drawings in art/v18/raw (tools/art/orgen.py, jobs in art/v18/jobs).

  python tools/art/build_v18.py            build everything (safe to run again: the W rig and its page are replaced)

The rig is hand-keyed here, in the baked format the page plays (front/assets/brig/brig.json, see bakeBrigCv in index.html):
  page   [name, width, height] in rig units; a density dN holds N/10 px per unit
  part   {at: [page, x, y, w, h] (units), crop, w, h, m: rest matrix [a, b, c, d, tx, ty], a: alpha, z}
  clip   {n frames at 30 fps, loop, kf: one track per part of [frame, a, b, c, d, tx, ty, alpha], fx: effect sprites, flash}
A matrix maps the part's own box (0..w, 0..h) into the symbol's 100 x 100 box.
"""
import json, math, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'art', 'v18', 'raw')
FRONT = os.path.join(ROOT, 'front', 'assets')
BRIG = os.path.join(FRONT, 'brig')
PAGE = 'p4.webp'
PAGE_W = 426.667


def clean(im, floor=20):
    """the model leaves a faint alpha haze over its whole canvas: keep only the drawing and its own soft edge"""
    a = np.array(im.convert('RGBA'))
    al = a[:, :, 3].astype(np.float32)
    al = np.where(al < floor, 0, al)
    a[:, :, 3] = al.astype(np.uint8)
    a[al == 0, :3] = 0
    return Image.fromarray(a, 'RGBA')


def trim(im, thr=24):
    al = np.array(im)[:, :, 3]
    ys, xs = np.where(al > thr)
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def load(name, floor=20, cut=True):
    im = clean(Image.open(os.path.join(RAW, name + '.png')), floor)
    return trim(im) if cut else im


# ---------------------------------------------------------------- the Star Wild's layout, in rig units (100 x 100 box)
star = load('wild_star_a')
text = load('wild_text_a')
glow = load('wild_glow', floor=6, cut=False)

SW = 88.0; SH = SW * star.height / star.width          # the star
SX = (100 - SW) / 2; SY = 3.0
TW = 80.0; TH = TW * text.height / text.width            # the WILD lettering, over the star's lower third
TX = (100 - TW) / 2; TY = 97.0 - TH
GW = 118.0                                               # the glow behind it, centred on the star
GC = (50.0, SY + SH * .5)
GX = GC[0] - GW / 2; GY = GC[1] - GW / 2


def mat(px, py, Px, Py, sx=1.0, sy=1.0, rot=0.0):
    """scale then turn (degrees, clockwise on screen) about the part's own point (px, py), which lands on (Px, Py)"""
    r = math.radians(rot); c, s = math.cos(r), math.sin(r)
    a, b, cc, d = sx * c, sx * s, -sy * s, sy * c
    return [a, b, cc, d, Px - (a * px + cc * py), Py - (b * px + d * py)]


def row(f, m, alpha=1.0):
    return [f] + [round(v, 4) for v in m] + [round(alpha, 3)]


def ease(keys, f):
    """key poses {frame: tuple} -> the pose at frame f, eased (smoothstep) between neighbours"""
    fs = sorted(keys)
    if f <= fs[0]: return keys[fs[0]]
    if f >= fs[-1]: return keys[fs[-1]]
    for a, b in zip(fs, fs[1:]):
        if a <= f <= b:
            t = (f - a) / (b - a); t = t * t * (3 - 2 * t)
            return tuple(x + (y - x) * t for x, y in zip(keys[a], keys[b]))


# the points each part moves about
STAR_P = (SW / 2, SH * .94); STAR_AT = (SX + STAR_P[0], SY + STAR_P[1])     # the star: its feet
TEXT_P = (TW / 2, TH / 2);   TEXT_AT = (TX + TEXT_P[0], TY + TEXT_P[1])     # the lettering: its middle
GLOW_P = (GW / 2, GW / 2)
GLOW_A = .6                                                                  # the glow's strength at rest


def star_m(sx=1, sy=1, dx=0, dy=0, rot=0): return mat(*STAR_P, STAR_AT[0] + dx, STAR_AT[1] + dy, sx, sy, rot)
def text_m(s=1, dx=0, dy=0, rot=0, sy=None): return mat(*TEXT_P, TEXT_AT[0] + dx, TEXT_AT[1] + dy, s, s if sy is None else sy, rot)
def glow_m(s=1, rot=0): return mat(*GLOW_P, GC[0], GC[1], s, s, rot)


def fx_track(sprite, w, z, frames):
    """frames: [(f, cx, cy, scale, rot, alpha)] -> an effect sprite's life (its box is w x w, centred on cx, cy)"""
    return {'s': sprite, 'w': w, 'z': z, 'kf': [row(f, mat(w / 2, w / 2, cx, cy, sc, sc, rot), al) for f, cx, cy, sc, rot, al in frames]}


def twinkle(sprite, w, cx, cy, f0, f1, z=.5, turn=40, peak=1.0):
    n = f1 - f0
    return fx_track(sprite, w, z, [(f0 + i, cx, cy, peak * math.sin(math.pi * i / n) ** .8 if 0 < i < n else .02, turn * i / n, 1.0) for i in range(n + 1)])


SPARK, SPARK_W, PUFF, RING, BURST, DOT = 0, 3, 1, 54, 53, 5      # fx sprites already in the atlas (brig.json fxs)
TAU = 2 * math.pi


def clip_idle():
    n = 90; st, tx, gl = [], [], []
    for f in range(0, n, 2):
        t = f / n
        sway = 3.2 * math.sin(TAU * t)                      # a slow rock on its feet
        bob = -1.4 * math.sin(math.pi * 2 * t) ** 2         # two little lifts a loop
        br = .014 * math.sin(TAU * 2 * t)                   # breathing
        st.append(row(f, star_m(1 + br, 1 - br, 0, bob, sway)))
        lag = math.sin(TAU * t) * .6 + math.sin(TAU * 2 * t) * .4
        tx.append(row(f, text_m(1 + .02 * math.sin(TAU * 2 * t), .5 * math.sin(TAU * t), bob * .55, -2.1 * lag)))
        gl.append(row(f, glow_m(1 + .05 * math.sin(TAU * 2 * t), 9 * math.sin(TAU * t)), GLOW_A + .16 * math.sin(TAU * 2 * t) ** 2))
    fx = [twinkle(SPARK, 15, SX + SW * .1, SY + SH * .34, 10, 30),
          twinkle(SPARK_W, 11, SX + SW * .9, SY + SH * .3, 44, 62, turn=-40),
          twinkle(SPARK, 12, SX + SW * .52, SY + SH * .02, 66, 86)]
    return {'n': n, 'loop': True, 'kf': [gl, st, tx], 'fx': fx, 'flash': None}


def clip_land():
    n = 24; st, tx, gl = [], [], []
    for f in range(n):
        e = math.exp(-f / 5.0); w = math.cos(TAU * f / 9.0)
        hop = -2.8 * math.exp(-f / 7.0) * abs(math.sin(math.pi * f / 9.0)) if f < 18 else 0
        k = 1 - f / (n - 1) if f > 17 else 1                 # the last frames run out to rest exactly
        st.append(row(f, star_m(1 + .14 * e * w * k, 1 - .18 * e * w * k, 0, hop, 2.2 * math.exp(-f / 6.0) * math.sin(TAU * f / 8.0) * k)))
        d = max(0, f - 2)                                    # the lettering arrives a beat behind the star
        te = math.exp(-d / 4.5)
        tx.append(row(f, text_m(1 + .08 * te * math.cos(TAU * d / 9.0) * k, 0, (-7 if f < 2 else -7 * te * math.cos(TAU * d / 10.0)) * k,
                                 5 * math.exp(-d / 6.0) * math.sin(TAU * d / 8.0) * k)))
        g = max(0, 1 - f / 14.0)
        gl.append(row(f, glow_m(1 + .28 * g * g), GLOW_A + .35 * g))
    fx = [fx_track(PUFF, 44, .005, [(i, 50, SY + SH * .97, .35 + .1 * i, 0, .7 * (1 - i / 9.0)) for i in range(10)]),
          twinkle(SPARK, 14, SX + SW * .06, SY + SH * .42, 3, 15),
          twinkle(SPARK_W, 12, SX + SW * .95, SY + SH * .38, 6, 18, turn=-40)]
    return {'n': n, 'loop': False, 'kf': [gl, st, tx], 'fx': fx, 'flash': None}


def clip_win():
    n = 48
    # (sx, sy, dy, rot): a crouch, a leap, a landing, then a happy wobble that dies away
    S = {0: (1, 1, 0, 0), 5: (1.09, .9, 0, 0), 10: (.93, 1.13, -9, -7), 14: (.98, 1.05, -4, 5), 17: (1.11, .89, 0, 2), 21: (.96, 1.06, -2.5, -5),
         26: (1.03, .98, 0, 4), 31: (.99, 1.01, -1, -3), 37: (1.005, .995, 0, 1.5), 43: (1, 1, 0, -.5), 47: (1, 1, 0, 0)}
    # (scale, dy, rot): the lettering pops a beat after the star leaves the ground
    T = {0: (1, 0, 0), 6: (.94, 1, 0), 11: (1.22, -5, 4), 16: (1, 0, -3), 21: (1.1, -2, 2), 27: (1, 0, -1), 33: (1.03, 0, .5), 40: (1, 0, 0), 47: (1, 0, 0)}
    # (scale, rot, alpha)
    G = {0: (1, 0, GLOW_A), 4: (.96, 0, GLOW_A), 12: (1.42, 10, 1), 25: (1.2, 22, .92), 38: (1.06, 8, .72), 47: (1, 0, GLOW_A)}
    st = [row(f, star_m(*(lambda p: (p[0], p[1], 0, p[2], p[3]))(ease(S, f)))) for f in range(n)]
    tx = [row(f, text_m(*(lambda p: (p[0], 0, p[1], p[2]))(ease(T, f)))) for f in range(n)]
    gl = [row(f, glow_m(*ease(G, f)[:2]), ease(G, f)[2]) for f in range(n)]
    c = GC
    fx = [fx_track(BURST, 96, .004, [(8 + i, c[0], c[1], .45 + .08 * i, 4 * i, .85 * (1 - i / 10.0)) for i in range(11)]),
          fx_track(RING, 64, .006, [(9 + i, c[0], c[1], .3 + .085 * i, 0, .9 * (1 - i / 15.0) ** 1.3) for i in range(16)])]
    for k in range(6):                                       # six sparks thrown out past the star's points
        ang = math.radians(k * 60 + 18); f0 = 9 + (k % 3)
        life = []
        for i in range(21):
            u = i / 20.0; r = 14 + 40 * (1 - (1 - u) ** 2)
            life.append((f0 + i, c[0] + r * math.cos(ang), c[1] + r * math.sin(ang) + 6 * u * u, (math.sin(math.pi * u) ** .7 if 0 < u < 1 else .02) * (1.05 if k % 2 else .8), 150 * u, 1.0))
        fx.append(fx_track(SPARK if k % 2 else SPARK_W, 15, .5, life))
    return {'n': n, 'loop': False, 'kf': [gl, st, tx], 'fx': fx, 'flash': None}


def clip_multi():
    n = 30; st, tx, gl = [], [], []
    for f in range(n):
        k = 1 - (f - 22) / 7.0 if f > 22 else 1
        e = math.exp(-f / 6.0)
        jolt = 4.2 * e * math.sin(TAU * f / 4.6) * k         # knocked side to side
        sw = .13 * math.exp(-f / 8.0) * math.sin(math.pi * min(f, 12) / 6.0) * k
        st.append(row(f, star_m(1 + sw, 1 + sw, jolt, -1.5 * e * abs(math.sin(TAU * f / 9.2)) * k, 3 * e * math.sin(TAU * f / 5.2) * k)))
        tx.append(row(f, text_m(1 + sw * 1.3, -jolt * .55, 0, -4 * e * math.sin(TAU * f / 5.2) * k)))
        g = math.sin(math.pi * min(1, f / 26.0))
        gl.append(row(f, glow_m(1 + .32 * g, 12 * g), GLOW_A + .4 * g))
    fx = [twinkle(7, 18, SX + SW * .2, SY + SH * .2, 2, 16), twinkle(7, 14, SX + SW * .85, SY + SH * .55, 5, 20, turn=-50),
          twinkle(SPARK_W, 13, SX + SW * .5, SY + SH * .05, 9, 24),
          fx_track(RING, 60, .006, [(1 + i, GC[0], GC[1], .35 + .09 * i, 0, .8 * (1 - i / 12.0)) for i in range(13)])]
    flash = [[0, 0], [3, 1], [9, .65], [18, .25], [29, 0]]
    return {'n': n, 'loop': False, 'kf': [gl, st, tx], 'fx': fx, 'flash': flash}


def build_rig():
    doc_path = os.path.join(BRIG, 'brig.json')
    doc = json.load(open(doc_path, encoding='utf-8'))
    # the atlas page, laid out in units: glow | star | lettering
    gx, gy = 1.0, 1.0
    sx, sy = gx + GW + 2, 1.0
    tx, ty = sx + SW + 2, 1.0
    page_h = round(max(GW, SH, TH) + 2, 3)
    assert tx + TW + 1 <= PAGE_W, 'the page is too narrow'
    names = [p[0] for p in doc['pages']]
    if PAGE in names: pi = names.index(PAGE); doc['pages'][pi] = [PAGE, PAGE_W, page_h]
    else: pi = len(doc['pages']); doc['pages'].append([PAGE, PAGE_W, page_h])
    for d in doc['dens']:
        k = d / 10.0
        pg = Image.new('RGBA', (round(PAGE_W * k), round(page_h * k)), (0, 0, 0, 0))
        for im, (x, y, w, h) in ((glow, (gx, gy, GW, GW)), (star, (sx, sy, SW, SH)), (text, (tx, ty, TW, TH))):
            pg.alpha_composite(im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS), (round(x * k), round(y * k)))
        out = os.path.join(BRIG, 'd%d' % d, PAGE)
        pg.save(out, 'WEBP', quality=90, method=6, alpha_quality=100)
        print('  ', os.path.relpath(out, ROOT), pg.size, os.path.getsize(out))
    part = lambda x, y, w, h, m, a, z, im: {'at': [pi, x, y, round(w, 3), round(h, 3)], 'crop': [0, 0, im.width, im.height], 'w': round(w, 3), 'h': round(h, 3),
                                            'm': [round(v, 4) for v in m], 'a': a, 'z': z}
    doc['syms']['W'] = {
        'w': 100.0, 'h': 100.0, 'k': 0.1,
        'parts': [part(gx, gy, GW, GW, glow_m(), GLOW_A, 0.0, glow), part(sx, sy, SW, SH, star_m(), 1.0, 0.01, star), part(tx, ty, TW, TH, text_m(), 1.0, 0.02, text)],
        'clips': {'idle': clip_idle(), 'land': clip_land(), 'win': clip_win(), 'multi': clip_multi()},
    }
    json.dump(doc, open(doc_path, 'w', encoding='utf-8'), separators=(',', ':'))
    print('   brig.json: W added (%d parts, clips %s), page %d = %s' % (3, list(doc['syms']['W']['clips']), pi, doc['pages'][pi]))


def build_flat():
    """the flat picture: the paytable, the burst's pieces, the motion blur and the fallback all draw it"""
    S = 400; k = S / 100.0
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    c.alpha_composite(star.resize((round(SW * k), round(SH * k)), Image.LANCZOS), (round(SX * k), round(SY * k)))
    c.alpha_composite(text.resize((round(TW * k), round(TH * k)), Image.LANCZOS), (round(TX * k), round(TY * k)))
    out = os.path.join(FRONT, 'flat', 'W.webp')
    c.save(out, 'WEBP', quality=92, method=6, alpha_quality=100)
    print('  ', os.path.relpath(out, ROOT), c.size, os.path.getsize(out))
    c.save(os.path.join(ROOT, 'art', 'v18', 'W_flat.png'))


def build_lightup():
    """the Light Up meter: a pine garland and four bulbs, each bulb as two pictures (off: the same drawing with its light out)"""
    ui = os.path.join(FRONT, 'xmas', 'ui')
    g = load('lightup_garland')
    g = g.resize((720, round(720 * g.height / g.width)), Image.LANCZOS)
    g.save(os.path.join(ui, 'lu_garland.webp'), 'WEBP', quality=90, method=6, alpha_quality=100)
    print('   lu_garland.webp', g.size)
    b = clean(Image.open(os.path.join(RAW, 'lightup_bulbs.png')))
    al = np.array(b)[:, :, 3]
    cols = (al > 40).any(axis=0)
    runs, x0 = [], None
    for x, on in enumerate(cols):
        if on and x0 is None: x0 = x
        if not on and x0 is not None:
            if x - x0 > 40: runs.append((x0, x))
            x0 = None
    if x0 is not None: runs.append((x0, len(cols)))
    assert len(runs) == 4, 'expected four bulbs, found %d' % len(runs)
    H = 200
    for i, (a, z) in enumerate(runs, 1):
        one = trim(b.crop((a, 0, z, b.height)))
        one = one.resize((round(H * one.width / one.height), H), Image.LANCZOS)
        one.save(os.path.join(ui, 'lu_bulb_%d.webp' % i), 'WEBP', quality=90, method=6, alpha_quality=100)
        # its light out: the same drawing, the glass gone dark and dull, the hot core gone grey
        px = np.array(one).astype(np.float32)
        rgb = px[:, :, :3]; grey = rgb.mean(axis=2, keepdims=True)
        sat = np.abs(rgb - grey).max(axis=2, keepdims=True) / 255.0            # the glass is saturated, the socket and the ink are not
        dark = (grey + (rgb - grey) * .45) * (.34 + .1 * (1 - sat))
        hot = np.clip((grey - 215) / 40.0, 0, 1)                                # the white core and highlight
        dark = dark * (1 - hot) + (grey * .42) * hot
        mix = np.clip(sat * 3.0 + hot, 0, 1)                                    # leave the dark socket and the outline as drawn
        px[:, :, :3] = np.clip(rgb * (1 - mix) * .8 + dark * mix + rgb * (1 - mix) * 0, 0, 255)
        Image.fromarray(px.astype(np.uint8), 'RGBA').save(os.path.join(ui, 'lu_bulb_%d_off.webp' % i), 'WEBP', quality=90, method=6, alpha_quality=100)
        print('   lu_bulb_%d(.webp, _off.webp)' % i, one.size)


if __name__ == '__main__':
    print('Star Wild: star %.1f x %.1f at (%.1f, %.1f), lettering %.1f x %.1f at (%.1f, %.1f)' % (SW, SH, SX, SY, TW, TH, TX, TY))
    build_flat(); build_rig(); build_lightup()


# ---------------------------------------------------------------- the five card symbols, redrawn (2026-12-12)
# The rigs stay as they are (brig.json: one picture per letter moved as a whole, a brighter copy of it faded in while it
# wins, a glint masked by the picture): only the two pictures of each letter on atlas page p3 are replaced, in place, at
# every density, and the flat pictures with them. Page p3 holds nothing else, so it is drawn afresh from the new art.
CARDS = ['L6', 'L7', 'L8', 'L9', 'L10']


def lit(im, amount=.34):
    """the picture as it shows while it wins: its coloured face brighter, its ink, white edge and snow as drawn"""
    px = np.array(im).astype(np.float32); rgb = px[:, :, :3]
    sat = (rgb.max(axis=2) - rgb.min(axis=2)) / 255.0
    m = np.clip(sat * 2.6 - .25, 0, 1)[:, :, None]
    px[:, :, :3] = np.clip(rgb + (255 - rgb) * amount * m, 0, 255)
    return Image.fromarray(px.astype(np.uint8), 'RGBA')


def fit_box(im, w, h):
    """the picture scaled to sit inside a w x h box, centred: (picture, x offset, y offset) in the box's own pixels"""
    k = min(w / im.width, h / im.height)
    out = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return out, (w - out.width) // 2, (h - out.height) // 2


def build_cards():
    doc = json.load(open(os.path.join(BRIG, 'brig.json'), encoding='utf-8'))
    art = {n: load('card_' + n) for n in CARDS}
    pi = 3; name, pw, ph = doc['pages'][pi]
    users = {n for n, sd in doc['syms'].items() for p in sd['parts'] if p.get('at') and p['at'][0] == pi}
    assert users == set(CARDS), 'page p3 is shared with %s' % sorted(users - set(CARDS))
    for d in doc['dens']:
        k = d / 10.0
        old = Image.open(os.path.join(BRIG, 'd%d' % d, name))
        pg = Image.new('RGBA', old.size, (0, 0, 0, 0))
        for n in CARDS:
            parts = doc['syms'][n]['parts']
            for p, im in ((parts[0], art[n]), (parts[1], lit(art[n]))):
                _, x, y, w, h = p['at']
                box = (round(w * k), round(h * k))
                pic, ox, oy = fit_box(im, *box)
                pg.alpha_composite(pic, (round(x * k) + ox, round(y * k) + oy))
        out = os.path.join(BRIG, 'd%d' % d, name)
        pg.save(out, 'WEBP', quality=90, method=6, alpha_quality=100)
        print('  ', os.path.relpath(out, ROOT), pg.size, os.path.getsize(out))
    for n in CARDS:                                           # the flat pictures: the letter where its rig holds it in the square
        p = doc['syms'][n]['parts'][0]; S = 400; k = S / 100.0
        c = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        pic, ox, oy = fit_box(art[n], round(p['w'] * k), round(p['h'] * k))
        c.alpha_composite(pic, (round(p['m'][4] * k) + ox, round(p['m'][5] * k) + oy))
        c.save(os.path.join(FRONT, 'flat', n + '.webp'), 'WEBP', quality=92, method=6, alpha_quality=100)
    print('   flat/%s.webp' % ', '.join(CARDS))


def build_well():
    """the square every symbol sits in: a pocket carved in dark wood (was a 230 x 196 blur of brown)"""
    w = load('well', floor=60)
    w = w.resize((460, 392), Image.LANCZOS)
    out = os.path.join(FRONT, 'xmas', 'slot.webp')
    w.save(out, 'WEBP', quality=88, method=6, alpha_quality=100)
    print('  ', os.path.relpath(out, ROOT), w.size, os.path.getsize(out))


if __name__ == '__main__':
    build_cards(); build_well()
