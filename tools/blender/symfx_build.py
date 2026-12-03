# Gnome Sweet Gnome - the special symbols' effects, authored as Blender animation and baked for the game.
#
# Scene "SymFX": a flat stage in the XZ plane, 1 Blender unit = 1 board cell, +X right, +Z up.
# Every moving piece (the mower, a clod of soil, a blade of grass, a molehill...) is an image plane with its own
# Action: F-curves on location / rotation / scale, object colour alpha for opacity and a custom "u" property
# (0..1 travel along a line the game supplies, e.g. from the mower's own cell to the top of its column).
# The clips sit one after another on the timeline, a marker at the start of each.
#
# The bake samples those F-curves at 30 fps and writes frontend/assets/symfx/symfx.json; symfx.js plays it.
# Nothing here is random: a clip plays the same way every time (replays stay identical).
import bpy, json, math, os

ROOT = os.path.expanduser('~/Documents/GnomeSweetGnome')
ASSETS = ROOT + '/frontend/assets/'
SPR = json.load(open(ROOT + '/blender/symfx_sprites.json'))
FPS = 30
ROWS = 5

# ------------------------------------------------------------------ scene
old = bpy.data.scenes.get('SymFX')
if old:
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(old)
for blk in (bpy.data.collections, bpy.data.actions, bpy.data.meshes, bpy.data.materials):
    for d in list(blk):
        if d.name.startswith('FX.') and d.users == 0:
            blk.remove(d)
scn = bpy.data.scenes.new('SymFX')
scn.render.fps = FPS
scn.view_settings.view_transform = 'Standard'

MATS = {}
def material(sprite, path):
    if sprite in MATS:
        return MATS[sprite]
    m = bpy.data.materials.new('FX.' + sprite)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage')
    info = nt.nodes.new('ShaderNodeObjectInfo')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    try:
        tex.image = bpy.data.images.load(path, check_existing=True)
    except Exception as e:
        print('no preview image for', sprite, e)
    nt.links.new(tex.outputs['Color'], em.inputs['Color'])
    nt.links.new(tex.outputs['Alpha'], mul.inputs[0])
    nt.links.new(info.outputs['Alpha'], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    MATS[sprite] = m
    return m

CH = {'x': ('location', 0), 'y': ('location', 2), 'r': ('rotation_euler', 1), 'sx': ('scale', 0), 'sy': ('scale', 2),
      'a': ('color', 3), 'u': ('["u"]', 0)}
DEF = {'x': 0.0, 'y': 0.0, 'r': 0.0, 'sx': 1.0, 'sy': 1.0, 'a': 0.0, 'u': 0.0}
CLIPS = []
T0 = [1]   # where the next clip starts on the timeline


class Track:
    def __init__(self, clip, name, sprite, z=5, tag=None, piv=(.5, .5), mask=None, sym=None, size=1.0):
        self.clip, self.name, self.sprite, self.z, self.tag, self.piv, self.mask, self.sym = clip, name, sprite, z, tag, piv, mask, sym
        if sym:
            w = h = size
            path = ASSETS + 'flat/' + sym + '.webp'
        else:
            w, h = SPR[sprite]['w'], SPR[sprite]['h']
            path = ASSETS + 'symfx/' + sprite + '.webp'
        self.w, self.h = w, h
        px, py = piv
        me = bpy.data.meshes.new('FX.' + clip.name + '.' + name)
        x0, x1, z0, z1 = -px * w, (1 - px) * w, -(1 - py) * h, py * h
        me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='UV')
        for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = co
        me.materials.append(material(sym or sprite, path))
        ob = bpy.data.objects.new('FX.' + clip.name + '.' + name, me)
        ob.rotation_mode = 'XYZ'
        ob.location.y = -z * 0.01          # draw order, front to back, as depth
        ob['u'] = 0.0
        ob.color = (1, 1, 1, 0)
        clip.coll.objects.link(ob)
        act = bpy.data.actions.new('FX.' + clip.name + '.' + name)
        ob.animation_data_create()
        ob.animation_data.action = act
        slot = act.slots.new(id_type='OBJECT', name=ob.name)
        ob.animation_data.action_slot = slot
        strip = act.layers.new('Layer').strips.new(type='KEYFRAME')
        self.bag = strip.channelbag(slot, ensure=True)
        self.ob, self.fc = ob, {}
        clip.tracks.append(self)

    def k(self, f, ip='BEZIER', ez='AUTO', **ch):
        """Key channels at clip frame f. ip / ez shape the curve from this key to the next one."""
        if 's' in ch:
            s = ch.pop('s'); ch['sx'] = s; ch['sy'] = s
        for c, v in ch.items():
            path, idx = CH[c]
            fc = self.fc.get(c)
            if fc is None:
                fc = self.fc[c] = self.bag.fcurves.new(path, index=idx)
            val = -v if c == 'y' else math.radians(v) if c == 'r' else v
            kp = fc.keyframe_points.insert(self.clip.t0 + f, val)
            kp.interpolation = ip
            if ez != 'AUTO':
                kp.easing = ez
        return self

    def life(self, f0, f1, fin=0, fout=0):
        """Visible from f0 to f1 (clip frames), fading in over fin frames and out over fout."""
        # (two keys closer than 0.01 of a frame are one key to Blender - the second would replace the first - so the
        # hard cuts sit 0.02 of a frame apart)
        if fin:
            self.k(f0, 'LINEAR', a=0).k(f0 + fin, 'LINEAR', a=1)
        else:
            self.k(f0 - .02, 'CONSTANT', a=0).k(f0, 'LINEAR', a=1)
        if fout:
            self.k(f1 - fout, 'LINEAR', a=1).k(f1, 'CONSTANT', a=0)
        else:
            self.k(f1 - .02, 'LINEAR', a=1).k(f1, 'CONSTANT', a=0)
        return self

    def arc(self, f0, f1, p0, p1, lift, spin=0, r0=0):
        """A thrown thing: straight in x, a true parabola in y (two QUAD halves through the top), spinning."""
        top = min(p0[1], p1[1]) - lift
        h0, h1 = p0[1] - top, p1[1] - top
        fm = f0 + (f1 - f0) * math.sqrt(h0) / (math.sqrt(h0) + math.sqrt(h1))
        self.k(f0, 'LINEAR', x=p0[0], r=r0).k(f1, 'LINEAR', x=p1[0], r=r0 + spin)
        self.k(f0, 'QUAD', 'EASE_OUT', y=p0[1]).k(fm, 'QUAD', 'EASE_IN', y=top).k(f1, 'LINEAR', y=p1[1])
        return self

    def val(self, c, frame):
        fc = self.fc.get(c)
        if fc is None:
            return DEF[c]
        v = fc.evaluate(frame)
        return -v if c == 'y' else v


