"""Measure every sound effect the page loads (tools/sfx_live_table.json, or after the redo tools/sfx/tables.json):
length, loudness and peak of the decoded Opus copy and of the named fallback (.wav / .mp3), so a remade set can be
held to the level of the one it replaces.

    python measure_assets.py [out.json] [table.json]     (default: art/sfx_raw/assets_before.json, the live table)

Writes {key: {file, level, seconds, lufs, peak_db, seconds_fb, lufs_fb, peak_db_fb}}. Loudness is the BS.1770 measure
the pipeline masters to (audio.lufs: sounds under 0.4 s are padded to one 0.5 s gating block).
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import codec as D

ASSETS = os.path.join(A.ROOT, 'front', 'assets')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A.RAW, 'assets_before.json')
    table = sys.argv[2] if len(sys.argv) > 2 else os.path.join(A.ROOT, 'tools', 'sfx_live_table.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rep = {}
    for key, (path, level) in sorted(json.load(open(table))['sfx'].items()):
        fb = os.path.join(ASSETS, path)
        ogg = re.sub(r'\.(wav|mp3)$', '.ogg', fb)
        r = dict(file=path, level=level)
        for tag, p in (('', ogg), ('_fb', fb)):
            if not os.path.exists(p):
                r['missing' + tag] = True
                continue
            x = D.decode(p)
            r['seconds' + tag] = round(len(x) / A.SR, 3)
            r['lufs' + tag] = round(A.lufs(x), 2)
            r['peak_db' + tag] = round(A.peak_db(x), 2)
            r['bytes' + tag] = os.path.getsize(p)
        rep[key] = r
        print(f"{key:14s} {path:32s} {r.get('seconds', 0):6.2f}s {r.get('lufs', 0):7.2f} LUFS pk {r.get('peak_db', 0):6.2f} | fallback "
              f"{r.get('seconds_fb', 0):6.2f}s {r.get('lufs_fb', 0):7.2f} pk {r.get('peak_db_fb', 0):6.2f}  lvl {level}", flush=True)
    json.dump(rep, open(out, 'w'), indent=1)
    print(out)


if __name__ == '__main__':
    main()
