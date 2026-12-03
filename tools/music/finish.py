# Encode the cut cues the way the game reads them and check every number the game's MUSIC table needs.
#   ogg: Opus, the cue from its first frame.   aac: ADTS, 4800 frames of lead-in in front of the cue (the loop's own end,
#   or silence before a head) after the encoder's 1024 -> aacStart 5824; aacFrames = what a decoder returns in all.
#   Both carry 4800 frames of lead-out after the cue (the loop's own start, never played): the codec then has real sound
#   on both sides of the loop's last frame, and the join comes out as clean as it is in the master.
import json, subprocess, sys, numpy as np, soundfile as sf
SR = 48000
CUES = [("base_A", "base_A4"), ("base_B", "base_B"), ("menu_A", "menu_A"), ("menu_B", "menu_B"), ("intro", "intro"),
        ("bonus_A", "bonus_A"), ("bonus_B", "bonus_B4"), ("total_A", "total_F"), ("total_B", "total_G")]   # round 4: smooth disco-funk, lo-fi with piano (round 3's bluegrass and marimba totals were turned down)
def dec(path):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
snr = lambda ref, got: float(10 * np.log10((ref ** 2).sum() / (((ref - got) ** 2).sum() + 1e-12) + 1e-12))
table = {}
RATE = {"base": ("80k", "96k"), "intro": ("64k", "112k")}   # the base loop loads before the first spin: kept lean
import os
for out, src in CUES:
    if sys.argv[1:] and out not in sys.argv[1:]: continue
    m = json.load(open(f"out/{src}.json")); cue, sr = sf.read(f"out/{src}.wav", dtype="float32"); assert sr == SR
    frames, head = m["frames"], m["head"]; assert len(cue) == frames + head
    wav = f"final/music_{out}.wav"; sf.write(wav, cue, SR, subtype="PCM_24"); post = cue[head: head + 4800]
    sf.write("final/_oggsrc.wav", np.concatenate([cue, post]), SR, subtype="PCM_24")
    ogg, aac = f"final/music_{out}.ogg", f"final/music_{out}.aac"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "final/_oggsrc.wav", "-c:a", "libopus", "-b:a", RATE.get(out.split("_")[0], ("96k", "112k"))[0], "-vbr", "on", "-application", "audio", ogg], check=True)
    pre = np.zeros((4800, 2), np.float32) if head else cue[-4800:]
    sf.write("final/_aacsrc.wav", np.concatenate([pre, cue, post]), SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "final/_aacsrc.wav", "-c:a", "aac", "-b:a", RATE.get(out.split("_")[0], ("96k", "112k"))[1], "-f", "adts", aac], check=True)
    o, a = dec(ogg), dec(aac)
    assert len(o) == len(cue) + 4800, (out, "ogg frames", len(o), len(cue))
    # where the cue's first second sits in the decoded aac
    seg = cue[SR: 2 * SR].mean(1); am = a[: 4 * SR].mean(1)
    k = int(np.argmax(np.correlate(am, seg, "valid"))); off = k - SR; assert off == 5824, (out, "aac offset", off)
    L = head + frames; mid = slice(L // 2, L // 2 + 4800)
    e = dict(ogg=f"assets/music_{out}.ogg", aac=f"assets/music_{out}.aac", frames=frames)
    if head: e.update(head=head, headLen=head)
    e.update(aacStart=5824, aacFrames=len(a), bpm=m["bpm"], bars=m["bars"])
    table[out] = e
    import os
    def wrap(x):
        j = np.concatenate([x[head + frames - 2000: head + frames], x[head: head + 2000]]).mean(1); d = np.abs(np.diff(j)); return "%.3f/%.3f" % (d[1999], np.sort(d)[-5])
    print(f"   join step / biggest nearby: master {wrap(cue)}  ogg {wrap(o)}  aac {wrap(a[5824:])}")
    print(f"{out:8s} loop {frames / SR:6.2f}s head {head / SR:5.2f}s  ogg {os.path.getsize(ogg) / 1024:5.0f} KB  aac {os.path.getsize(aac) / 1024:5.0f} KB  aacFrames {len(a)}  "
          f"ogg snr start/mid/end {snr(cue[:480], o[:480]):4.0f}/{snr(cue[mid], o[mid]):4.0f}/{snr(cue[-480:], o[-480:]):4.0f} dB  aac start/mid/end {snr(cue[:480], a[5824:5824 + 480]):4.0f}/{snr(cue[mid], a[5824 + mid.start: 5824 + mid.stop]):4.0f}/{snr(cue[-480:], a[5824 + L - 480: 5824 + L]):4.0f} dB")
old = json.load(open("final/table.json")) if os.path.exists("final/table.json") else {}; old.update(table); json.dump(old, open("final/table.json", "w"), indent=1)