class Clip:
    def __init__(self, name):
        self.name, self.tracks, self.ev, self.hold_at, self.n = name, [], {}, None, 0
        self.t0 = T0[0]
        self.coll = bpy.data.collections.new('FX.' + name)
        scn.collection.children.link(self.coll)
        CLIPS.append(self)

    def tr(self, name, sprite=None, **kw):
        return Track(self, name, sprite, **kw)

    def end(self, n):
        self.n = int(math.ceil(n))
        m = scn.timeline_markers.new(self.name, frame=self.t0)
        T0[0] = self.t0 + self.n + 12
        return self


CLODS = ['clod1', 'clod2', 'clod3', 'clod4']
BLADES = ['blade1', 'blade2', 'blade3', 'blade4', 'blade5']
# (owner, 2026-12-03: "make it have gold animated like its coming out of the dirt with the animations and same with the
# dirt with the shovels") the soil of Gnome Gold has gold in it: nuggets and coins fly out wherever earth is thrown
GOLD = ['gnug1', 'gcoin', 'gnug2', 'gcoin2']

# ================================================================== MAGIC SHOVEL
# It flips up, stabs the ground, then whirls - a clod of soil flung onto each cell of its 3x3 as the blade comes
# round - and drops back in, buried under its own heap. The heaps sit on the cells until the game lets them go
# (hold), then shake, crumble and sink away.
C = Clip('shovel')
sh = C.tr('shovel', sym='ZP', z=30).life(0, 62, fout=3)
sh.k(0, x=0, y=0, r=0, sx=1, sy=1)
sh.k(5, y=.07, r=-16, sx=1.09, sy=.9)                               # wind-up: crouches, leaning back
sh.k(13, 'SINE', 'EASE_OUT', y=-.66, r=135, sx=.95, sy=1.07)        # tossed up, the blade swinging round to point down
sh.k(16, 'QUAD', 'EASE_IN', y=-.7, r=135, sx=1, sy=1)               # hangs
sh.k(20, y=.03, r=135, sx=.9, sy=1.15)                              # ...and stabs
sh.k(22, 'BACK', 'EASE_OUT', y=.11, r=131, sx=1.14, sy=.84)         # bites: squash
sh.k(26, y=.05, r=116, sx=1, sy=1)                                  # levers back, loading the scoop
sh.k(30, 'LINEAR', y=-.3, r=165, sx=1, sy=1)                        # up out of the ground
sh.k(46, 'SINE', 'EASE_IN_OUT', y=-.55, r=165 + 720)                # the whirl: two full turns
sh.k(50, 'QUAD', 'EASE_IN', y=-.62, r=135 + 720)
sh.k(55, y=.06, r=135 + 720, sx=.92, sy=1.12)                       # drops back in, blade first
sh.k(58, y=.12, sx=1.1, sy=.88)
C.ev.update(stab=20, whirl=30)
for j, (gx, lift) in enumerate(((-.42, .5), (.38, .62), (-.16, .78), (.5, .4))):
    g = C.tr('stabgold%d' % j, GOLD[j], z=31).life(21, 32 + j, fout=3)
    g.arc(21, 32 + j, (0, .12), (gx, .46), lift, spin=(1 if gx > 0 else -1) * (380 + 50 * j))
    g.k(21, 'LINEAR', s=.5).k(32 + j, s=.9)
