# Gnome Rush - round 2 of the game's sounds (owner, 2026-12-02: "change the sounds i said were annoying to something
# along the theme"). Everything here is synthesised from scratch - no samples, nothing borrowed - in the same earthy,
# woody way as the mower / shovel / mole sounds the owner marked "fine": soil thuds, wood knocks, kalimba and marimba
# notes, soft garden chimes, leaves and breeze. Deterministic (fixed seed). Each sound keeps the length and the loudness
# of the one it replaces, so the game's timing and mix need no changes.
#   python3 make_v2.py <out dir> [name ...]
import json, os, subprocess, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
rng = np.random.default_rng(20261203)
OUT = sys.argv[1]; ONLY = set(sys.argv[2:])
INFO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "orig_info.json")))
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def hz(name):                      # "C5" -> 523.25
    return 440.0 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)
def T(n): return np.arange(n) / SR
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, min(f, SR * .45), "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, min(b, SR * .45)], "band", fs=SR, output="sos"), x)
def noise(n): return rng.standard_normal(n)
def env(n, a, d, curve=4.0):
    t = T(n); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4))
def fade(x, ms=5):
    n = min(len(x) // 2, int(SR * ms / 1000)); x = x.copy()
    if n > 0: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x
class Buf:
    """a mono canvas `dur` seconds long: put(sound, at seconds, gain)"""
    def __init__(self, dur): self.x = np.zeros(int(SR * dur) + 1)
    def put(self, s, at=0.0, g=1.0):
        i = int(SR * at)
        if i >= len(self.x): return self
        s = s[: len(self.x) - i]; self.x[i:i + len(s)] += s * g; return self

# ---------------------------------------------------------------- the instruments
def kal(f, dur=.7, bright=.4):
    """kalimba / music box: a warm note with a quick woody tine on top"""
    n = int(SR * dur); t = T(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5 / dur) + .30 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9 / dur)
    x += bright * .22 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 45) + .12 * lp(noise(n), 3500) * np.exp(-t * 160)
    return fade(x * np.minimum(1, t / .002), 3)
def mar(f, dur=.35):
    """marimba bar: round and short"""
    n = int(SR * dur); t = T(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + .28 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 38) + .10 * lp(noise(n), 2500) * np.exp(-t * 220)
    return fade(x * np.minimum(1, t / .0015), 3)
def chime(f, dur=1.1, g2=.35):
    """a small garden wind chime: soft, never piercing"""
    n = int(SR * dur); t = T(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.2 / dur * 1.6) + g2 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 9) + .12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 22)
    return fade(lp(x * np.minimum(1, t / .003), 7000), 4)
def flute(f, dur=.4, vib=.006):
    """an ocarina-like whistle with a little breath"""
    n = int(SR * dur); t = T(n)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.5 * t))) / SR
    a = np.minimum(1, t / .03) * np.minimum(1, (dur - t) / .06).clip(0, 1)
    return (np.sin(ph) + .18 * np.sin(2 * ph) + .05 * bp(noise(n), 1500, 5000)) * a
def knock(f=900, dur=.07, body=.6):
    """wood on wood"""
    n = int(SR * dur); t = T(n)
    return fade(bp(noise(n), f * .6, f * 1.6) * np.exp(-t * 70) * 1.2 + body * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 55), 2)
def thud(f0=120, f1=52, dur=.22, d=.09):
    n = int(SR * dur); t = T(n)
    return fade(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, dur * .25, dur], [f0, (f0 + f1) / 2.2, f1])) / SR) * env(n, .003, d, 5), 3)
def grit(dur, rate=1200, f=2000):
    """soil: a rain of tiny low-passed grains"""
    n = int(SR * dur); x = np.zeros(n)
    for p in rng.integers(0, max(1, n - 400), max(1, int(dur * rate))):
        g = int(rng.integers(120, 380)); seg = x[p:p + g]
        seg += noise(len(seg)) * np.hanning(g)[: len(seg)] * rng.uniform(.3, 1)
    return lp(x, f)
def rustle(dur, lo=1800, hi=6500, flutter=22):
    """leaves"""
    n = int(SR * dur); t = T(n)
    a = .55 + .45 * np.sin(2 * np.pi * flutter * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * flutter * .37 * t)
    return bp(noise(n), lo, hi) * a
def breeze(dur, up=True, lo=350, hi=4200):
    """a soft whoosh of air, rising or falling"""
    n = int(SR * dur); u = np.linspace(0, 1, n); u = u if up else 1 - u
    a, b, c = bp(noise(n), lo, lo * 3), bp(noise(n), (lo * hi) ** .5 * .7, (lo * hi) ** .5 * 1.8), bp(noise(n), hi * .5, hi)
    x = a * np.clip(1 - 2 * u, 0, 1) + b * (1 - np.abs(2 * u - 1)) + c * np.clip(2 * u - 1, 0, 1)
    return x * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.3
