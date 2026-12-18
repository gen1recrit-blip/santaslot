"""Build one symbol's skeleton in Blender, key its clips and bake them for the game (v19 symbols, 2026-12-17).

    "C:/Program Files/Blender Foundation/Blender 4.2/blender.exe" -b --factory-startup \
        --python tools/rig/blender/build.py -- <SID>

Reads art/v19/parts/<SID>/parts.json (tools/rig/cut.py) and tools/rig/anim/<SID>.py (written in tools/rig/moves.py),
writes art/v19/blend/<SID>.blend (the rig: an armature with a bone per part, the parts' pictures on planes riding
their bones, one Action per clip) and art/v19/clips/<SID>.json (every clip baked: each part's world matrix and
opacity per frame as the game draws them, thinned to the frames a straight blend cannot make; its effects; its
flash). tools/rig/pack.py puts those into the game.

Coordinates: 1 Blender unit = 1 rig unit (the symbol's box is 100 x 100); the picture lies in the XY plane, x right,
y UP (the box's y down is Blender's -y); every bone points +Y with roll 0, so a bone's local axes are the world's:
location x/y = screen right/up, rotation z = counter-clockwise, scale x/y = across/up.
"""
import importlib.util, json, math, os, sys
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE))
import moves  # noqa: E402

SID = sys.argv[sys.argv.index("--") + 1]
FPS = 30
BONE_LEN = 4.0
PARTS_DIR = os.path.join(ROOT, "art", "v19", "parts", SID)
doc = json.load(open(os.path.join(PARTS_DIR, "parts.json")))
U = 100.0 / doc["size"][0]


def bl(pt):
    """box point (x right, y down, rig units) -> Blender (x, y up)"""
    return Vector((pt[0], -pt[1], 0.0))


