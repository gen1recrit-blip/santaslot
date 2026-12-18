"""Pack the v19 skeleton rigs into the game: atlas pages, brig.json and the flat icons.

  python tools/rig/pack.py              every symbol with a baked rig in art/v19/clips
  python tools/rig/pack.py --check      only report what would change

In:  art/v19/clips/<SID>.json (tools/rig/blender/build.py), art/v19/parts/<SID>/*.png (tools/rig/cut.py),
     art/v19/icons/<SID>.png (the whole picture, for the flat icon), the game's current front/assets/brig/brig.json.
Out: front/assets/brig/d16|d24|d32|d48/p<N>.webp (the parts' pages; N/10 px per rig unit), front/assets/brig/brig.json,
     front/assets/flat/<SID>.webp (400 px: the symbol at rest, framed exactly as its rig's 100 x 100 box).

What stays from the old brig.json: the effect sprites (fxpages, fxs: the clips index them) and Santa's Sack (H1: the sack
feature uses it; its parts are lifted off the old d48 pages). Rigs of symbols no longer in the game are dropped, and so is
the old gingerbread flipbook page (fbpages).

Page layout: shelves, tallest part first, 2 units of clear space round every part, every place on a 1.25 unit grid (a
whole pixel at every density: 1.6, 2.4, 3.2 and 4.8 px per unit), pages 426.667 units wide (2048 px at d48), a new page
when one is full, the last page cut to what it holds.
"""
import json, math, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V19 = os.path.join(ROOT, 'art', 'v19')
BRIG = os.path.join(ROOT, 'front', 'assets', 'brig')
FLAT = os.path.join(ROOT, 'front', 'assets', 'flat')
CANVAS_U = 10.24            # the cut parts: px per rig unit (a 1024 px picture is the 100 unit box)
PAGE_W = 426.667
PAGE_H = 426.667
GRID = 1.25
PAD = 2.0
DENS = [16, 24, 32, 48]
KEEP_OLD = ['H1']           # old rigs the game still needs
ORDER = ['H1', 'H2', 'H3', 'H4', 'H6', 'H7', 'L6', 'L7', 'L8', 'L9', 'L10', 'W', 'M', 'BS', 'ES']
FLAT_PX = 400
WEBP = dict(quality=92, method=6, alpha_quality=100)


def snap(v):
    return math.ceil(v / GRID - 1e-9) * GRID


def old_part_images(old, sid):
    """an old rig's parts, cut off its d48 pages once and kept in art/v19/parts/<SID>_kept/ (so packing again never
    resamples them twice): (image at 4.8 px/unit, part dict)"""
    sd = old['syms'][sid]
    kept = os.path.join(V19, 'parts', sid + '_kept')
    if os.path.isdir(kept) and len(os.listdir(kept)) == len(sd['parts']):
        return [(Image.open(os.path.join(kept, f'{i:02d}.png')).convert('RGBA'), p) for i, p in enumerate(sd['parts'])]
    os.makedirs(kept, exist_ok=True)
    pages = {}
    out = []
    for p in sd['parts']:
        if p.get('fb') or p.get('mk'):
            raise SystemExit(f'{sid}: old part kinds (fb/mk) are not carried over')
        pi, x, y = p['at'][:3]
        cx, cy = p['crop'][:2]
        sx, sy = x + cx * sd['k'], y + cy * sd['k']
        if pi not in pages:
            pages[pi] = Image.open(os.path.join(BRIG, 'd48', old['pages'][pi][0])).convert('RGBA')
        d = 4.8
        W, H = max(1, round(p['w'] * d)), max(1, round(p['h'] * d))
        im = pages[pi].transform((W, H), Image.Transform.EXTENT, (sx * d, sy * d, (sx + p['w']) * d, (sy + p['h']) * d),
                                 Image.Resampling.BICUBIC)
        im.save(os.path.join(kept, f'{len(out):02d}.png'))
        out.append((im, p))
    return out


def new_rig(sid):
    doc = json.load(open(os.path.join(V19, 'clips', sid + '.json'), encoding='utf-8'))
    ims = []
    for p in doc['parts']:
        im = Image.open(os.path.join(V19, 'parts', sid, p['file'])).convert('RGBA')
        ims.append((im, p))
    return doc, ims


def pack(boxes):
    """boxes: [(key, w, h)] in units -> {key: (page, x, y)}, page heights"""
    order = sorted(boxes, key=lambda b: (-b[2], -b[1]))
    places, heights = {}, []
    page, sx, sy, shelf_h = 0, PAD, PAD, 0.0
    for key, w, h in order:
        W, H = snap(w + PAD), snap(h + PAD)
        if W > PAGE_W - PAD:
            raise SystemExit(f'{key}: {w:.1f} units wide does not fit a page')
        if sx + W > PAGE_W:
            sx, sy, shelf_h = PAD, sy + shelf_h, 0.0
        if sy + H > PAGE_H:
            heights.append(sy)
            page, sx, sy, shelf_h = page + 1, PAD, PAD, 0.0
        places[key] = (page, sx, sy)
        sx += W
        shelf_h = max(shelf_h, H)
    heights.append(sy + shelf_h)
    return places, [min(PAGE_H, snap(h)) for h in heights]


