"""Resize symbols' rigs in front/assets/brig/brig.json so the picture symbols carry more weight than the card symbols
(v18, 2026-12-12: with the card symbols redrawn glossy and chunky, the slimmer pictures read weaker at the same height).

Each named symbol is scaled about the middle of its 100 x 100 box: every part's resting matrix, every keyframe of every
clip, every effect's keyframes. A glint's band lives in its part's own space and is left alone. The symbol is marked
("grown": factor) so a second run changes nothing. The flat pictures (info page, paytable) are not touched.

    python tools/art/size_syms.py            # apply
    python tools/art/size_syms.py --check    # say what it would do
"""
import io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRIG = os.path.join(ROOT, 'front', 'assets', 'brig', 'brig.json')
SIZES = {'H2': 1.13, 'H3': 1.13, 'H4': 1.08, 'H6': 1.13, 'H7': 1.13,          # Snowman, Tree, Reindeer (already wide), Gingerbread, Stocking
         'L6': 0.92, 'L7': 0.92, 'L8': 0.92, 'L9': 0.92, 'L10': 0.92}        # A, K, Q, J, 10
CX = CY = 50.0


def scaled(m, s):
    return [round(m[0] * s, 5), round(m[1] * s, 5), round(m[2] * s, 5), round(m[3] * s, 5),
            round(m[4] * s + (1 - s) * CX, 3), round(m[5] * s + (1 - s) * CY, 3)]


def grow(doc, sizes=SIZES):
    done = []
    for name, s in sizes.items():
        sd = doc['syms'][name]
        if sd.get('grown'):
            continue
        for p in sd['parts']:
            p['m'] = scaled(p['m'], s)
        for c in sd['clips'].values():
            for t in c['kf']:
                for r in t or []:
                    r[1:7] = scaled(r[1:7], s)
            for e in c.get('fx') or []:
                for r in e['kf']:
                    r[1:7] = scaled(r[1:7], s)
        sd['grown'] = s
        done.append(name)
    return done


if __name__ == '__main__':
    doc = json.load(io.open(BRIG, encoding='utf-8'))
    done = grow(doc)
    print('resized:', ', '.join('%s x%s' % (n, SIZES[n]) for n in done) or 'nothing (already done)')
    if done and '--check' not in sys.argv:
        io.open(BRIG, 'w', encoding='utf-8', newline='\n').write(json.dumps(doc, separators=(',', ':')))
        print('wrote', os.path.relpath(BRIG, ROOT), os.path.getsize(BRIG))