ring = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, 0)]
last = 0
for i, (dx, dy) in enumerate(ring):
    tag = 'n:%d:%d' % (dx, dy)
    own = (dx, dy) == (0, 0)
    f0 = 50.0 if own else 31 + i * 1.75
    fl = 11 if not own else 10
    f1 = f0 + fl
    last = max(last, f1)
    side = -1 if (dx < 0 or (dx == 0 and i % 2)) else 1
    start = (0, -.75) if own else (.3 * dx, -.45 + .18 * dy)
    land = (dx, dy + .16)
    cl = C.tr('clod%d' % i, CLODS[i % 4], z=20, tag=tag).life(f0, f1)
    cl.arc(f0, f1, start, land, .5 if dy <= 0 else .32, spin=side * (330 + 40 * (i % 3)))
    cl.k(f0, 'LINEAR', s=.7).k(f1, s=1.12)
    C.ev['land:%d:%d' % (dx, dy)] = round(f1, 2)
    # the heap it leaves: slaps down flat, springs up, settles; pivot on the cell's floor
    p = C.tr('pile%d' % i, 'pile', z=10 + dy, tag=tag, piv=(.5, .96))
    p.life(f1, 200)
    p.k(f1, x=dx, y=dy + .49, r=0)
    p.k(f1, 'BACK', 'EASE_OUT', sx=1.32, sy=.22).k(f1 + 5, 'SINE', 'EASE_IN_OUT', sx=.93, sy=1.5).k(f1 + 8, 'SINE', 'EASE_IN_OUT', sx=1.04, sy=1.3).k(f1 + 11, sx=1, sy=1.36)
    sp = C.tr('splash%d' % i, 'splash', z=22, tag=tag).life(f1, f1 + 8, fout=5)
    sp.k(f1, x=dx, y=dy + .26).k(f1, 'QUAD', 'EASE_OUT', s=.4).k(f1 + 8, s=1.2)
    pb = C.tr('pebble%d' % i, 'pebble', z=21, tag=tag).life(f1, f1 + 9, fout=3)
    pb.arc(f1, f1 + 9, (dx, dy + .2), (dx + side * .42, dy + .46), .34, spin=side * 300)
    for j, gd in enumerate((-side, side)):
        ge = f1 + 9 + j * 1.5
        g = C.tr('gold%d_%d' % (i, j), GOLD[(i + j) % 4], z=23, tag=tag).life(f1, ge, fout=3)
        g.arc(f1, ge, (dx, dy + .18), (dx + gd * (.36 + .1 * j), dy + .45), .52 - .12 * j, spin=gd * (420 + 60 * j))
        g.k(f1, 'LINEAR', s=.55).k(ge, s=.95)
    gl = C.tr('glint%d' % i, 'spark', z=24, tag=tag).life(f1 + 2, f1 + 10.5)
    gl.k(f1 + 2, 'SINE', 'EASE_IN_OUT', x=dx + side * .12, y=dy + .2, s=0, r=0).k(f1 + 6, 'SINE', 'EASE_IN_OUT', s=1.15, r=45).k(f1 + 10.5, s=0, r=90)
HOLD = int(last + 12)
C.hold_at = HOLD
C.ev['hold'] = HOLD
for i, (dx, dy) in enumerate(ring):
    p = [t for t in C.tracks if t.name == 'pile%d' % i][0]
    f = HOLD + i * .4
    for j in range(6):                                                # the shake before it gives
        p.k(f + j * 1.4, 'LINEAR', x=dx + (.04 if j % 2 else -.04) * (1 if j < 5 else 0))
    p.k(f + 8.4, 'QUAD', 'EASE_IN', sx=1, sy=1.36).k(f + 17, sx=1.25, sy=.12)
    p.k(f + 11, 'LINEAR', a=1).k(f + 17, 'CONSTANT', a=0)
    for j, sd in enumerate((-1, 1)):                                   # two crumbs roll off
        cr = C.tr('crumb%d_%d' % (i, j), CLODS[(i + j) % 4], z=21, tag='n:%d:%d' % (dx, dy)).life(f + 8, f + 17, fout=4)
        cr.arc(f + 8, f + 17, (dx + sd * .18, dy + .15), (dx + sd * .5, dy + .47), .2, spin=sd * 260)
        cr.k(f + 8, 'LINEAR', s=.5).k(f + 17, s=.3)
    cn = C.tr('crumbgold%d' % i, GOLD[(i + 2) % 4], z=22, tag='n:%d:%d' % (dx, dy)).life(f + 7, f + 18, fout=3)
    cn.arc(f + 7, f + 18, (dx, dy + .3), (dx + (.3 if i % 2 else -.3), dy + .47), .42, spin=(1 if i % 2 else -1) * 400)
    cn.k(f + 7, 'LINEAR', s=.5).k(f + 18, s=.85)