# ---- the scene --------------------------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
arm_data = bpy.data.armatures.new(SID + "_rig")
arm = bpy.data.objects.new(SID + "_rig", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
arm["flash"] = 0.0

R = moves.Rig(SID, arm, doc, U)
spec = importlib.util.spec_from_file_location("anim_" + SID, os.path.join(ROOT, "tools", "rig", "anim", SID + ".py"))
anim = importlib.util.module_from_spec(spec)

bones = [("root", [doc["root"][0] * U, doc["root"][1] * U], None), ("core", [doc["core"][0] * U, doc["core"][1] * U], "root")]
bones += [(b["name"], [b["pivot"][0] * U, b["pivot"][1] * U], b["parent"]) for b in doc["bones"]]
bones += [(p["name"], [p["pivot"][0] * U, p["pivot"][1] * U], p["parent"]) for p in doc["parts"]]
OWN_SCALE = {p["name"] for p in doc["parts"] if p.get("own_scale")}
for name, _, _ in bones:
    R.bones.add(name)


def make_bones(rows):
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    for name, at, _ in rows:
        b = eb.new(name)
        h = bl(at)
        b.head = h; b.tail = h + Vector((0, BONE_LEN, 0)); b.roll = 0.0
        b.use_deform = False
    for name, _, parent in rows:
        if parent:
            eb[name].parent = eb[parent]
            eb[name].use_connect = False
        if name in OWN_SCALE:
            eb[name].inherit_scale = "NONE"
    bpy.ops.object.mode_set(mode="POSE")
    for name, _, _ in rows:
        pb = arm.pose.bones[name]
        pb.rotation_mode = "XYZ"
        pb["a"] = R.rest_a(name)
    bpy.ops.object.mode_set(mode="OBJECT")


make_bones(bones)
for name, _, _ in bones:   # local axes are the world's (see the docstring)
    m = arm_data.bones[name].matrix_local
    assert abs(m[0][0] - 1) < 1e-5 and abs(m[1][1] - 1) < 1e-5 and abs(m[2][2] - 1) < 1e-5, (name, m)

# ---- the parts' pictures on planes riding their bones (the rig as it can be opened and played in Blender) --------
for p in doc["parts"]:
    x, y, w, h = [v * U for v in p["rect"]]
    z = p["z"] * 0.1
    me = bpy.data.meshes.new(p["name"])
    me.from_pydata([(x, -y - h, z), (x + w, -y - h, z), (x + w, -y, z), (x, -y, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = co
    ob = bpy.data.objects.new("part." + p["name"], me)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(p["name"])
    mat.use_nodes = True
    mat.blend_method = "BLEND"
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(PARTS_DIR, p["file"]))
    em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    me.materials.append(mat)
    b = arm_data.bones[p["name"]]
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = p["name"]
    ob.matrix_parent_inverse = (arm.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()

# ---- the clips ----------------------------------------------------------------------------------------------------
spec.loader.exec_module(anim)
anim.animate(R)
if R._new_fx:   # the effects the clips asked for: bones of their own, drawing nothing in Blender
    rows = []
    for name, sprite, at, w, z, parent in R._new_fx:
        rows.append((name, list(R.at(at)), parent))
    make_bones(rows)
    for name, sprite, at, w, z, parent in R._new_fx:
        b = arm_data.bones[name]
        b["s"] = int(sprite); b["w"] = float(w)


def fcurve(act, path, index, group):
    fc = act.fcurves.find(path, index=index if index is not None else 0)
    if fc is None:
        fc = act.fcurves.new(path, index=index if index is not None else 0, action_group=group)
    return fc


def set_keys(fc, rows):
    """rows: [(frame, value, ease, opts)], sorted; ease = the run from this key to the next"""
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(rows))
    for kp, (f, v, ease, opts) in zip(fc.keyframe_points, rows):
        kp.co = (f, v)
        interp, easing = moves.EASES[ease]
        kp.interpolation = interp
        if easing:
            kp.easing = easing
        if opts.get("back") is not None:
            kp.back = opts["back"]
        if opts.get("amp") is not None:
            kp.amplitude = opts["amp"]
        if opts.get("period") is not None:
            kp.period = opts["period"]
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()


def chan_path(bone, ch):
    tail, idx, _ = moves.CHANNELS[ch]
    if ch == "a":
        return f'pose.bones["{bone}"]["a"]', None
    return f'pose.bones["{bone}"].{tail}', idx


def rest_value(bone, ch):
    return R.rest_a(bone) if ch == "a" else moves.CHANNELS[ch][2]


def commit(c):
    act = bpy.data.actions.new(f"{SID}.{c.name}")
    act.use_fake_user = True
    last = c.n if c.loop else c.n - 1
    for (bone, ch), keys in c.keys.items():
        keys = dict(keys)
        rv = rest_value(bone, ch)
        if bone.startswith("fx."):
            # an effect lives only between its own keys: hidden (a = 0) and held still before its first key, gone the
            # frame after its last one. (Rest keys eased in from frame 0 made see-through ghosts: a sparkle swelling in
            # long before its moment and growing back after it had shrunk away.)
            if 0 not in keys:
                f1 = min(keys)
                keys[0] = (0.0 if ch == "a" else keys[f1][0], "const", {})
            if ch == "a":
                fe = max(keys)
                v, e, o = keys[fe]
                if v > 0 and fe + 1 <= last:
                    keys[fe] = (v, "const", o)
                    keys[fe + 1] = (0.0, "const", {})
            if c.loop:
                keys[c.n] = (keys[0][0], keys[0][1], keys[0][2])
        else:
            if 0 not in keys:
                keys[0] = (rv, "smooth", {})
            if c.loop:
                keys[c.n] = (keys[0][0], keys[0][1], keys[0][2])
            elif c.end_rest and last not in keys and max(keys) < last:
                keys[last] = (rv, "smooth", {})
        k = math.pi / 180 if ch == "r" else 1.0   # the kit's turns are degrees; Blender's are radians
        rows = [(f, v * k, e, o) for f, (v, e, o) in sorted(keys.items())]
        path, idx = chan_path(bone, ch)
        set_keys(fcurve(act, path, idx, bone), rows)
    if c.flashes:
        fl = dict(c.flashes)
        fl.setdefault(0, (0.0, "smooth"))
        if c.loop:
            fl[c.n] = fl[0]
        elif max(fl) < last:
            fl[last] = (0.0, "smooth")
        set_keys(fcurve(act, '["flash"]', None, "flash"), [(f, v, e, {}) for f, (v, e) in sorted(fl.items())])
    c.act = act
    return act


def reset_pose():
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
        pb["a"] = R.rest_a(pb.name)
    arm["flash"] = 0.0


def use(c):
    arm.animation_data_create()
    arm.animation_data.action = c.act
    reset_pose()


def angle_of(m):
    return math.atan2(m[1][0], m[0][0])


def run_dangle(c, d):
    """the spring: phi'' = -w^2 phi - 2 zeta w phi' - gain (u x a)/L - spin_gain alpha_parent"""
    name = d["bone"]
    pb = arm.pose.bones[name]
    parent = pb.parent
    part = next((p for p in doc["parts"] if p["name"] == name), None)
    pivot = Vector(arm_data.bones[name].head_local)
    if d["hang"] is not None:
        hang = bl(d["hang"]) - pivot
    elif part is not None:
        x, y, w, h = [v * U for v in part["rect"]]
        hang = bl((x + w / 2, y + h / 2)) - pivot
    else:
        hang = Vector((0, -10, 0))
    L = max(hang.length, 4.0)
    u0 = hang.normalized()
    n = c.n
    frames = list(range(n + 1)) if c.loop else list(range(n))
    use(c)
    P, TH = [], []
    for f in frames:
        scene.frame_set(f)
        P.append(Vector(pb.matrix.translation))
        TH.append(angle_of(parent.matrix) if parent else 0.0)
    th0 = angle_of(arm_data.bones[parent.name].matrix_local) if parent else 0.0
    for i in range(1, len(TH)):   # unwrap
        while TH[i] - TH[i - 1] > math.pi: TH[i] -= 2 * math.pi
        while TH[i] - TH[i - 1] < -math.pi: TH[i] += 2 * math.pi
    m = len(P)

    def at(i):
        if c.loop:
            return P[i % n], TH[i % n]
        i = min(max(i, 0), m - 1)
        return P[i], TH[i]

    acc, alp = [], []
    for i in range(m if not c.loop else n):
        p0, t0 = at(i - 1); p1, t1 = at(i); p2, t2 = at(i + 1)
        acc.append((p2 - 2 * p1 + p0) * FPS * FPS)
        alp.append((t2 - 2 * t1 + t0) * FPS * FPS)
    w = 2 * math.pi * d["freq"]; z = d["zeta"]
    sub = 8; dt = 1.0 / (FPS * sub)
    phi, vel = 0.0, 0.0
    cycles = 4 if c.loop else 1
    N = n if c.loop else m
    out = [0.0] * N
    for cyc in range(cycles):
        for i in range(N):
            if not c.loop and i == 0:
                out[0] = 0.0
                continue
            j0 = (i - 1) % N if c.loop else i - 1
            for s in range(sub):
                q = (s + 0.5) / sub
                a = acc[j0] * (1 - q) + acc[i] * q
                al = alp[j0] * (1 - q) + alp[i] * q
                th = (TH[j0] * (1 - q) + TH[i] * q) - th0 + phi
                u = Vector((u0.x * math.cos(th) - u0.y * math.sin(th), u0.x * math.sin(th) + u0.y * math.cos(th), 0))
                cross = u.x * a.y - u.y * a.x
                f = -w * w * phi - 2 * z * w * vel - d["gain"] * cross / L - d["spin_gain"] * al
                vel += f * dt
                phi += vel * dt
            out[i] = phi
    lim = math.radians(d["limit"])
    out = [lim * math.tanh(v / lim) for v in out]
    if not c.loop:
        win = max(1, d["window"])
        for k in range(win):
            i = N - 1 - k
            if i < 0:
                break
            t = k / win
            out[i] *= t * t * (3 - 2 * t)
    # into the bone's own turn: what the clip keyed on it plus the swing, a key a frame
    path, idx = chan_path(name, "r")
    fc = c.act.fcurves.find(path, index=idx)
    base = [fc.evaluate(f) if fc else 0.0 for f in range(N)]
    rows = [(f, base[f] + out[f], "lin", {}) for f in range(N)]
    if c.loop:
        rows.append((n, rows[0][1], "lin", {}))
    set_keys(fcurve(c.act, path, idx, name), rows)


for c in R.clips:
    commit(c)
order = {name: i for i, (name, _, _) in enumerate(bones)}
for c in R.clips:
    for d in sorted(c.dangles, key=lambda d: order.get(d["bone"], 0)):
        run_dangle(c, d)

# ---- the bake ------------------------------------------------------------------------------------------------------
PART_Z = {p["name"]: p["z"] for p in doc["parts"]}
NPARTS = len(doc["parts"])


def game_matrix(D, x0, y0):
    """Blender's delta D (armature space), applied to a box at (x0, y0) (y down) -> the CSS matrix the game draws"""
    a, b_, tx = D[0][0], D[0][1], D[0][3]
    c_, d, ty = D[1][0], D[1][1], D[1][3]
    # F D F with F = flip y, then the part's rest offset
    g00, g01, g02 = a, -b_, tx
    g10, g11, g12 = -c_, d, -ty
    return [g00, g10, g01, g11, g00 * x0 + g01 * y0 + g02, g10 * x0 + g11 * y0 + g12]


def chain_alpha(pb):
    a = 1.0
    while pb is not None:
        a *= float(pb.get("a", 1.0))
        pb = pb.parent
    return a


def thin(rows, w, h, tol=0.12, atol=0.012):
    """drop the frames a straight blend between their neighbours gets within tol (rig units at the box's corners)"""
    if len(rows) <= 2:
        return rows
    corners = [(0, 0), (w, 0), (0, h), (w, h), (w / 2, h / 2)]

    def pts(r):
        return [(r[1] * x + r[3] * y + r[5], r[2] * x + r[4] * y + r[6]) for x, y in corners]
    keep = [rows[0]]
    i = 0
    while i < len(rows) - 1:
        j = i + 2
        while j < len(rows):
            ok = True
            a, b = rows[i], rows[j]
            pa, pb_ = pts(a), pts(b)
            for k in range(i + 1, j):
                q = (rows[k][0] - a[0]) / (b[0] - a[0])
                pk = pts(rows[k])
                for (xa, ya), (xb, yb), (xk, yk) in zip(pa, pb_, pk):
                    if abs(xa + (xb - xa) * q - xk) > tol or abs(ya + (yb - ya) * q - yk) > tol:
                        ok = False; break
                # the turn: a big turn between kept frames would be blended the short way and lose its size
                ta, tb, tk = math.atan2(a[2], a[1]), math.atan2(b[2], b[1]), math.atan2(rows[k][2], rows[k][1])
                dt_ = (tb - ta + math.pi) % (2 * math.pi) - math.pi
                if abs(dt_) > math.radians(40):
                    ok = False
                if abs(a[7] + (b[7] - a[7]) * q - rows[k][7]) > atol:
                    ok = False
                if not ok:
                    break
            if not ok:
                break
            j += 1
        i = j - 1
        keep.append(rows[i])
    return keep


def rnd(r):
    return [r[0]] + [round(v, 5) for v in r[1:5]] + [round(r[5], 3), round(r[6], 3), round(r[7], 3)]


out = dict(sid=SID, w=100.0, h=100.0, parts=[], clips={})
rest_inv = {b.name: b.matrix_local.inverted() for b in arm_data.bones}
for p in doc["parts"]:
    x0, y0, w, h = [v * U for v in p["rect"]]
    out["parts"].append(dict(name=p["name"], file=p["file"], rect=p["rect"], w=round(w, 4), h=round(h, 4),
                             m=[1, 0, 0, 1, round(x0, 4), round(y0, 4)], z=p["z"], a=1.0))


def fx_z(z):
    if z == "back":
        return -1.0
    if z == "front":
        return NPARTS + 1.0
    if isinstance(z, str):
        return PART_Z[z] + 0.5
    return float(z)


for c in R.clips:
    use(c)
    n = c.n
    tracks = {p["name"]: [] for p in doc["parts"]}
    fxt = {b: [] for b in c.fx_bones}
    flash = []
    for f in range(n):
        scene.frame_set(f)
        for p in doc["parts"]:
            pb = arm.pose.bones[p["name"]]
            D = pb.matrix @ rest_inv[p["name"]]
            x0, y0 = p["rect"][0] * U, p["rect"][1] * U
            tracks[p["name"]].append([f] + game_matrix(D, x0, y0) + [chain_alpha(pb)])
        for b in c.fx_bones:
            pb = arm.pose.bones[b]
            info = R.fx[b]
            cx, cy = R.at(info["at"])
            wv = info["w"]
            D = pb.matrix @ rest_inv[b]
            fxt[b].append([f] + game_matrix(D, cx - wv / 2, cy - wv / 2) + [chain_alpha(pb)])
        flash.append([f, round(float(arm.get("flash", 0.0)), 3)])
    kf = []
    for p in out["parts"]:
        rows = tracks[p["name"]]
        rest = [0] + p["m"] + [1.0]
        moved = any(max(abs(r[k] - rest[k]) for k in range(1, 8)) > 1e-4 for r in rows)
        kf.append([rnd(r) for r in thin(rows, p["w"], p["h"])] if moved else [])
    fx = []
    for b in c.fx_bones:
        rows = fxt[b]
        on = [i for i, r in enumerate(rows) if r[7] > 0.004]
        if not on:
            continue
        i0, i1 = on[0], on[-1]
        life = rows[i0:i1 + 1]
        wv = R.fx[b]["w"]
        fx.append(dict(s=R.fx[b]["sprite"], w=round(wv, 3), z=fx_z(R.fx[b]["z"]),
                       kf=[rnd(r) for r in thin(life, wv, wv, tol=0.2, atol=0.03)]))
    fl = flash if any(v for _, v in flash) else None
    if fl:
        keep = [fl[0]] + [fl[i] for i in range(1, len(fl) - 1) if abs(fl[i][1] - (fl[i - 1][1] + fl[i + 1][1]) / 2) > 0.004] + [fl[-1]]
        fl = keep
    out["clips"][c.name] = dict(n=n, loop=bool(c.loop), kf=kf, fx=fx, flash=fl)
    rows_total = sum(len(k) for k in kf)
    print(f"  {SID}.{c.name}: {n} frames, {rows_total} part keys, {len(fx)} effects, flash {'yes' if fl else 'no'}")

os.makedirs(os.path.join(ROOT, "art", "v19", "clips"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "art", "v19", "clips", SID + ".json"), "w"), separators=(",", ":"))
os.makedirs(os.path.join(ROOT, "art", "v19", "blend"), exist_ok=True)
arm.animation_data.action = R.clips[0].act if R.clips else None
reset_pose()
scene.frame_start, scene.frame_end = 0, (R.clips[0].n - 1 if R.clips else 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "art", "v19", "blend", SID + ".blend"), relative_remap=True)
print(f"{SID}: baked {len(R.clips)} clips -> art/v19/clips/{SID}.json, art/v19/blend/{SID}.blend")