def drop(f=520, dur=.13):
    """a water drop: bloop"""
    n = int(SR * dur); t = T(n)
    return fade(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, dur * .35, dur], [f, f * 1.9, f * 1.7])) / SR) * env(n, .004, dur * .5, 4), 3)
def clink(f=2100, dur=.22):
    """a coin on a clay pot: a small dull ting, not a bright one"""
    n = int(SR * dur); t = T(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 26) + .5 * np.sin(2 * np.pi * f * 1.48 * t) * np.exp(-t * 34) + .25 * np.sin(2 * np.pi * f * 2.21 * t) * np.exp(-t * 50)
    return fade(lp(x, 6500) * np.minimum(1, t / .001), 2)
def tweet(f=2600, dur=.11):
    """one bird note"""
    n = int(SR * dur); t = T(n)
    return fade(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, dur * .4, dur], [f, f * 1.35, f * 1.1])) / SR) * np.sin(np.pi * t / dur) ** 1.5, 2)
def pad(freqs, dur, a=.25, r=.4):
    n = int(SR * dur); t = T(n); x = np.zeros(n)
    for f in freqs:
        x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) + .5 * np.sin(2 * np.pi * f * 1.004 * t) + .2 * np.sin(2 * np.pi * 2 * f * t)
    e = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, dur - t) / r)
    return lp(x / len(freqs), 2600) * e
IR = None
def room(x, mix=.22, size=.55):
    """a small garden-shed reverb"""
    global IR
    if IR is None or IR[0] != size:
        n = int(SR * size); IR = (size, lp(noise(n), 5000) * np.exp(-T(n) * 6.5 / size) * np.minimum(1, T(n) / .008))
    w = signal.fftconvolve(x, IR[1])[: len(x)]
    return x * (1 - mix) + w * mix * (np.sqrt(np.mean(x ** 2)) / (np.sqrt(np.mean(w ** 2)) + 1e-9))
def arp(notes, step, inst=kal, dur=.6, g=1.0, at=0.0, dec=1.0, **kw):
    """notes one after another, `step` seconds apart, into one strip"""
    b = Buf(at + step * len(notes) + dur)
    for i, nm in enumerate(notes):
        if nm: b.put(inst(hz(nm) if isinstance(nm, str) else nm, dur, **kw), at + i * step, g * dec ** i)
    return b.x
def wide(x, w=1.0, pan=0.0):
    d = int(SR * .00045 * w); r = np.concatenate([np.zeros(d), x[: len(x) - d]]) if d else x
    return np.stack([x * (1 - max(0, pan)), r * (1 + min(0, pan))], 1)

# ---------------------------------------------------------------- the sounds (name in the game -> what it is now)
S = {}
def snd(name):
    def deco(fn): S[name] = fn; return fn
    return deco
def canvas(name): return Buf(INFO[name]["dur"])

# -- symbols landing: a pat of soil, each a little different
@snd("moo_land_soft_1")
def _(): return Buf(.29).put(thud(105, 55, .2, .07), 0, .9).put(grit(.12, 900, 1500), .004, .5).x
@snd("moo_land_wood_1")
def _(): return Buf(.24).put(knock(760, .08), 0, .9).put(thud(130, 70, .14, .05), 0, .5).x
@snd("moo_land_feather_1")
def _(): return Buf(.34).put(rustle(.16, 1500, 5000, 30) * env(int(SR * .16), .01, .08, 4), 0, .7).put(thud(95, 60, .14, .05), .01, .35).x
@snd("moo_land_straw_1")
def _(): return Buf(.34).put(rustle(.2, 1200, 4200, 26) * env(int(SR * .2), .006, .09, 4), 0, .6).put(thud(110, 58, .16, .06), .005, .6).x
@snd("moo_land_brick_1")
def _(): return Buf(.28).put(knock(520, .09, .8), 0, .8).put(thud(125, 50, .2, .08), 0, .9).put(grit(.1, 700, 1300), .01, .35).x
@snd("moo_land_metal_1")
def _(): return Buf(.32).put(clink(1500, .2), 0, .35).put(thud(115, 55, .18, .07), 0, .9).x
@snd("gsg_shovel_land_1")
def _(): return Buf(.26).put(knock(640, .07, .7), 0, .7).put(thud(140, 62, .2, .075), 0, .9).put(grit(.1, 500, 1600), .01, .3).x
@snd("moo_token_land_1")      # a Lucky Clover lands
def _(): return room(Buf(.78).put(thud(120, 60, .16, .06), 0, .5).put(arp(["G5", "C6"], .085, kal, .5), .02, .8).x, .2)
@snd("moo_midnight_land_1")   # a Moonlight House lands
def _(): return room(Buf(.9).put(thud(110, 52, .2, .08), 0, .55).put(chime(hz("E5"), .8), .02, .7).put(chime(hz("B5"), .7), .09, .35).x, .28)
@snd("moo_drop_land_1")       # a coin lands in Mushroom Village
def _(): return Buf(.39).put(clink(1900, .22), 0, .6).put(clink(2500, .18), .045, .3).put(thud(130, 65, .14, .05), 0, .55).x