C.end(HOLD + 9 * .4 + 19)

# ================================================================== MEAN MOWER
# Anchored on the top cell of its column. It starts on its own cell (u = 1: the game supplies the line from the
# column's top cell to it), crouches, leaps to the top of the column, revs - rattling, smoke puffing, rearing
# back - and charges down the column, mowing every cell: clippings fly out both sides and a strip of fresh-cut
# grass is left on each. It runs off the bottom. The cut grass stays until the game lets it go (hold).
C = Clip('mower')
PERCH = -.55
m = C.tr('mower', sym='GP', z=40)
m.k(0, 'LINEAR', u=1).k(6, 'SINE', 'EASE_IN_OUT', u=1).k(18, 'LINEAR', u=0)
m.k(0, x=0, y=0, r=0, sx=1, sy=1)
m.k(4, y=.05, r=5, sx=1.13, sy=.86)                                # crouch
m.k(6, 'QUAD', 'EASE_OUT', y=0, r=8, sx=.92, sy=1.13)              # springs
m.k(12.5, 'QUAD', 'EASE_IN', y=PERCH - .62, r=14, sx=.97, sy=1.05) # top of the leap, nose up
m.k(18, 'BACK', 'EASE_OUT', y=PERCH + .04, r=-7, sx=1.17, sy=.8)   # lands heavy
m.k(22, y=PERCH, r=0, sx=.97, sy=1.04)
m.k(25, 'LINEAR', y=PERCH, r=0, sx=1, sy=1)
for j in range(12):                                                 # the rev: rattles, rearing back
    f = 26 + j
    w = j / 11
    m.k(f, 'LINEAR', x=(.03 if j % 2 else -.03), r=12 * w + (1.6 if j % 2 else -1.6), y=PERCH - .05 * w, sx=1 + .03 * (j % 2), sy=1 - .03 * (j % 2))
GO = 38
m.k(GO, 'QUAD', 'EASE_IN', x=0, y=PERCH - .05, sx=1, sy=1)
m.k(GO, 'BACK', 'EASE_OUT', r=12)
m.k(GO + 4, 'LINEAR', r=-17)                                        # nose down: it goes
V0 = 8.0                                                            # frames of the launch (quad ease in)
Y1 = .6
END_Y = ROWS - 1 + .95
VEL = 2 * (Y1 - (PERCH - .05)) / V0                                 # cells a frame once it is rolling
FRUN = GO + V0
FEND = FRUN + (END_Y - Y1) / VEL
m.k(FRUN, 'LINEAR', y=Y1, sx=.93, sy=1.1)
m.k(FEND, 'LINEAR', y=END_Y, sx=.93, sy=1.1)
j = 0
f = GO + 5.0
while f < FEND:                                                      # bucking as it runs
    m.k(f, 'SINE', 'EASE_IN_OUT', r=-17 + (3.5 if j % 2 else -3.5), x=(.035 if j % 2 else -.035))
    f += 2.5; j += 1
fade0 = FRUN + (ROWS - 1 + .35 - Y1) / VEL
m.k(-1, 'CONSTANT', a=0).k(0, 'LINEAR', a=1).k(fade0, 'LINEAR', a=1).k(FEND, 'CONSTANT', a=0)
def passes(k):                                                       # the frame its middle crosses row k
    if k < Y1:
        return GO + V0 * math.sqrt((k - (PERCH - .05)) / (Y1 - (PERCH - .05)))
    return FRUN + (k - Y1) / VEL
C.ev.update(hop=6, land=18, rev=26, go=GO)
for i, f in enumerate((1, 27, 31, 35)):                              # exhaust: one as it springs, three in the rev
    s = C.tr('smoke%d' % i, 'smoke', z=38).life(f, f + 11, fout=7)
    x0, y0 = (.42, .1) if i == 0 else (.46, PERCH - .12)
    s.k(f, 'QUAD', 'EASE_OUT', x=x0, y=y0, s=.35, r=0).k(f + 11, x=x0 + .45 + .08 * i, y=y0 - .4, s=1.25, r=30)
    if i == 0:
        s.k(f, 'CONSTANT', u=1)
