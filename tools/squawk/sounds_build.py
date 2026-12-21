#!/usr/bin/env python3
"""Squawk Rock sounds: the OpenArt recordings trimmed, levelled and saved the way the game loads them (Opus + AAC).
Ambience beds are made to loop: the last two seconds are cross-faded into the first two."""
import subprocess, numpy as np, os, json
S = '/home/claude/work/fix/snd'; O = '/home/claude/work/fix/out/snd'; os.makedirs(O, exist_ok=True); SR = 48000
def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{S}/{n}.wav', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def save(x, stem):
    x = np.clip(x, -1, 1).astype(np.float32)
    for ext, args in (('ogg', ['-c:a', 'libopus', '-b:a', '72k']), ('aac', ['-c:a', 'aac', '-b:a', '96k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', *args, f'{O}/{stem}_1.{ext}'], input=x.tobytes(), check=True)
def env(x, win=480): e = np.abs(x).max(1); k = np.ones(win) / win; return np.convolve(e, k, 'same')
def shot(n, stem, maxlen, peak=0.80, fade=0.12, thr=0.02):
    x = load(n); e = env(x); pk = e.max(); idx = np.where(e > pk * thr)[0]
    a = max(0, idx[0] - int(.008 * SR)); b = min(len(x), idx[-1] + int(.05 * SR)); x = x[a:b][:int(maxlen * SR)]
    f = int(fade * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; x[:96] *= np.linspace(0, 1, 96)[:, None]
    x *= peak / np.abs(x).max(); save(x, stem); return round(len(x) / SR, 3)
def loop(n, stem, rms=0.07, xf=2.0):
    x = load(n); x = x[int(.15 * SR):len(x) - int(.15 * SR)]; X = int(xf * SR); L = len(x) - X
    t = np.linspace(0, 1, X)[:, None]; head = x[:X] * np.sin(t * np.pi / 2) + x[L:L + X] * np.cos(t * np.pi / 2)
    y = np.vstack([head, x[X:L]]); y *= rms / np.sqrt((y ** 2).mean()); y = np.tanh(y * 1.5) / 1.5 if np.abs(y).max() > 0.95 else y
    save(y, stem); return round(len(y) / SR, 4)
out = {}
out['sq_amb_lava'] = loop('amb_lava', 'sq_amb_lava', 0.085)
out['sq_amb_water'] = loop('amb_water', 'sq_amb_water', 0.085)
out['sq_amb_luau'] = loop('amb_luau', 'sq_amb_luau', 0.075)
out['sq_whale'] = shot('whale', 'sq_whale', 6.0, 0.6, 0.8, 0.03)
out['sq_win_parrot'] = shot('win_parrot', 'sq_win_parrot', 1.3)
out['sq_win_tiki'] = shot('win_tiki', 'sq_win_tiki', 1.3)
out['sq_win_drink'] = shot('win_drink', 'sq_win_drink', 1.6)
out['sq_win_torch'] = shot('win_torch', 'sq_win_torch', 1.4)
out['sq_cannon_shot'] = shot('cannon_shot', 'sq_cannon_shot', 0.9)
out['sq_coconut_hit'] = shot('coconut_hit', 'sq_coconut_hit', 0.9)
out['sq_lava_pour'] = shot('lava_pour', 'sq_lava_pour', 3.2, 0.7, 0.6)
out['sq_lava_sizzle'] = shot('lava_sizzle', 'sq_lava_sizzle', 0.8)
out['sq_crab_dig'] = shot('crab_dig', 'sq_crab_dig', 1.3)
out['sq_crab_snap'] = shot('crab_snap', 'sq_crab_snap', 0.8)
out['sq_parrot_big'] = shot('parrot_big', 'sq_parrot_big', 3.4, 0.8, 0.3)
json.dump(out, open(O + '/_len.json', 'w'), indent=1); print(out)