# -- wins
@snd("moo_line_1")            # a winning cluster
def _(): return room(Buf(.89).put(arp(["C5", "E5", "G5", "C6"], .075, kal, .6, dec=.95), 0, .9).x, .22)
@snd("moo_glow_pulse_1")      # a winning symbol lighting up: a soft swell
def _(): return pad([hz("C4"), hz("G4"), hz("E5")], .79, .22, .4)
@snd("moo_sparkle_1")         # glitter on a win: a few quiet chime specks
def _():
    b = Buf(.78)
    for i, nm in enumerate(["E6", "G6", "C6", "A6", "G6", "D6"]): b.put(chime(hz(nm), .4, .2), .02 + i * .1 + rng.uniform(-.015, .015), rng.uniform(.5, .9))
    return lp(b.x, 6000)
@snd("moo_glint_1")           # one soft ting per lit symbol
def _(): return lp(Buf(.42).put(chime(hz("A5"), .38, .25), 0, 1).x, 6500)
@snd("moo_pop_1")             # a symbol popping off the board
def _():
    n = int(SR * .14); t = T(n)
    return Buf(.28).put(fade(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .03, .09, .14], [230, 640, 480, 430])) / SR) * env(n, .002, .05, 5), 2), 0, 1).put(grit(.1, 700, 2600), .02, .35).x
@snd("moo_sym_break_1")       # a winning symbol breaking apart: it crumbles
def _(): return Buf(.69).put(knock(700, .07, .5), 0, .7).put(thud(125, 55, .2, .07), 0, .8).put(grit(.5, 1500, 2600) * np.interp(T(int(SR * .5)), [0, .01, .08, .5], [0, 1, .7, 0]), .01, .9).x
@snd("moo_sym_vanish_1")      # a symbol vanishing: a puff
def _(): return Buf(.44).put(breeze(.3, False, 500, 3800), 0, .9).put(drop(420, .1), .0, .35).x
@snd("moo_burn_clear_1")      # symbols swept away like leaves
def _(): return Buf(.58).put(rustle(.5, 1400, 5200, 18) * np.sin(np.pi * np.linspace(0, 1, int(SR * .5))) ** .8, 0, .8).put(breeze(.45, True, 400, 3000), .03, .6).x
@snd("moo_win_text_1")        # the win amount popping up
def _(): return Buf(.27).put(knock(880, .05), 0, .6).put(kal(hz("E5"), .24), .012, .9).x
@snd("moo_money_tick_1")      # the win counting up: marimba ticks climbing
def _():
    b = Buf(INFO["moo_money_tick_1"]["dur"]); n = 34
    for i in range(n): b.put(mar(hz("C5") * 2 ** (i / (n - 1) * 1.0), .09), .03 + i * (2.2 / n), .55 + .3 * i / n)
    return b.x
@snd("moo_mult_slam_1")       # a multiplier slamming onto the win
def _(): return room(Buf(.58).put(thud(150, 45, .3, .12), 0, 1).put(knock(520, .08, .9), 0, .7).put(arp(["C5", "G5", "C6"], .0, kal, .45), .012, .45).put(grit(.2, 900, 1800), .01, .4).x, .18)
@snd("moo_count_whoosh_1")    # the win counting up again: a rising breeze and a run of notes
def _(): return Buf(.68).put(breeze(.6, True, 350, 3600), 0, .8).put(arp(["C5", "D5", "E5", "G5", "A5", "C6"], .075, mar, .14), .1, .5).x
@snd("moo_count_end_1")       # the win amount landing
def _(): return room(Buf(.88).put(thud(135, 52, .26, .1), 0, .9).put(knock(600, .07), 0, .5).put(arp(["G5", "C6"], .09, kal, .7), .02, .8).put(chime(hz("E6"), .6, .2), .12, .25).x, .22)
@snd("moo_float_away_1")      # the win amount floating away
def _(): return Buf(.79).put(breeze(.7, True, 500, 4200), 0, .7).put(arp(["E5", "G5", "C6"], .14, chime, .5, g2=.2), .05, .35).x
@snd("moo_mult_double_1")     # a cell multiplier doubling (many at once: tiny and soft)
def _(): return Buf(.09).put(mar(hz("C5"), .05), 0, .7).put(mar(hz("C6"), .05), .028, .6).x

# -- each symbol's own little win tune
@snd("moo_win_space_cow_1")   # Garden Gnome: a jolly whistle
def _(): return room(Buf(1.29).put(arp(["G5", "C6", "E6", "C6", "G6"], .13, flute, .16), .02, .55).put(arp(["C5", "G5", "E5", "G5", "C6"], .13, mar, .25), .02, .6).put(thud(120, 60, .15, .05), 0, .4).x, .22)
@snd("moo_win_alien_1")       # Riding Snail: a slow slide
def _():
    n = int(SR * .7); t = T(n); ph = 2 * np.pi * np.cumsum(np.interp(t, [0, .25, .5, .7], [hz("E5"), hz("A5"), hz("G5"), hz("G5")])) / SR
    return room(Buf(.87).put((np.sin(ph) + .2 * np.sin(2 * ph)) * np.minimum(1, t / .04) * np.minimum(1, (.7 - t) / .15).clip(0, 1), 0, .6).put(kal(hz("C5"), .5), .02, .5).x, .22)
