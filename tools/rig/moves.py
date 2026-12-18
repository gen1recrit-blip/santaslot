"""The animation kit the symbol scripts (tools/rig/anim/<SID>.py) are written in. Runs inside Blender (bpy).

Every symbol is a 2D skeleton in Blender (tools/rig/blender/build.py): a `root` bone at the symbol's foot (it lands,
squashes and jumps from there), a `core` bone at its middle (it spins and swells about that), and a bone per cut part
(parented as tools/rig/specs/<SID>.py says), each part's picture on a plane riding its bone. A clip is one Blender
Action on that armature, keyed through this kit and played as Blender evaluates it: the game gets every part's world
matrix and opacity per frame, baked (build.py), so the motion is exactly Blender's curves.

    def animate(R):                      # in tools/rig/anim/<SID>.py
        c = R.clip("land", 24)
        c.key("root", 0, y=34, sx=.86, sy=1.2, ease="in")       # falling in, stretched
        c.key("root", 3, y=0, sx=1.28, sy=.7, ease="back")       # the hit: flat, then springs up past rest
        c.key("root", 11)                                        # no channels: back to rest on that frame
        c.dangle("bauble", freq=2.2, zeta=.22)                   # the bauble swings from what the letter did
        c.burst(R.FX.PUFF, R.at("foot"), 4, f=3, dist=26, size=18, z="back")

Channels (all offsets from the rest pose): x, y in rig units (100 = the symbol's box; y UP), r in degrees
(counter-clockwise), sx, sy (scale; s sets both), a (opacity, multiplied down the bone chain: fade `root` and
everything fades). `ease` is how the channel travels FROM this key to the next one (Blender's interpolation):
lin, const, smooth (Bezier), in, out, inout (quad/sine), in3, out3, inout3 (cubic), expo_in, expo_out, circ_in,
circ_out, back (overshoots, `back=` amount), back_in, back_inout, elastic (`amp=`, `period=`), bounce.

Positions (R.at, fx placement) are in the symbol's box as the art shows it: x right, y DOWN, 0..100.
A clip starts and ends on the rest pose (the game chains them); keys at the first and last frame are added at rest
for every channel the clip touches, unless the clip says otherwise (`end_rest=False`: the pop leaves nothing).
"""
import math
import bpy

EASES = {
    "lin": ("LINEAR", None), "const": ("CONSTANT", None), "smooth": ("BEZIER", None),
    "in": ("QUAD", "EASE_IN"), "out": ("QUAD", "EASE_OUT"), "inout": ("SINE", "EASE_IN_OUT"),
    "in3": ("CUBIC", "EASE_IN"), "out3": ("CUBIC", "EASE_OUT"), "inout3": ("CUBIC", "EASE_IN_OUT"),
    "expo_in": ("EXPO", "EASE_IN"), "expo_out": ("EXPO", "EASE_OUT"),
    "circ_in": ("CIRC", "EASE_IN"), "circ_out": ("CIRC", "EASE_OUT"),
    "back": ("BACK", "EASE_OUT"), "back_in": ("BACK", "EASE_IN"), "back_inout": ("BACK", "EASE_IN_OUT"),
    "elastic": ("ELASTIC", "EASE_OUT"), "bounce": ("BOUNCE", "EASE_OUT"),
    "sine_in": ("SINE", "EASE_IN"), "sine_out": ("SINE", "EASE_OUT"),
}
# channel -> (data path tail, array index, rest value)
CHANNELS = {"x": ("location", 0, 0.0), "y": ("location", 1, 0.0), "r": ("rotation_euler", 2, 0.0),
            "sx": ("scale", 0, 1.0), "sy": ("scale", 1, 1.0), "a": ('["a"]', None, 1.0)}


class FX:
    """the effect sprites the game already carries (front/assets/brig/fx, brig.json "fxs"), by what they are"""
    STAR_GOLD = 7; STAR_WHITE = 3; STAR_SOFT = 0; STAR_PALE = 14; PUFF = 1; FLAKE = 2; FLAKE_BIG = 16
    RAYS = 4; RAYS_GOLD = 53; RAYS_WIDE = 47; RING_GOLD = 54; RING_THIN = 6; RING_WHITE = 15; RING_PALE = 11
    GLOW_GOLD = 5; GLOW_WARM = 19; GLOW_ORANGE = 20; GLOW_GREEN = 21; GLOW_TEAL = 26; GLOW_PINK = 27
    GLOW_YELLOW = 28; GLOW_RED = 29; GLOW_MINT = 30; GLOW_CYAN = 32; GLOW_VIOLET = 33; GLOW_WHITE = 37
    CRUMB = 45; STREAK = 59; CANDY_CANE = 62; PEPPERMINT = 63; SHARD = 66