HOLD = int(math.ceil(FEND)) + 5
for k in range(ROWS):
    f = passes(k)
    C.ev['row%d' % k] = round(f, 2)
    side = 1 if k % 2 == 0 else -1
    tf = C.tr('tuft%d' % k, 'tuft', z=6 + k, piv=(.5, .98)).life(f, 400)
    tf.k(f, x=0, y=k + .49, r=0)
    tf.k(f, 'BACK', 'EASE_OUT', sx=.55, sy=0).k(f + 5, 'SINE', 'EASE_IN_OUT', sx=1.04, sy=1.3).k(f + 9, sx=1, sy=1)
    cp = C.tr('clump%d' % k, 'clump', z=12 + k, piv=(.5, .9)).life(f + 2, 400)
    cp.k(f + 2, x=side * .27, y=k + .47, r=side * 6).k(f + 2, 'BACK', 'EASE_OUT', s=0).k(f + 7, s=.9)
    for i in range(8):                                               # clippings out both sides
        sd = 1 if i % 2 == 0 else -1
        b = C.tr('blade%d_%d' % (k, i), BLADES[(i + k) % 5], z=34)
        f0 = f - .5 + (i // 2) * .8
        f1 = f0 + 10 + (i % 3) * 1.5
        b.life(f0, f1, fout=4)
        b.arc(f0, f1, (sd * .16, k - .08), (sd * (.52 + .13 * (i % 3) + .05 * (i // 2)), k + .2 + .09 * ((i * 2) % 3)), .3 + .12 * (i % 3), spin=sd * (240 + 55 * i), r0=sd * 20)
        b.k(f0, 'LINEAR', s=.75).k(f1, s=1.05)
    # MAX only: a flower blooms on every cell it mowed
    fl = C.tr('bloom%d' % k, 'daisy' if k % 2 == 0 else 'tulip', z=14 + k, tag='max').life(f + 5, 400)
    fl.k(f + 5, x=-side * .26, y=k + .12).k(f + 5, 'BACK', 'EASE_OUT', s=0, r=-side * 120).k(f + 12, s=1.15, r=0)
    for i in range(3):
        pt = C.tr('petal%d_%d' % (k, i), 'petal', z=33, tag='max').life(f + 6, f + 19, fout=5)
        pt.arc(f + 6, f + 19, (-side * .26, k + .1), (-side * .26 + (i - 1) * .42, k + .4), .42 + .08 * i, spin=(i - 1) * 300 + 120)
    # after the hold: the cut grass wilts away, the clump is blown off, the flower spins shut
    g = HOLD + k * 1.3
    tf.k(g, 'QUAD', 'EASE_IN', sx=1, sy=1).k(g + 8, sx=.8, sy=0)
    tf.k(g + 3, 'LINEAR', a=1).k(g + 8, 'CONSTANT', a=0)
    cp.k(g, 'LINEAR', a=1).k(g + 10, 'CONSTANT', a=0)
    cp.arc(g, g + 10, (side * .27, k + .47), (side * .95, k + .2), .28, spin=side * 200, r0=side * 6)
    fl.k(g, 'BACK', 'EASE_IN', s=1.15, r=0).k(g + 8, s=0, r=side * 160)
    fl.k(g + 7.9, 'LINEAR', a=1).k(g + 8, 'CONSTANT', a=0)
C.hold_at = HOLD
C.ev['hold'] = HOLD
C.end(HOLD + ROWS * 1.3 + 12)

# ================================================================== MOLES
HOLE_Y = .14                                   # where the hole sits in the cell
GROUND = .3                                    # just under the hole's front rim: below this the mole is underground
MASK = (-.9, -2.4, .9, GROUND)
HS = .8                                        # the molehill's size
HOLE = SPR['hill']['hole']
HPIV = (HOLE[0], HOLE[1])
def hill(C, f0, f1, z=10):
    """A molehill pushing up at f0 and sinking away by f1: the mound, and its front lip (drawn over the mole)."""
    out = []
    for nm, zz in (('hill', z), ('hill_lip', z + 4)):
        h = C.tr(nm, nm, z=zz, piv=HPIV).life(f0, f1)
        h.k(f0, x=0, y=HOLE_Y, r=0)
        h.k(f0, 'BACK', 'EASE_OUT', sx=HS * .5, sy=0).k(f0 + 4, sx=HS, sy=HS)
        h.k(f1 - 4, 'QUAD', 'EASE_IN', sx=HS, sy=HS).k(f1, sx=HS * 1.15, sy=.05)
        out.append(h)
    sp = C.tr('splash', 'splash', z=z + 6).life(f0, f0 + 8, fout=5)
    sp.k(f0, x=0, y=HOLE_Y - .04).k(f0, 'QUAD', 'EASE_OUT', s=.35).k(f0 + 8, s=1.05)
    for j, (gx, lift, gs) in enumerate(((-.46, .5, 'gcoin'), (.42, .62, 'gnug2'), (.1, .8, 'gcoin2'))):
        g = C.tr('hillgold%d' % j, gs, z=z + 7).life(f0 + 1, f0 + 12 + j, fout=3)
        g.arc(f0 + 1, f0 + 12 + j, (0, HOLE_Y - .05), (gx, HOLE_Y + .3), lift, spin=(1 if gx > 0 else -1) * (400 + 60 * j))
        g.k(f0 + 1, 'LINEAR', s=.5).k(f0 + 12 + j, s=.9)
    gt = C.tr('hillglint', 'spark', z=z + 8).life(f0 + 3, f0 + 14)
    gt.k(f0 + 3, 'SINE', 'EASE_IN_OUT', x=.05, y=HOLE_Y - .2, s=0, r=0).k(f0 + 8, 'SINE', 'EASE_IN_OUT', s=1.2, r=45).k(f0 + 14, s=0, r=90)
    return out

# it crouches, hops and dives head-first into the ground, a molehill pushing up where it went in
C = Clip('mole_dive')
# (two tracks, the same motion: standing in the open until the top of its hop, then behind the ground line)
for mo in (C.tr('mole', sym='ST', z=12).life(0, 10), C.tr('mole_in', sym='ST', z=12, mask=MASK).life(10, 18)):
    mo.k(0, x=0, y=0, r=0, sx=1, sy=1)
    mo.k(4, y=.05, sx=1.12, sy=.87)
    mo.k(6, 'QUAD', 'EASE_OUT', y=0, sx=.93, sy=1.1)
    mo.k(10, 'QUAD', 'EASE_IN', y=-.38, r=-10, sx=.96, sy=1.06)
    mo.k(17, y=1.2, r=8, sx=.88, sy=1.14)
hill(C, 9, 24)
C.ev['under'] = 16
C.end(24)

# the tunnel: a bump of soil running along the line to the next cell (u), crumbs kicked up behind it
C = Clip('mole_burrow')
bp = C.tr('bump', 'pile', z=9, piv=(.5, .96)).life(0, 9, fin=1, fout=1)
bp.k(0, 'SINE', 'EASE_IN_OUT', u=0).k(9, u=1)
bp.k(0, x=0, y=.44, r=0)
for j in range(7):
    bp.k(j * 1.5, 'SINE', 'EASE_IN_OUT', sx=.5 - (.06 if j % 2 else 0), sy=.5 + (.2 if j % 2 else 0))
for j, uu in enumerate((.2, .45, .7)):
    cr = C.tr('crumb%d' % j, CLODS[j], z=10).life(2 + j * 2, 8 + j * 2, fout=3)
    cr.k(0, 'CONSTANT', u=uu)
    sd = 1 if j % 2 else -1
    cr.arc(2 + j * 2, 8 + j * 2, (0, .36), (sd * .2, .46), .26, spin=sd * 240)
    cr.k(2 + j * 2, 'LINEAR', s=.36).k(8 + j * 2, s=.24)
for j, uu in enumerate((.33, .62)):
    g = C.tr('burrowgold%d' % j, GOLD[j * 2], z=11).life(3 + j * 3, 10 + j * 3, fout=3)
    g.k(0, 'CONSTANT', u=uu)
    sd = -1 if j % 2 else 1
    g.arc(3 + j * 3, 10 + j * 3, (0, .36), (sd * .24, .46), .34, spin=sd * 360)
    g.k(3 + j * 3, 'LINEAR', s=.4).k(10 + j * 3, s=.6)
C.end(13)

# it pops up through a fresh molehill, snaps at the symbol and drops back; the hill sinks behind it
C = Clip('mole_pop')
hill(C, 0, 24)
mo = C.tr('mole', sym='ST', z=12, mask=MASK).life(2, 20)
mo.k(2, 'BACK', 'EASE_OUT', x=0, y=1.2, r=0, sx=.9, sy=1.12)
mo.k(7, y=-.02, sx=1, sy=1)
mo.k(9, y=-.08, r=-9, sx=1.14, sy=.88)                               # CHOMP
mo.k(11, y=.02, r=7, sx=.93, sy=1.1)
mo.k(13, 'SINE', 'EASE_IN_OUT', y=-.02, r=0, sx=1, sy=1)
mo.k(15, 'QUAD', 'EASE_IN', y=-.06)
mo.k(20, y=1.2, sx=.9, sy=1.12)
C.ev.update(chomp=9, down=19)
C.end(24)

# the last one: it jumps right out, wriggles with a full belly, and dives back in for good
C = Clip('mole_exit')
hill(C, 0, 40)
mo = C.tr('mole', sym='ST', z=12, mask=MASK).life(2, 36)
mo.k(2, 'BACK', 'EASE_OUT', x=0, y=1.2, r=0, sx=.9, sy=1.14)
mo.k(8, y=-.02, sx=1, sy=1)
mo.k(10, y=-.08, r=-9, sx=1.14, sy=.88)                              # the last CHOMP
mo.k(12, 'QUAD', 'EASE_OUT', y=0, r=0, sx=.94, sy=1.08)
mo.k(17, 'QUAD', 'EASE_IN', y=-.78, r=-10, sx=1, sy=1)                # jumps clear
mo.k(21, 'SINE', 'EASE_IN_OUT', y=-.3, r=10, sx=1.08, sy=.93)
mo.k(24, 'SINE', 'EASE_IN_OUT', y=-.4, r=-9, sx=.97, sy=1.04)
mo.k(27, 'SINE', 'EASE_IN_OUT', y=-.3, r=7, sx=1.05, sy=.96)
mo.k(30, 'QUAD', 'EASE_IN', y=-.44, r=0, sx=.96, sy=1.06)
mo.k(36, y=1.25, sx=.88, sy=1.15)
for j, (gx, lift, gs) in enumerate(((-.4, .45, 'gnug1'), (.44, .55, 'gcoin'))):
    g = C.tr('divegold%d' % j, gs, z=17).life(33, 40, fout=2)
    g.arc(33, 40, (0, HOLE_Y - .05), (gx, HOLE_Y + .28), lift, spin=(1 if gx > 0 else -1) * 420)
    g.k(33, 'LINEAR', s=.5).k(40, s=.85)
C.ev.update(chomp=10, down=35)
C.end(40)

# ================================================================== LUCKY CLOVER / MOONLIGHT HOUSE
# clover leaves sprout in a ring round the token, sparkles winking between them; they whirl away
C = Clip('clover_sprout')
for i in range(6):
    a = math.radians(i * 60 + 30)
    cx, cy = math.sin(a), -math.cos(a)
    lf = C.tr('leaf%d' % i, 'clover', z=8, piv=(.5, .8)).life(i * .8, 30, fout=4)
    f = i * .8
    lf.k(f, 'BACK', 'EASE_OUT', x=cx * .3, y=cy * .3, s=0, r=math.degrees(a) - 70)
    lf.k(f + 7, 'SINE', 'EASE_IN_OUT', x=cx * .56, y=cy * .56, s=1.05, r=math.degrees(a))
    lf.k(f + 12, 'SINE', 'EASE_IN_OUT', s=.92, r=math.degrees(a) + 8)
    lf.k(18, 'QUAD', 'EASE_IN', x=cx * .56, y=cy * .56, s=1, r=math.degrees(a))
    lf.k(30, x=cx * 1.05, y=cy * 1.05, s=.3, r=math.degrees(a) + 200)
    sp = C.tr('spark%d' % i, 'spark', z=9).life(5 + i * 1.6, 17 + i * 1.6)
    b = math.radians(i * 60)
    sp.k(5 + i * 1.6, 'SINE', 'EASE_IN_OUT', x=math.sin(b) * .5, y=-math.cos(b) * .5, s=0, r=0)
    sp.k(11 + i * 1.6, 'SINE', 'EASE_IN_OUT', s=1.1, r=45).k(17 + i * 1.6, s=0, r=90)
C.end(31)

# fireflies drift up out of the house, winking
C = Clip('house_glow')
for i in range(8):
    f = i * 1.7
    sd = 1 if i % 2 else -1
    ff = C.tr('fly%d' % i, 'spark', z=8).life(f, f + 20, fin=2, fout=5)
    x0 = (i - 3.5) * .09
    ff.k(f, 'SINE', 'EASE_IN_OUT', x=x0).k(f + 7, 'SINE', 'EASE_IN_OUT', x=x0 + sd * .22).k(f + 14, 'SINE', 'EASE_IN_OUT', x=x0 - sd * .12).k(f + 20, x=x0 + sd * .3)
    ff.k(f, 'QUAD', 'EASE_OUT', y=.12).k(f + 20, y=-.72 - .05 * (i % 3))
    for j in range(5):
        ff.k(f + j * 5, 'SINE', 'EASE_IN_OUT', s=(.55 if j % 2 else .28), r=j * 40)
C.end(8 * 1.7 + 21)

# ================================================================== a shooting star (the night skies)
# u runs along the line it falls on (the game turns the whole clip to its angle); 1 unit = the streak's length.
# The head leads, the tail growing out behind it and shrinking away at the end; three glints wink where it passed.
C = Clip('shooting_star')
st = C.tr('streak', 'shootstar', z=5, piv=(.91, .5)).life(0, 17, fin=2, fout=6)
st.k(0, 'LINEAR', u=0).k(17, u=1)
st.k(0, 'QUAD', 'EASE_OUT', x=0, y=0, sx=.25, sy=.8).k(5, 'LINEAR', sx=1, sy=1).k(11, 'QUAD', 'EASE_IN', sx=1, sy=1).k(17, sx=.45, sy=.6)
for j, uu in enumerate((.3, .55, .8)):
    f = uu * 17
    sp = C.tr('glint%d' % j, 'spark', z=4).life(f, f + 8)
    sp.k(0, 'CONSTANT', u=uu)
    sp.k(f, 'SINE', 'EASE_IN_OUT', x=0, y=(.03 if j % 2 else -.03), s=0, r=0).k(f + 3, 'SINE', 'EASE_IN_OUT', s=.28, r=30).k(f + 8, s=0, r=70)
C.end(26)

# ================================================================== GNOME GOLD: the gold's own life
# (owner, 2026-12-03: "make the gold look better animated on all of them". A treasure chest that rattled, burst open and
# shut again was built here too; the owner dropped it the same night: "okay nevermind dont do the chest".)
# the gold lying about the garden: a twinkle (1 unit = how big the game wants it, about four times the star)
C = Clip('gold_glint')
sp = C.tr('a', 'spark', z=5).life(0, 14)
sp.k(0, 'SINE', 'EASE_IN_OUT', x=0, y=0, s=0, r=0).k(6, 'SINE', 'EASE_IN_OUT', s=1, r=45).k(14, s=0, r=90)
s2 = C.tr('b', 'spark', z=5).life(5, 17)
s2.k(5, 'SINE', 'EASE_IN_OUT', x=.55, y=-.4, s=0, r=20).k(10, 'SINE', 'EASE_IN_OUT', s=.55, r=60).k(17, s=0, r=110)
C.end(18)

# a bigger flare: a soft light swells under a turning star
C = Clip('gold_shine')
gl = C.tr('glow', 'gglow', z=4).life(0, 22, fin=4, fout=8)
gl.k(0, 'SINE', 'EASE_IN_OUT', x=0, y=0, s=.3).k(9, 'SINE', 'EASE_IN_OUT', s=1.5).k(22, s=.8)
st = C.tr('star', 'spark', z=5).life(2, 20)
st.k(2, 'SINE', 'EASE_IN_OUT', x=0, y=0, s=0, r=0).k(9, 'SINE', 'EASE_IN_OUT', s=1.9, r=60).k(20, s=0, r=140)
C.end(23)

# a coin jumps off a heap, turning over as it flies, lands a little way off, bounces, and winks
C = Clip('gold_flip')
co = C.tr('coin', 'gcoin', z=5).life(0, 26, fout=4)
co.arc(0, 16, (0, 0), (.9, .25), 1.6, spin=540)
co.arc(16, 22, (.9, .25), (1.15, .25), .22, spin=120, r0=540)
for j in range(6):
    co.k(j * 3, 'SINE', 'EASE_IN_OUT', sx=(1 if j % 2 == 0 else .15))
co.k(18, sx=1)
co.k(0, 'LINEAR', sy=1)
wk = C.tr('wink', 'spark', z=6).life(16, 26)
wk.k(16, 'SINE', 'EASE_IN_OUT', x=.95, y=.1, s=0, r=0).k(20, 'SINE', 'EASE_IN_OUT', s=1.6, r=45).k(26, s=0, r=90)
C.end(27)

# ------------------------------------------------------------------ bake
scn.frame_start, scn.frame_end = 1, T0[0]
out = {'fps': FPS, 'sprites': {k: {'w': v['w'], 'h': v['h']} for k, v in SPR.items()}, 'clips': {}}
nums = 0
for C in CLIPS:
    tracks = []
    for t in C.tracks:
        for fc in t.fc.values():
            fc.update()
        rows, f0 = [], None
        use_u = 'u' in t.fc
        lastvis = -1
        for f in range(C.n + 1):
            F = C.t0 + f
            a = t.val('a', F)
            if f0 is None:
                if a <= .004:
                    continue
                f0 = f
            x, y, r, sx, sy = t.val('x', F), t.val('y', F), t.val('r', F), t.val('sx', F), t.val('sy', F)
            cs, sn = math.cos(r), math.sin(r)
            # screen matrix (y down), rotation clockwise positive: p' = R * S * p + t
            row = [cs * sx, sn * sx, -sn * sy, cs * sy, x, y, max(0.0, min(1.0, a))]
            if use_u:
                row.append(t.val('u', F))
            rows.append([round(v, 4) for v in row])
            if a > .004:
                lastvis = len(rows)
        if f0 is None:
            continue
        rows = rows[:lastvis]
        flat = [v for row in rows for v in row]
        nums += len(flat)
        d = {'s': ('$' + t.sym) if t.sym else t.sprite, 'z': t.z, 'piv': list(t.piv), 'f0': f0, 'k': 8 if use_u else 7, 'm': flat}
        if t.tag:
            d['tag'] = t.tag
        if t.mask:
            d['mask'] = list(t.mask)
        tracks.append(d)
    out['clips'][C.name] = {'n': C.n, 'hold': C.hold_at, 'ev': C.ev, 'tr': tracks}
    print('%-14s %3d frames  %3d tracks  hold %s' % (C.name, C.n, len(tracks), C.hold_at))
dst = ASSETS + 'symfx/symfx.json'
json.dump(out, open(dst, 'w'), separators=(',', ':'))
print('wrote', dst, os.path.getsize(dst), 'bytes,', nums, 'numbers; timeline', T0[0], 'frames')
print('bake done')