@snd("moo_win_ray_gun_1")     # Lantern: a warm glow
def _(): return room(Buf(.42).put(chime(hz("A5"), .38, .25), 0, .8).put(chime(hz("E6"), .34, .2), .05, .4).put(pad([hz("A4")], .4, .05, .25), 0, .5).x, .25)
@snd("moo_win_alien_cow_1")   # Mushroom House: knock knock, then a chord
def _(): return room(Buf(1.39).put(knock(520, .08, .9), 0, .8).put(knock(520, .08, .9), .13, .8).put(arp(["C5", "E5", "G5", "C6"], .05, kal, .9), .3, .8).x, .25)
def card(notes):               # the letters and the ten: two marimba notes, lower for the lesser cards
    def f():
        b = Buf(INFO[f.name]["dur"]).put(mar(hz(notes[0]), .3), 0, .9).put(mar(hz(notes[1]), .4), .1, .9).put(kal(hz(notes[1]), .5), .1, .3)
        return room(b.x, .18)
    return f
for nm, notes in (("moo_win_rooster_1", ("G5", "C6")), ("moo_win_sheep_1", ("E5", "A5")), ("moo_win_barrow_1", ("D5", "G5")), ("moo_win_hay_bale_1", ("C5", "E5")), ("moo_win_pumpkin_1", ("A4", "C5"))):
    fn = card(notes); fn.name = nm; S[nm] = fn

# -- the Mean Mower's multiplier sign, small to MAX
def stamp(): return Buf(.2).put(knock(600, .08, .9), 0, .8).put(thud(140, 55, .2, .08), 0, .9).x
@snd("moo_pump_regular_1")
def _(): return room(Buf(.59).put(stamp(), 0, 1).put(kal(hz("G5"), .45), .03, .7).x, .18)
@snd("moo_pump_plus_1")
def _(): return room(Buf(.78).put(stamp(), 0, 1).put(arp(["G5", "C6"], .09, kal, .55), .03, .75).x, .2)
@snd("moo_pump_premium_1")
def _(): return room(Buf(.98).put(stamp(), 0, 1).put(arp(["G5", "C6", "E6"], .085, kal, .65), .03, .75).put(chime(hz("G6"), .5, .2), .3, .22).x, .22)
@snd("moo_pump_full_tank_1")  # MAX
def _(): return room(Buf(1.59).put(stamp(), 0, 1).put(thud(160, 42, .4, .16), 0, .8).put(arp(["C5", "E5", "G5", "C6", "E6", "G6"], .075, kal, .9), .04, .75).put(pad([hz("C4"), hz("G4"), hz("E5")], 1.2, .1, .6), .1, .5).put(chime(hz("C6"), .9, .25), .55, .3).x, .26)
@snd("moo_zap_light_1")       # a second shovel takes its turn: tap-tap and a rustle
def _(): return Buf(.33).put(knock(820, .05), 0, .7).put(knock(980, .05), .09, .8).put(rustle(.2, 1500, 5000) * env(int(SR * .2), .01, .09), .05, .3).x
@snd("moo_scratch_1")         # the Hungry Mole eating: nom nom nom
def _():
    b = Buf(.86)
    for i in range(4): b.put(grit(.12, 2200, 2300 - i * 150) * np.hanning(int(SR * .12)), .03 + i * .19, 1).put(thud(170 - i * 8, 90, .1, .035), .03 + i * .19, .5)
    return b.x
@snd("moo_gold_scratch_1")    # the Golden Mole eating: the same munching with a glint of gold
def _():
    b = Buf(1.09)
    for i in range(5): b.put(grit(.11, 2200, 2400) * np.hanning(int(SR * .11)), .03 + i * .16, 1).put(thud(175, 95, .1, .035), .03 + i * .16, .5)
    return room(b.put(arp(["C6", "E6", "G6"], .12, chime, .5, g2=.2), .25, .28).x, .15)

# -- bonuses
@snd("moo_antic_riser_1")     # one more scatter needed: a marimba roll climbing over a rising breeze
def _():
    d = INFO["moo_antic_riser_1"]["dur"]; b = Buf(d); n = 30
    for i in range(n):
        u = i / (n - 1); b.put(mar(hz("C4") * 2 ** (u * 1.58), .12), .05 + (d - .35) * u ** .85, .35 + .6 * u)
    return b.put(breeze(d - .1, True, 300, 3200), 0, .6).x
