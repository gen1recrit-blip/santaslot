#!/usr/bin/env python3
"""Squawk Rock music: cut each OpenArt track into a loop of whole bars and save it the way the game's music player
reads it (startMusic / loadTrack): Opus = [loop][4800 frames of the loop's start]; AAC = [4800 frames of the loop's
end][loop][4800 of its start], so the loop begins at frame 5824 after the encoder's 1024 priming frames.
  python3 music_build.py name src.wav want_bpm level"""
import sys, subprocess, numpy as np, json, os
name, src, want, level = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
SR = 48000; O = '/home/claude/work/fix/out/mus'; os.makedirs(O, exist_ok=True)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); mono = x.mean(1)
# onset strength: rise in band energy, 100 frames a second
hop = 480; n = (len(mono) - 2048) // hop; win = np.hanning(2048)
S = np.abs(np.fft.rfft(np.stack([mono[i * hop:i * hop + 2048] * win for i in range(n)]), axis=1)); S = np.log1p(40 * S)
on = np.maximum(S[1:] - S[:-1], 0).sum(1); on = on - np.convolve(on, np.ones(41) / 41, 'same'); on = np.maximum(on, 0)
fr = SR / hop
def score(bpm):          # how well a click at this tempo lines up with the onsets, best phase
    per = 60 / bpm * fr; best = (-1, 0)
    for ph in np.linspace(0, per, 24, endpoint=False):
        idx = np.round(np.arange(ph, len(on) - 1, per)).astype(int); v = on[idx].mean()
        if v > best[0]: best = (v, ph)
    return best
cands = np.arange(want * 0.93, want * 1.07, 0.05); sc = [score(b)[0] for b in cands]; bpm = float(cands[int(np.argmax(sc))])
fine = np.arange(bpm - 0.06, bpm + 0.06, 0.005); bpm = float(fine[int(np.argmax([score(b)[0] for b in fine]))])
v, ph = score(bpm); beat = 60 / bpm * SR; first = ph / fr * SR + 1024      # (the STFT frame's middle)
# a loop of whole bars: start on a beat after the first 2 s, as many 4-bar blocks as fit before the last 1.5 s
k0 = int(np.ceil((2.0 * SR - first) / beat)); start = first + k0 * beat
room = len(x) - 1.5 * SR - start; bars = int(room // (beat * 4)); bars -= bars % 4
if bars < 4: bars = int(room // (beat * 4))
L = int(round(bars * 4 * beat)); s = int(round(start)); e = s + L
loop = x[s:e].copy(); X = int(beat / 4)
t = np.linspace(0, 1, X)[:, None]; loop[:X] = x[s:s + X] * np.sin(t * np.pi / 2) + x[e:e + X] * np.cos(t * np.pi / 2)   # what followed the end fades out under the start
rms = np.sqrt((loop ** 2).mean()); loop *= 0.14 / rms; pk = np.abs(loop).max()
if pk > 0.98: loop = np.tanh(loop / pk * 1.6) / np.tanh(1.6) * 0.98
P = 4800
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libopus', '-b:a', '96k', f'{O}/music_{name}.ogg'], input=np.vstack([loop, loop[:P]]).astype(np.float32).tobytes(), check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'aac', '-b:a', '112k', f'{O}/music_{name}.aac'], input=np.vstack([loop[-P:], loop, loop[:P]]).astype(np.float32).tobytes(), check=True)
pk = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{O}/music_{name}.aac'], capture_output=True, text=True).stdout.strip().strip(','))
ent = {'ogg': f'assets/music_{name}.ogg', 'aac': f'assets/music_{name}.aac', 'frames': L, 'aacStart': 5824, 'aacFrames': pk * 1024, 'bpm': round(bpm, 3), 'bars': bars, 'level': level}
json.dump(ent, open(f'{O}/{name}.json', 'w')); print(name, ent, 'len %.1fs' % (L / SR), 'tempo score %.2f' % (v / (on.mean() + 1e-9)))
