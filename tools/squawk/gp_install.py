#!/usr/bin/env python3
"""Install a redrawn Lava Flow symbol: key it, bake its sheets, update the manifest, match the pour to its stream, rebuild the clips, and make a preview strip."""
import sys, os, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(__file__))
from keylib import *
src, outname = sys.argv[1], sys.argv[2]
F = '/home/claude/santaslot/front'; X = '/home/claude/work/fix'
c = trim(key_green(src), 0); h, w = c.shape[:2]; np.save(X + '/out/gp_rgba.npy', c); a = c[..., 3] > 128
xs = np.where(a[int(h * 0.975)])[0]; f = (xs.max() - xs.min()) / w; cx = (xs.max() + xs.min()) / 2 / w
k = 1.15 * w / max(w, h); json.dump({'w': round(k * f, 4), 'cx': round((cx - 0.5) * k, 4)}, open(X + '/out/gp_stream.json', 'w')); print('stream', round(f, 3), 'of symbol =', round(k * f, 3), 'cells')
subprocess.run(['python3', X + '/tools/symbol_sheets_bake2.py', 'GP'], check=True, stdout=subprocess.DEVNULL)
new = json.load(open(X + '/symout/new_sheets.json'))['GP']
for d in new:
    for cl in new[d]: shutil.copy(f'{X}/symout/sym/{d}/GP_{cl}.webp', f'{F}/assets/sym/{d}/')
shutil.copy(X + '/symout/flat/GP.webp', F + '/assets/flat/')
p = F + '/assets/sym/manifest.json'; m = json.load(open(p))
for d in new:
    for cl, v in new[d].items(): m['symbols']['GP']['sheets'][d][cl].update({'sw': v['sw'], 'sh': v['sh'], 'rects': v['rects'], 'bytes': os.path.getsize(f'{F}/assets/sym/{d}/GP_{cl}.webp')})
json.dump(m, open(p, 'w'), separators=(',', ':'))
print('manifest problems', sum(os.path.getsize(f'{F}/assets/sym/{d}/{s}_{cl}.webp') != v['bytes'] for s, sv in m['symbols'].items() for d, dv in sv['sheets'].items() for cl, v in dv.items()))
subprocess.run(['python3', X + '/tools/symfx_author.py', X + '/out/symfx_old.json', X + '/out/symfx/symfx.json', X + '/out/symfx/_sprites.json'], check=True, stdout=subprocess.DEVNULL)
shutil.copy(X + '/out/symfx/symfx.json', F + '/assets/symfx/')
for fn in os.listdir(X + '/fx'):
    if fn.startswith('lava_'): os.remove(X + '/fx/' + fn)
subprocess.run(['python3', 'fxshots.py', '../fx/lava', 'lava_pour', 'GP', '20,43,49,55,62,78,90,96', '&r=3&y=0&from=3&ss=1.15&only=max'], cwd=X + '/mock', stdout=subprocess.DEVNULL, timeout=160)
from PIL import ImageDraw
caps = ['hops to the top', 'lava pours out', 'cell by cell', 'down the column', 'column full', 'stream runs out', 'pools drain']
ims = [Image.open(f'{X}/fx/lava_{i:02d}.jpg').crop((380, 30, 920, 925)) for i in (0, 1, 2, 3, 5, 6, 7)]; tw = 300; hh = int(895 * tw / 540)
s = Image.new('RGB', (tw * 7 + 48, hh + 44), (27, 15, 20)); d = ImageDraw.Draw(s)
for i, im in enumerate(ims): s.paste(im.resize((tw, hh)), (i * (tw + 8), 44)); d.text((i * (tw + 8) + 8, 14), f'{i + 1}. {caps[i]}', fill=(255, 214, 150))
s.save(f'/mnt/user-data/outputs/squawk/fixlist/{outname}.jpg', quality=88)