@snd("moo_bonus_trigger_1")   # a bonus triggered: a short garden fanfare
def _():
    b = Buf(2.49).put(thud(150, 48, .35, .14), 0, .8).put(arp(["C5", "E5", "G5", "C6", "E6"], .11, kal, .9), .03, .85).put(arp(["C4", "G4", "C5"], .22, mar, .5), .03, .5)
    b.put(pad([hz("C4"), hz("E4"), hz("G4"), hz("C5")], 1.7, .15, .9), .55, .6).put(arp(["G6", "E6", "C7"], .14, chime, .8, g2=.2), .75, .25)
    return room(b.x, .28)
@snd("moo_buy_confirm_1")     # a bonus bought
def _(): return room(Buf(.62).put(clink(1700, .2), 0, .5).put(clink(2200, .18), .05, .4).put(arp(["E5", "A5"], .1, kal, .4), .1, .8).x, .2)
@snd("moo_fs_tick_1")         # the free spins counter ticking over
def _(): return Buf(.44).put(knock(900, .05), 0, .7).put(mar(hz("G5"), .3), .01, .7).x
@snd("moo_bonus_end_1")       # a bonus ending: it settles
def _(): return room(Buf(1.57).put(arp(["G5", "E5", "C5"], .2, kal, .9), 0, .85).put(pad([hz("C4"), hz("G4"), hz("E5")], 1.1, .15, .6), .4, .5).x, .3)
@snd("moo_coin_tin_1")        # a coin dropping in
def _(): return Buf(.38).put(clink(2000, .24), 0, .7).put(clink(2650, .2), .06, .35).x
@snd("moo_drop_collect_1")    # coins collected
def _():
    b = Buf(.89)
    for i, f in enumerate([1700, 1900, 2150, 2400, 2700]): b.put(clink(f, .2), .03 + i * .09, .6)
    return room(b.put(breeze(.6, True, 400, 3000), .05, .45).put(kal(hz("C6"), .5), .5, .5).x, .2)
@snd("moo_gauge_refill_1")    # spins left back to 3: three lanterns lighting
def _(): return room(Buf(.74).put(arp(["C5", "E5", "G5"], .13, chime, .5, g2=.25), .01, .8).put(arp(["C5", "E5", "G5"], .13, mar, .2), .01, .4).x, .2)
@snd("moo_gauge_tick_1")      # spins left going down by one
def _(): return Buf(.37).put(knock(520, .06, .8), 0, .7).put(mar(hz("E4"), .3), .01, .8).x

# -- big wins and totals
def fanfare(name, notes, step, top, low):
    d = INFO[name]["dur"]; b = Buf(d).put(thud(155, 45, .4, .16), 0, .85).put(arp(notes, step, kal, .9), .03, .8).put(arp(low, step * 2, mar, .5), .03, .5)
    at = .03 + step * len(notes)
    b.put(pad([hz(n) for n in top], max(.5, d - at - .05), .12, min(.9, (d - at) * .6)), at - .1, .6).put(arp(top[-3:], .12, chime, .9, g2=.22), at, .3)
    return room(b.x, .3, .7)
@snd("moo_win_big_1")
def _(): return fanfare("moo_win_big_1", ["C5", "E5", "G5", "C6"], .1, ["C4", "G4", "C5", "E5"], ["C4", "G4"])
@snd("moo_win_mega_1")
def _(): return fanfare("moo_win_mega_1", ["C5", "E5", "G5", "C6", "E6"], .1, ["C4", "E4", "G4", "C5", "E5"], ["C4", "G4", "C5"])
@snd("moo_win_epic_1")
def _(): return fanfare("moo_win_epic_1", ["G4", "C5", "E5", "G5", "C6", "E6", "G6"], .095, ["C4", "G4", "C5", "E5", "G5"], ["C4", "G4", "C5", "G4"])
@snd("moo_win_moo_1")         # the top tier
def _(): return fanfare("moo_win_moo_1", ["C5", "E5", "G5", "C6", "G5", "C6", "E6", "G6", "C7"], .09, ["C4", "G4", "C5", "E5", "G5", "C6"], ["C4", "G4", "C5", "G4", "C4"])
@snd("moo_trophy_1")          # the bonus total arriving
def _(): return fanfare("moo_trophy_1", ["E5", "G5", "C6", "E6", "G6", "C7"], .11, ["C4", "G4", "E5", "G5", "C6"], ["C4", "E4", "G4", "C5"])
@snd("moo_coins_rain_1")      # coins raining on the total
def _():
    d = INFO["moo_coins_rain_1"]["dur"]; b = Buf(d)
    for i in range(26):
        at = rng.uniform(0, d - .3); b.put(clink(rng.uniform(1600, 2900), .2), at, rng.uniform(.25, .6) * (1 - at / d * .5))
    return room(b.x, .2)

