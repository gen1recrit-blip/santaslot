# Gnome Rush music, round 3: cut seamless loops out of Lyria takes (the same way the game's first music was made).
import json, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from scipy import signal
SR = 48000; SRA = 22050; HOP = 256

def load(key):
    wav = f"wav/{key}.wav"
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"raw/{key}.mp3", "-af", "aresample=resampler=soxr:precision=28", "-ar", str(SR), "-c:a", "pcm_f32le", wav], check=True)
    y, sr = sf.read(wav, dtype="float32"); assert sr == SR
    return y

def beats(y, bpm_hint):
    m = librosa.resample(y.mean(1), orig_sr=SR, target_sr=SRA)
    oenv = librosa.onset.onset_strength(y=m, sr=SRA, hop_length=HOP)
    tempo, bt = librosa.beat.beat_track(onset_envelope=oenv, sr=SRA, hop_length=HOP, start_bpm=bpm_hint, tightness=200, units="time")
    return m, oenv, float(np.atleast_1d(tempo)[0]), np.asarray(bt)

def feats(m):
    mel = librosa.power_to_db(librosa.feature.melspectrogram(y=m, sr=SRA, n_fft=2048, hop_length=512, n_mels=64), ref=np.max)
    chroma = librosa.feature.chroma_cqt(y=m, sr=SRA, hop_length=512)
    rms = librosa.feature.rms(y=m, frame_length=2048, hop_length=512)[0]
    return mel, chroma, rms

def downbeat_phase(m, bt):
    """which of every four beats is the bar's first: the one with the most bass onset and chord change"""
    lo = signal.sosfilt(signal.butter(4, 160, "low", fs=SRA, output="sos"), m)
    oe = librosa.onset.onset_strength(y=lo, sr=SRA, hop_length=HOP)
    ch = librosa.feature.chroma_cqt(y=m, sr=SRA, hop_length=512)
    sc = np.zeros(4); cc = np.zeros(4)
    for k, t in enumerate(bt[1:-1], 1):
        f = int(t * SRA / HOP); sc[k % 4] += oe[max(0, f - 2): f + 3].max()
        g = int(t * SRA / 512); d = int((bt[k + 1] - t) * SRA / 512)
        if g - d >= 0 and g + d < ch.shape[1]:
            a, b = ch[:, g - d:g].mean(1), ch[:, g:g + d].mean(1)
            cc[k % 4] += 1 - float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    tot = z(sc) + z(cc)
    return int(np.argmax(tot)), np.round(z(sc), 2), np.round(z(cc), 2)

def patch_sim(F, ta, tb, w):
    fa, fb, W = int(ta * SRA / 512), int(tb * SRA / 512), int(w * SRA / 512)
    if fa - W < 0 or fb + W >= F.shape[1]: return -1.0
    A, B = F[:, fa - W: fa + W].ravel(), F[:, fb - W: fb + W].ravel()
    A = A - A.mean(); B = B - B.mean()
    return float(A @ B / (np.linalg.norm(A) * np.linalg.norm(B) + 1e-9))

def candidates(key, bpm_hint, lo_s, hi_s, top=10, every=4):
    y = load(key); m, oenv, tempo, bt = beats(y, bpm_hint); mel, chroma, rms = feats(m)
    per = float(np.median(np.diff(bt))); ph, zs, zc = downbeat_phase(m, bt)
    res = []
    for i in range(len(bt)):
        for n in range(every, 400, every):
            j = i + n
            if j >= len(bt): break
            d = bt[j] - bt[i]
            if d < lo_s or d > hi_s: continue
            if bt[j] + 2 * per > len(m) / SRA - 1.0 or bt[i] < 2 * per: continue
            sm, sc = patch_sim(mel, bt[i], bt[j], 2 * per), patch_sim(chroma, bt[i], bt[j], 2 * per)
            fa, fb = int(bt[i] * SRA / 512), int(bt[j] * SRA / 512); W = int(2 * per * SRA / 512)
            de = abs(20 * np.log10((rms[fa - W: fa + W].mean() + 1e-9) / (rms[fb - W: fb + W].mean() + 1e-9)))
            res.append(dict(i=i, j=j, a=round(float(bt[i]), 3), b=round(float(bt[j]), 3), beats=n, bars=n / 4, dur=round(float(d), 2), mel=round(sm, 3), chroma=round(sc, 3), dE=round(float(de), 2),
                            down=(i % 4 == ph), score=round(.5 * sm + .5 * sc - .03 * de + (.04 if i % 4 == ph else 0) + (.03 if n % 32 == 0 else .015 if n % 16 == 0 else 0), 3)))
    res.sort(key=lambda r: -r["score"])
    info = dict(key=key, dur=round(len(y) / SR, 2), tempo=round(tempo, 2), bpm_med=round(60 / per, 2), nbeats=len(bt), jitter_ms=round(float(np.std(np.diff(bt)) * 1000), 1), phase=ph, zbass=zs.tolist(), zchord=zc.tolist(), first_beat=round(float(bt[0]), 3))
    return y, m, bt, rms, info, res[:top]

def structure(key, bpm_hint):
    """how alike the take is to itself n bars later: shows how many bars the chord progression takes"""
    y = load(key); m, oenv, tempo, bt = beats(y, bpm_hint); mel, chroma, rms = feats(m)
    B = []
    for k in range(len(bt) - 1):
        a, b = int(bt[k] * SRA / 512), max(int(bt[k] * SRA / 512) + 1, int(bt[k + 1] * SRA / 512)); B.append(chroma[:, a:b].mean(1))
    B = np.array(B); B = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-9)
    out = {}
    for bars in (1, 2, 4, 6, 8, 12, 16, 20, 24, 32):
        L = bars * 4
        if L < len(B) - 16: out[bars] = round(float((B[:-L] * B[L:]).sum(1).mean()), 3)
    return out

def layer_diff(mono48, a, b, per, bars=1.0):
    """how different the take sounds around sample a and around sample b, in dB per band (low / mid / high), for the
    stretch before and the stretch after: small numbers = the same instruments are playing in both places"""
    n = int(per * 4 * bars * SR); out = {}
    for side, (sa, sb) in (("pre", (mono48[a - n:a], mono48[b - n:b])), ("post", (mono48[a:a + n], mono48[b:b + n]))):
        if len(sa) < n or len(sb) < n: out[side] = None; continue
        MA = librosa.power_to_db(librosa.feature.melspectrogram(y=sa, sr=SR, n_fft=4096, hop_length=1024, n_mels=48, fmax=12000) + 1e-10)
        MB = librosa.power_to_db(librosa.feature.melspectrogram(y=sb, sr=SR, n_fft=4096, hop_length=1024, n_mels=48, fmax=12000) + 1e-10)
        fr = librosa.mel_frequencies(n_mels=48, fmax=12000); D = np.abs(MA - MB)
        out[side] = [round(float(D[(fr >= lo) & (fr < hi)].mean()), 1) for lo, hi in ((0, 250), (250, 2000), (2000, 12001))]
    return out