def main():
    check = '--check' in sys.argv
    old = json.load(open(os.path.join(BRIG, 'brig.json'), encoding='utf-8'))
    have = [s for s in ORDER if os.path.exists(os.path.join(V19, 'clips', s + '.json'))]
    keep = [s for s in KEEP_OLD if s not in have and s in old['syms']]
    print('new rigs:', ' '.join(have) or '-')
    print('kept from the old file:', ' '.join(keep) or '-')
    dropped = [s for s in old['syms'] if s not in have and s not in keep]
    print('dropped:', ' '.join(dropped) or '-')

    items = {}       # (sid, i) -> (image, w units, h units, part)
    syms = {}
    for sid in keep:
        for i, (im, p) in enumerate(old_part_images(old, sid)):
            items[(sid, i)] = (im, p['w'], p['h'], p)
    for sid in have:
        doc, ims = new_rig(sid)
        syms[sid] = doc
        for i, (im, p) in enumerate(ims):
            items[(sid, i)] = (im, p['w'], p['h'], p)

    places, heights = pack([(k, v[1], v[2]) for k, v in items.items()])
    npg = len(heights)
    print(f'{len(items)} parts on {npg} pages: ' + ', '.join(f'{PAGE_W:.0f} x {h:.0f}' for h in heights))
    if check:
        return

    # the pages, at every density
    for d in DENS:
        u = d / 10
        pages = [Image.new('RGBA', (round(PAGE_W * u), round(h * u)), (0, 0, 0, 0)) for h in heights]
        for key, (im, w, h, p) in items.items():
            pg, x, y = places[key]
            W, H = max(1, round(w * u)), max(1, round(h * u))
            pic = im if im.size == (W, H) else im.resize((W, H), Image.Resampling.LANCZOS)
            pages[pg].alpha_composite(pic, (round(x * u), round(y * u)))
        out = os.path.join(BRIG, f'd{d}')
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            if f.startswith('p') and f.endswith('.webp'):
                os.remove(os.path.join(out, f))
        for i, im in enumerate(pages):
            # clear colour under clear alpha (smaller files, no fringe when a page is sampled between pixels)
            a = np.array(im)
            a[a[:, :, 3] == 0, :3] = 0
            Image.fromarray(a, 'RGBA').save(os.path.join(out, f'p{i}.webp'), 'WEBP', **WEBP)
        print(f'  d{d}: ' + ', '.join(f'{im.size[0]}x{im.size[1]}' for im in pages))

    # brig.json
    doc = {'v': 2, 'fps': 30, 'dens': DENS,
           'pages': [[f'p{i}.webp', round(PAGE_W, 3), round(h, 3)] for i, h in enumerate(heights)],
           'fxpages': old['fxpages'], 'fxs': old['fxs'], 'fbpages': [], 'syms': {}}
    for sid in ORDER:
        if sid in keep:
            sd = json.loads(json.dumps(old['syms'][sid]))
            for i, p in enumerate(sd['parts']):
                pg, x, y = places[(sid, i)]
                p['at'] = [pg, round(x, 3), round(y, 3), p['w'], p['h']]
                p['crop'] = [0, 0, 0, 0]
            doc['syms'][sid] = sd
        elif sid in syms:
            s = syms[sid]
            parts = []
            for i, p in enumerate(s['parts']):
                pg, x, y = places[(sid, i)]
                parts.append({'at': [pg, round(x, 3), round(y, 3), p['w'], p['h']], 'crop': [0, 0, 0, 0],
                              'w': p['w'], 'h': p['h'], 'm': p['m'], 'a': p['a'], 'z': p['z']})
            clips = {}
            for name, c in s['clips'].items():
                clips[name] = {'n': c['n'], 'loop': bool(c['loop']), 'kf': c['kf'], 'fx': c['fx'], 'flash': c['flash']}
            doc['syms'][sid] = {'w': s['w'], 'h': s['h'], 'k': 0.1, 'parts': parts, 'clips': clips}
    path = os.path.join(BRIG, 'brig.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, separators=(',', ':'))
    print(f'  brig.json: {len(doc["syms"])} symbols, {os.path.getsize(path) / 1e6:.2f} MB')

    # the flat icons: the whole picture, framed as the rig's box
    for sid in have:
        src = os.path.join(V19, 'icons', sid + '.png')
        im = Image.open(src).convert('RGBA').resize((FLAT_PX, FLAT_PX), Image.Resampling.LANCZOS)
        a = np.array(im)
        a[a[:, :, 3] == 0, :3] = 0
        Image.fromarray(a, 'RGBA').save(os.path.join(FLAT, sid + '.webp'), 'WEBP', **WEBP)
    print(f'  flat icons: {len(have)} at {FLAT_PX} px')


if __name__ == '__main__':
    main()