# -- buttons and menus: small wooden ticks
@snd("moo_ui_click_1")
def _(): return Buf(.19).put(knock(760, .05, .8), 0, .9).put(mar(hz("C5"), .12), .004, .35).x
@snd("moo_ui_hover_1")
def _(): return Buf(.07).put(knock(1300, .03, .3), 0, .5).x
@snd("moo_toggle_1")
def _(): return Buf(.31).put(knock(700, .05, .8), 0, .8).put(knock(950, .05, .8), .08, .8).x
@snd("moo_slider_tick_1")
def _(): return Buf(.13).put(knock(1100, .035, .5), 0, .7).x
@snd("moo_menu_open_1")
def _(): return Buf(.59).put(arp(["E5", "A5"], .08, kal, .4), .01, .8).put(knock(700, .05), 0, .4).x
@snd("moo_menu_close_1")
def _(): return Buf(.6).put(arp(["A5", "E5"], .08, kal, .4), .01, .8).put(knock(600, .05), 0, .4).x
@snd("moo_swish_in_1")
def _(): return Buf(.43).put(breeze(.4, True, 400, 3200), 0, .8).x
@snd("moo_swish_out_1")
def _(): return Buf(.43).put(breeze(.4, False, 400, 3200), 0, .8).x
@snd("moo_hover_loop_1")      # the mouse resting on the Bonus button: a quiet shimmer that loops
def _():
    d = INFO["moo_hover_loop_1"]["dur"]; n = int(SR * d); t = T(n); x = np.zeros(n)
    for f, r in ((hz("C5"), 2), (hz("G5"), 3), (hz("E6"), 5)):      # whole numbers of slow swells: the ends meet
        x += np.sin(2 * np.pi * round(f * d) / d * t) * (.5 - .5 * np.cos(2 * np.pi * r / d * t))
    return lp(x, 3000)
@snd("moo_auto_start_1")
def _(): return Buf(.38).put(arp(["C5", "E5", "G5"], .07, mar, .2), 0, .8).x
@snd("moo_auto_stop_1")
def _(): return Buf(.28).put(arp(["G5", "C5"], .08, mar, .2), 0, .8).x

# -- the opening screen
@snd("moo_intro_whoosh_1")
def _(): return Buf(.89).put(breeze(.85, True, 300, 4500), 0, .9).x
@snd("moo_intro_hit_1")       # the logo landing: a soft boom and a warm chord that rings away
def _():
    b = Buf(2.58).put(thud(120, 38, .7, .3), 0, 1).put(knock(420, .1, 1), 0, .5).put(pad([hz("C3"), hz("G3"), hz("C4"), hz("E4")], 2.4, .02, 2.0), .01, .7)
    return room(b.put(arp(["C5", "G5", "C6"], .0, kal, 1.6), .02, .35).x, .3, .8)
@snd("moo_intro_shimmer_1")   # a sheen over the letters: wind chimes
def _():
    b = Buf(1.28)
    for i, nm in enumerate(["C6", "E6", "G6", "A6", "C7", "G6", "E6"]): b.put(chime(hz(nm), .6, .2), .03 + i * .15 + rng.uniform(-.02, .02), rng.uniform(.4, .7))
    return lp(room(b.x, .3), 6500)
@snd("moo_intro_out_1")       # out to the game: a swell that falls away
def _(): return Buf(.89).put(breeze(.85, False, 250, 3500), 0, .9).put(pad([hz("C3"), hz("G3")], .8, .5, .25), 0, .6).x

# ---------------------------------------------------------------- the music: small garden tunes, written as notes
def song(name, bpm, bars, prog, lead, mood):
    """a loop: bass, a plucked chord pattern, a kalimba lead, soft percussion. Tails wrap round, so the loop is seamless."""
    total = int(round(INFO[name]["dur"] * SR)); beat = 60 / bpm; x = np.zeros((total, 2))
    def put(s, at, g=1.0, pan=0.0):
        i = int(at * SR) % total; st = np.stack([s * (1 - max(0, pan)), s * (1 + min(0, pan))], 1) * g
        k = min(len(st), total - i); x[i:i + k] += st[:k]
        if k < len(st): x[: len(st) - k] += st[k:k + total]
    span = total / SR / bars                      # the bar as the file really has it (the loop length rules)
    beat = span / 4
    for b in range(bars):
        root, chord = prog[b % len(prog)]; t0 = b * span; rf = hz(root)
        # bass: root on 1, fifth (or root) on 3
        for k, mult in ((0, 1), (2, 1.5 if b % 2 else 1)):
            n = int(SR * beat * 1.6); tt = T(n)
            put((np.sin(2 * np.pi * rf * mult * tt) + .35 * np.sin(4 * np.pi * rf * mult * tt)) * np.exp(-tt * 3.2) * np.minimum(1, tt / .008), t0 + k * beat, .5)
        # plucked chord tones on the 8ths
        pat = mood["pattern"]
        for k, step in enumerate(pat):
            if step is None: continue
            put(mar(hz(chord[step % len(chord)]) * (2 if step >= len(chord) else 1), .3), t0 + k * beat / 2, mood["pluck"], (-.35, .35)[k % 2])
        # lead: one phrase a bar from the list (None = rest), in 8ths
        ph = lead[b % len(lead)]
        for k, nm in enumerate(ph):
            if nm: put(kal(hz(nm), .9 if k == len(ph) - 1 else .6), t0 + k * beat / 2, mood["lead"], .1)
        # pad under it all
        put(pad([hz(c) for c in chord[:3]], span * 1.02, span * .2, span * .25), t0, mood["pad"])
        # percussion: a shaker of seeds on the 8ths / 16ths, a soft thump on 1 (and 3)
        div = mood["shake"]
        for k in range(4 * div):
            n = int(SR * .05); put(hp(noise(n), 5000) * np.exp(-T(n) * 70), t0 + k * beat / div, mood["shaker"] * (1 if k % div == 0 else .55), .2)
        for k in mood["kick"]: put(thud(95, 45, .22, .09), t0 + k * beat, mood["thump"])
        for k in mood["tick"]: put(knock(1000, .04, .4), t0 + k * beat, mood["thump"] * .5, -.2)
    return x