def _rng(seed):
    """a small deterministic random stream (the same clip bakes the same every time)"""
    s = [seed * 9301 + 49297]
    def r(a=0.0, b=1.0):
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return a + (b - a) * (s[0] / 0x7fffffff)
    return r


class Clip:
    def __init__(self, R, name, n, loop=False, end_rest=True):
        self.R, self.name, self.n, self.loop, self.end_rest = R, name, n, loop, end_rest
        self.keys = {}        # (bone, channel) -> {frame: (value, ease, opts)}
        self.flashes = {}     # frame -> (value, ease)
        self.dangles = []
        self.fx_bones = []
        self.seed = sum(map(ord, R.sid + name))
        R.clips.append(self)

    # ---- keys -------------------------------------------------------------------------------------------------
    def key(self, bone, f, ease="smooth", back=None, amp=None, period=None, **ch):
        """key channels of a bone at frame f; no channels = every channel this clip has keyed on it, at rest"""
        if bone not in self.R.bones:
            raise KeyError(f"{self.R.sid}.{self.name}: no bone {bone!r} (have {sorted(self.R.bones)})")
        if "s" in ch:
            v = ch.pop("s"); ch.setdefault("sx", v); ch.setdefault("sy", v)
        if not ch:
            ch = {c: CHANNELS[c][2] if c != "a" else self.R.rest_a(bone) for (b, c) in self.keys if b == bone}
        opts = dict(back=back, amp=amp, period=period)
        for c, v in ch.items():
            if c not in CHANNELS:
                raise KeyError(f"channel {c!r}")
            self.keys.setdefault((bone, c), {})[f] = (float(v), ease, opts)
        return self

    def keys_of(self, bone, rows, **common):
        """several keys at once: rows = [(frame, {channels}, ease), ...]"""
        for row in rows:
            f, ch = row[0], dict(row[1])
            self.key(bone, f, ease=row[2] if len(row) > 2 else "smooth", **{**common, **ch})
        return self

    def flash(self, f, v, ease="smooth"):
        """the gold charge over the whole symbol (0..1): the game brightens and warms it and lets it glow"""
        self.flashes[f] = (float(v), ease)
        return self

    def dangle(self, bone, freq=2.0, zeta=0.25, gain=1.0, spin_gain=1.0, limit=45.0, hang=None, window=5):
        """a loose part (a bauble on its thread, a scarf end, a hat's tip, ribbon tails, a dangling string of lights):
        a damped spring about its rest angle, driven by how its pivot really moves in this clip - follow-through and
        overlap from physics, keyed per frame (Blender's own F-curve, so it can be opened and edited)"""
        self.dangles.append(dict(bone=bone, freq=freq, zeta=zeta, gain=gain, spin_gain=spin_gain, limit=limit,
                                 hang=hang, window=window))
        return self

    # ---- effects ----------------------------------------------------------------------------------------------
    def fx_bone(self, sprite, at, w, z="front", parent=None):
        """a new effect: a sprite (FX.*) w rig units across, resting centred on `at` (box coords, y down), drawn
        behind every part (z="back"), in front of every part ("front") or just above a part (z=<part name>);
        hidden (a = 0) except where the clip keys it"""
        name = f"fx.{self.name}.{len(self.fx_bones)}"
        self.R.new_fx(name, sprite, at, w, z, parent)
        self.fx_bones.append(name)
        return name

    def burst(self, sprite, at, n, f, dist=24, size=14, dur=12, z="front", spin=180, grow=(0.3, 1.0, 0.0),
              spread=360, angle=0, ease="expo_out", jitter=0.35, rise=0.0, parent=None, fade_from=0.55):
        """n sprites thrown out from `at` at frame f, each its own way (angle, distance, size, spin), easing out and
        shrinking to nothing (never a grey fade: they get smaller as they go)"""
        rnd = _rng(self.seed + len(self.fx_bones) * 7 + int(f))
        names = []
        for i in range(n):
            th = math.radians(angle + (i + 0.5) / n * spread - spread / 2 + rnd(-jitter, jitter) * spread / n)
            d = dist * rnd(0.4, 1.2); s = rnd(0.6, 1.35); t = max(4, int(round(dur * rnd(0.75, 1.2))))
            b = self.fx_bone(sprite, at, size * s, z, parent)
            dx, dy = math.cos(th) * d, math.sin(th) * d + rise
            sp = rnd(-1, 1) * spin
            self.key(b, f, a=1, s=grow[0], x=0, y=0, r=0, ease=ease)
            self.key(b, f + max(2, int(t * 0.3)), s=grow[1], ease="smooth")
            self.key(b, f + t, x=dx, y=dy, r=sp, s=grow[2], ease="lin")
            self.key(b, f + int(t * fade_from), a=1, ease="in")
            self.key(b, f + t, a=0)
            names.append(b)
        return names

    def vanish(self, bone, f, dur=5, swell=1.12, x=0.0, y=0.0, r=0.0, end_s=0.0, ease="in3"):
        """an exit for a part: a swell at f, then it shrinks to nothing over dur frames (travelling x, y, turning r
        on the way), and is gone (a = 0) the frame after; never a see-through ghost"""
        self.key(bone, 0, a=1)
        self.key(bone, f, s=1, x=0, y=0, r=0, ease="out")
        self.key(bone, f + 1, s=swell, ease=ease)
        self.key(bone, f + dur, s=end_s, x=x, y=y, r=r, ease="const")
        self.key(bone, f + dur, a=1, ease="const")
        self.key(bone, f + dur + 1, a=0)
        return self

    def twinkle(self, sprite, at, f, size=14, dur=10, spin=90, z="front", parent=None, peak=1.0):
        """a sparkle popping on and off: grows fast with a turn, holds a breath, shrinks away"""
        b = self.fx_bone(sprite, at, size, z, parent)
        self.key(b, f, a=peak, s=0.0, r=0, ease="back", back=2.2)
        self.key(b, f + max(2, dur // 3), s=1.0, ease="inout")
        self.key(b, f + dur, s=0.0, r=spin, ease="lin")
        self.key(b, f + dur, a=peak)
        return b

    def ring(self, sprite, at, f, size=60, dur=10, z="back", from_s=0.2, peak=0.9, parent=None):
        """a shock ring spreading from a hit: grows out and thins to nothing"""
        b = self.fx_bone(sprite, at, size, z, parent)
        self.key(b, f, a=peak, s=from_s, ease="expo_out")
        self.key(b, f + dur, s=1.0)
        self.key(b, f + int(dur * 0.4), a=peak, ease="in")
        self.key(b, f + dur, a=0)
        return b

    def glow(self, sprite, at, f0, f1, size=40, peak=0.9, z="back", pulse=None, parent=None):
        """a soft light swelling in and out between f0 and f1 (a bulb lighting, a charge building)"""
        b = self.fx_bone(sprite, at, size, z, parent)
        mid = (f0 + f1) // 2 if pulse is None else pulse
        self.key(b, f0, a=0, s=0.6, ease="out")
        self.key(b, mid, a=peak, s=1.0, ease="inout")
        self.key(b, f1, a=0, s=0.8)
        return b


class Rig:
    """what an anim script sees: the bones, the parts' places, the clips it makes"""
    FX = FX

    def __init__(self, sid, arm, doc, units):
        self.sid, self.arm, self.doc, self.U = sid, arm, doc, units
        self.bones = set(b.name for b in arm.data.bones)
        self.clips = []
        self.fx = {}            # fx bone -> dict(sprite, w, z, at)
        self._new_fx = []

    def at(self, what):
        """a point in the symbol's box (x right, y down, 0..100): a part's pivot or middle, "foot", "core",
        "top", "middle", or an (x, y) pair"""
        d = self.doc
        if isinstance(what, (tuple, list)):
            return (float(what[0]), float(what[1]))
        if what == "foot":
            return (d["root"][0] * self.U, d["root"][1] * self.U)
        if what in ("core", "middle"):
            return (d["core"][0] * self.U, d["core"][1] * self.U)
        if what == "top":
            return (50.0, d["bbox"][1] * self.U)
        name, _, which = what.partition(".")
        p = next((p for p in d["parts"] if p["name"] == name), None)
        if p is None:
            raise KeyError(what)
        if which in ("", "pivot"):
            return (p["pivot"][0] * self.U, p["pivot"][1] * self.U)
        x, y, w, h = p["rect"]
        if which == "mid":
            return ((x + w / 2) * self.U, (y + h / 2) * self.U)
        if which == "top":
            return ((x + w / 2) * self.U, y * self.U)
        if which == "bottom":
            return ((x + w / 2) * self.U, (y + h) * self.U)
        raise KeyError(what)

    def offset(self, what, dx=0.0, dy=0.0):
        x, y = self.at(what)
        return (x + dx, y + dy)

    def rest_a(self, bone):
        return 0.0 if bone.startswith("fx.") else 1.0

    def clip(self, name, n, loop=None, end_rest=None):
        return Clip(self, name, n, loop=(name == "idle") if loop is None else loop,
                    end_rest=(name != "pop") if end_rest is None else end_rest)

    def new_fx(self, name, sprite, at, w, z, parent):
        self._new_fx.append((name, sprite, at, w, z, parent))
        self.fx[name] = dict(sprite=int(sprite), w=float(w), z=z, at=at, parent=parent)
        self.bones.add(name)