C = lambda r, *c: (r, c)
MOODS = {
    "base":  dict(pattern=[0, 1, 2, 1, 3, 1, 2, 1], pluck=.30, lead=.42, pad=.16, shake=2, shaker=.05, kick=[0], tick=[1, 3], thump=.5),
    "menu":  dict(pattern=[0, None, 2, None, 1, None, 2, None], pluck=.28, lead=.40, pad=.22, shake=2, shaker=.0, kick=[], tick=[], thump=.0),
    "intro": dict(pattern=[0, 1, 2, 3, 2, 1, 2, 3], pluck=.34, lead=.36, pad=.20, shake=4, shaker=.045, kick=[0, 2], tick=[], thump=.45),
    "bonus": dict(pattern=[0, 2, 1, 2, 3, 2, 1, 2], pluck=.32, lead=.44, pad=.14, shake=4, shaker=.055, kick=[0, 2], tick=[1, 3], thump=.6),
    "total": dict(pattern=[0, 1, 2, 3, 4, 3, 2, 1], pluck=.32, lead=.42, pad=.22, shake=2, shaker=.04, kick=[0], tick=[], thump=.5),
}
def music_base():
    prog = [C("C2", "C4", "E4", "G4", "C5"), C("A1", "A3", "C4", "E4", "A4"), C("F1", "F3", "A3", "C4", "F4"), C("G1", "G3", "B3", "D4", "G4")]
    lead = [["E5", None, "G5", None, "C6", None, "G5", None], ["E5", None, "C5", None, "E5", "G5", None, None], ["A5", None, "F5", None, "C5", None, "F5", None], ["G5", None, "B4", "D5", "G5", None, None, None],
            ["C6", None, "G5", "E5", None, "G5", None, None], ["A5", "C6", None, "A5", "E5", None, None, None], ["F5", None, "A5", None, "C6", "A5", None, None], ["D5", "G5", None, "B5", "G5", None, None, None],
            ["E5", "G5", "C6", None, "E6", None, "C6", None], ["C6", None, "A5", None, "E5", None, "A5", None], ["C6", "A5", "F5", None, "A5", None, None, None], ["B5", None, "G5", None, "D5", None, None, None],
            ["G5", None, "E5", None, "C5", None, "E5", None], ["E5", None, "A5", None, "C6", None, None, None], ["F5", "A5", "C6", None, "A5", "F5", None, None], ["G5", None, "D5", None, "G5", None, "B5", None]]
    return song("music_base", 100, 16, prog, lead, MOODS["base"])
def music_menu():
    prog = [C("F1", "F3", "A3", "C4", "F4"), C("D2", "D4", "F4", "A4", "D5"), C("A#1", "A#3", "D4", "F4", "A#4"), C("C2", "C4", "E4", "G4", "C5")]
    lead = [["A5", None, None, None, "C6", None, None, None], [None, None, "F5", None, "A5", None, None, None], ["D5", None, None, "F5", None, None, "A#5", None], ["G5", None, None, None, "E5", None, None, None],
            ["C6", None, None, "A5", None, None, "F5", None], ["D5", None, "F5", None, "A5", None, None, None], ["F5", None, None, None, "D5", None, None, None], ["E5", None, "G5", None, "C6", None, None, None]]
    return song("music_menu", 104, 16, prog, lead, MOODS["menu"])
def music_intro():
    prog = [C("A1", "A3", "C4", "E4", "A4"), C("F1", "F3", "A3", "C4", "F4"), C("C2", "C4", "E4", "G4", "C5"), C("G1", "G3", "B3", "D4", "G4")]
    lead = [["A4", None, "C5", None, "E5", None, "A5", None], ["C5", None, "F5", None, "A5", None, "C6", None], ["E5", None, "G5", None, "C6", None, "E6", None], ["D5", "G5", "B5", "D6", "G6", None, None, None]]
    return song("music_intro", 123, 11, prog, lead, MOODS["intro"])
def music_bonus():
    prog = [C("G1", "G3", "B3", "D4", "G4"), C("E2", "E4", "G4", "B4", "E5"), C("C2", "C4", "E4", "G4", "C5"), C("D2", "D4", "F#4", "A4", "D5")]
    lead = [["D5", "G5", None, "B5", None, "G5", "D5", None], ["E5", "G5", None, "B5", "G5", None, "E5", None], ["E5", "G5", "C6", None, "G5", "E5", None, None], ["F#5", "A5", None, "D6", None, "A5", None, None],
            ["B5", None, "D6", "B5", "G5", None, "D5", None], ["G5", "B5", "E6", None, "B5", None, "G5", None], ["C6", None, "G5", "E5", "G5", None, "C6", None], ["D6", "A5", "F#5", None, "A5", None, None, None],
            ["G5", "G5", None, "B5", "D6", None, "B5", None], ["E5", None, "B5", None, "G5", "E5", None, None], ["G5", "C6", "E6", None, "C6", "G5", None, None], ["A5", "D6", None, "F#6", "D6", None, None, None],
            ["D6", "B5", "G5", None, "B5", None, "D6", None], ["B5", "G5", "E5", None, "G5", None, "B5", None], ["E6", None, "C6", None, "G5", "C6", None, None], ["D6", None, "A5", None, "D5", None, None, None]]
    return song("music_bonus", 140, 32, prog, lead, MOODS["bonus"])
def music_total():
    prog = [C("C2", "C4", "E4", "G4", "C5"), C("F1", "F3", "A3", "C4", "F4"), C("G1", "G3", "B3", "D4", "G4"), C("C2", "C4", "E4", "G4", "C5")]
    lead = [["C5", "E5", "G5", "C6", None, "G5", "C6", None], ["A5", "C6", "F6", None, "C6", None, "A5", None], ["B5", "D6", "G6", None, "D6", None, "B5", None], ["C6", "E6", "G6", "C7", None, None, None, None]]
    return song("music_total", 134.686, 13, prog, lead, MOODS["total"])
MUSIC = {"music_base": music_base, "music_menu": music_menu, "music_intro": music_intro, "music_bonus": music_bonus, "music_total": music_total}

# ---------------------------------------------------------------- render, level, encode
def loudness(x):
    p = (x ** 2).mean(1); return 20 * np.log10(np.sqrt(np.mean(np.sort(p)[-max(1, int(len(p) * .5)):])) + 1e-9)
os.makedirs(OUT, exist_ok=True); report = {}
for name, fn in list(S.items()) + list(MUSIC.items()):
    if ONLY and name not in ONLY: continue
    info = INFO[name]; n = int(round(info["dur"] * SR)); music = name in MUSIC
    x = fn()
    if x.ndim == 1: x = wide(lp(x, 9000) if not music else x, 1.0)
    x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2))])
    if not music or name in ("music_intro", "music_total"):
        k = min(n // 2, int(SR * (.004 if not music else .6))); x[:min(k, int(SR * .004))] *= np.linspace(0, 1, min(k, int(SR * .004)))[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
    if name == "moo_hover_loop_1":      # a loop: no fades at the ends
        x = wide(lp(S[name](), 3000), 0.0)[:n]
    x = x / (np.abs(x).max() + 1e-9) * .5
    # as loud as the sound it replaces, less 2 dB (owner found them annoying: a touch gentler), never over -1.5 dBFS peak
    gain = (info["loud_db"] - (0 if music else 2.0)) - loudness(x)
    gain = min(gain, -1.5 - 20 * np.log10(np.abs(x).max() + 1e-9))
    x = x * 10 ** (gain / 20)
    wav = os.path.join(OUT, name + ".wav"); wavfile.write(wav, SR, np.clip(x * 32767, -32767, 32767).astype(np.int16))
    for ext, codec in (("ogg", ["-c:a", "libopus", "-b:a", "112k" if music else "80k"]), ("aac", ["-c:a", "aac", "-b:a", "128k"])):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", wav, *codec, os.path.join(OUT, name + "." + ext)], check=True)
    m = x.mean(1); sp = np.abs(np.fft.rfft(m * np.hanning(len(m)))); fr = np.fft.rfftfreq(len(m), 1 / SR)
    report[name] = dict(dur=round(len(x) / SR, 3), loud=round(loudness(x), 1), peak=round(20 * np.log10(np.abs(x).max() + 1e-9), 1), centroid=int((sp * fr).sum() / (sp.sum() + 1e-9)))
    print(f"{name:26s} {report[name]['dur']:6.2f}s loud {report[name]['loud']:6.1f} (was {info['loud_db']:6.1f}) peak {report[name]['peak']:6.1f} cen {report[name]['centroid']:5d} (was {info['centroid']})", flush=True)
json.dump(report, open(os.path.join(OUT, "report.json"), "w"), indent=0)
