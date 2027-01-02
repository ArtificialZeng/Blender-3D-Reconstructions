import bpy as B, bmesh, numpy as np, pickle, os, math, json, random, sys
from mathutils import Vector, Euler, Matrix, Quaternion
from math import *

P = os.path.dirname(os.path.realpath(__file__))
os.chdir(P)
B.ops.wm.read_factory_settings(use_empty=True)
S = B.context.scene
S.name = "衡 | Tang · No. 01"
S.unit_settings.system = "METRIC"
S.unit_settings.scale_length = 0.001
S.unit_settings.length_unit = "MILLIMETERS"
S.render.engine = "CYCLES"
S.cycles.samples = 48
S.cycles.use_denoising = True
S.cycles.max_bounces = 6
S.cycles.diffuse_bounces = 1
S.cycles.glossy_bounces = 4
S.render.resolution_x = 3840
S.render.resolution_y = 2160
S.render.resolution_percentage = 100
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.render.fps = 24
S.frame_end = 768
S.render.film_transparent = False
random.seed(251)


def group(name):
    c = B.data.collections.new(name)
    S.collection.children.link(c)
    return c


studio = group("00   Studio   |   光棚")
rig = group("01   Joints   |   转轴")
top = group("02   Canopy   |   上盖")
low = group("03   Basket   |   下壳")
chain = group("04   Pendant   |   链与钩")
hoop = group("05   Bearings   |   双机环")
bowl = group("06   Crucible   |   金盂")


def obj(n, data, c, p, loc=(0, 0, 0)):
    o = B.data.objects.new(n, data)
    c.objects.link(o)
    o.parent = p
    o.location = loc
    if data == None:
        o.empty_display_type = "ARROWS"
        o.empty_display_size = 1.5
    return o


def joint(n, p=None):
    return obj(n, None, rig, p)


body = joint("00 • SHELL")
lid = joint("01 • CAP", body)
cup = joint("02 • BASE", body)
a = joint("03 • OUTER | X", body)
b = joint("04 • INNER | Y", a)
g = joint("05 • GOLD | X", b)
link = joint("06 • CHAIN", lid)


def setmat(m, s, v):
    if s in m.inputs:
        m.inputs[s].default_value = v


def metal(name, hi, lo, rough, weight=1.0, freq=1, bump=0.012):
    m = B.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*hi, 1)
    m.metallic = weight
    m.roughness = rough
    nodes = m.node_tree.nodes

    def new(kind, x, y):
        v = nodes.new(kind)
        v.location = (x, y)
        return v

    def wire(a, t, u, v):
        m.node_tree.links.new(a.outputs[t], u.inputs[v])

    sh = nodes.get("Principled BSDF")
    setmat(sh, "Metallic", weight)
    setmat(sh, "Roughness", rough)
    tc = new("ShaderNodeTexCoord", -1100, 90)

    def noise(scale, detail, y):
        z = new("ShaderNodeTexNoise", -870, y)
        setmat(z, "Scale", scale)
        setmat(z, "Detail", detail)
        setmat(z, "Roughness", 0.68)
        wire(tc, "Object", z, "Vector")
        return z

    z = noise(0.78 * freq, 6, 260)
    t = noise(30, 3, -300)

    def ramp(z, y, A, C, th1, th2, key):
        cr = new("ShaderNodeValToRGB", -515, y)
        p, q = cr.color_ramp.elements
        p.position = th1
        p.color = (*A, 1)
        q.position = th2
        q.color = (*C, 1)
        wire(z, "Fac", cr, "Fac")
        wire(cr, "Color", sh, key)

    ramp(z, 350, lo, hi, 0.29, 0.615, "Base Color")
    ramp(z, 42, [rough + 0.175] * 3, [rough - 0.08] * 3, 0.28, 0.63, "Roughness")
    v = new("ShaderNodeBump", -400, -240)
    setmat(v, "Strength", 0.30)
    setmat(v, "Distance", bump)
    wire(t, "Fac", v, "Height")
    wire(v, "Normal", sh, "Normal")
    return m


silver = metal("银 • 霜面", (0.87, 0.819, 0.695), (0.279, 0.241, 0.197), 0.255)
aged = metal("银 • 烟痕", (0.66, 0.555, 0.41), (0.079, 0.045, 0.032), 0.28)
bright = metal("银 • 抛边", (0.94, 0.91, 0.84), (0.41, 0.335, 0.24), 0.202, bump=0.012)
ink = metal("錾线 • 硫色", (0.158, 0.087, 0.04), (0.023, 0.009, 0.005), 0.36, 0.78)
gold = metal("金 • 锤揲", (0.99, 0.532, 0.109), (0.695, 0.274, 0.036), 0.224, bump=0.012)
lip = metal("金 • 边线", (1, 0.72, 0.242), (0.81, 0.3, 0.042), 0.19, bump=0.012)


def geometry(n, v, f, mat, C, parent, smooth=False, fix=False, bevel=0, loc=(0, 0, 0)):
    m = B.data.meshes.new(n)
    m.from_pydata(v, [], f)
    m.update()
    if fix:
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(m)
        bm.free()
    if smooth:
        m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), dtype=bool))
    m.materials.append(mat)
    o = obj(n, m, C, parent, loc)
    if bevel:
        mod = o.modifiers.new("Burnished edge", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = radians(32)
        mod.use_clamp_overlap = False
        mod.harden_normals = True
    return o


def lathe(n, profile, mat, C, parent, loc=(0, 0, 0), axis="Z", seg=160):
    v = []
    f = []
    h = len(profile)
    for i in range(seg):
        t = 2 * pi * i / seg
        for r, z in profile:
            v.append((r * cos(t), r * sin(t), z))
        for j in range(h):
            k = i * h
            l = (i + 1) % seg * h
            kk = (j + 1) % h
            f.append((k + j, l + j, l + kk, k + kk))
    o = geometry(n, v, f, mat, C, parent, True, True, loc=loc)
    if axis == "X":
        o.rotation_euler.y = pi / 2
    if axis == "Y":
        o.rotation_euler.x = -pi / 2
    return o


def section(r, z, w, h, k):
    return [
        (r + a * w / 2 - a * k + k * cos(t), z + b * h / 2 - b * k + k * sin(t))
        for i, (a, b) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
        for t in np.linspace(pi * i / 2, pi * (i + 1) / 2, 5)
    ]


def band(n, r, z, w, h, k, m, C, p):
    return lathe(n, section(r, z, w, h, k), m, C, p)


def tor(n, r, w, m, C, p, loc, axis="Z", seg=96, h=12):
    return lathe(
        n,
        [(r + w * cos(t), w * sin(t)) for t in np.arange(h) * 2 * pi / h],
        m,
        C,
        p,
        loc,
        axis,
        seg,
    )


def peg(n, rad, l, m, C, p, loc, axis="Z", edge=0.08):
    return lathe(
        n,
        section(rad / 2 + 0.0005, 0, rad - 0.001, l, min(l * 0.48, rad * 0.35, edge)),
        m,
        C,
        p,
        loc,
        axis,
        48,
    )


def wires(n, paths, m, C, p, d=1, res=1):
    data = B.data.curves.new(n, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 2
    data.bevel_resolution = res
    data.bevel_depth = d
    data.use_fill_caps = True
    data.materials.append(m)
    for r, pts in paths:
        sp = data.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        sp.points.foreach_set("co", np.c_[pts, np.ones(len(pts))].astype("f").ravel())
        sp.points.foreach_set("radius", np.full(len(pts), r, dtype="f"))
    return obj(n, data, C, p)


def balls(n, items, m, C, p, seg=14, rows=8):
    v = []
    f = []
    for center, r, h in items:
        z = Vector(center).normalized()
        x = z.orthogonal().normalized()
        y = z.cross(x)
        t = len(v)
        for j in range(rows + 1):
            a = pi * (j + 0.001) / (rows + 0.002)
            for i in range(seg):
                b = 2 * pi * i / seg
                v.append(
                    Vector(center)
                    + z * (h * cos(a))
                    + (x * cos(b) + y * sin(b)) * (r * sin(a))
                )
                if j:
                    k = t + (j - 1) * seg
                    l = (i + 1) % seg
                    f.append((k + i, k + seg + i, k + seg + l, k + l))
        f.extend(
            [
                tuple(range(t, t + seg)),
                tuple(range(t + rows * seg, t + (rows + 1) * seg))[::-1],
            ]
        )
    return geometry(n, v, f, m, C, p, True)


def instance(o, n, C, p, rz, rx=0):
    q = o.copy()
    q.name = n
    q.parent = p
    C.objects.link(q)
    q.rotation_euler = (rx, 0, rz)
    return q


v, f, traces, pearls = pickle.load(open("tracery.dat", "rb"))
cap = geometry("Pierced silver · 140", v, f, silver, top, lid, False, True, 0.041)
# Spherical fronts and flat returns. Discontinuity at the sheared edges.
me = cap.data
me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
me.set_sharp_from_angle(angle=radians(32))
instance(cap, "Pierced silver · reverse", low, cup, pi + pi / 5, pi)
engrave = wires("Chasing · quills", traces, ink, top, lid)
grapes = balls(
    "Grape · granulation", [(c, r * 0.914, r * 0.452) for c, r in pearls], silver, top, lid
)
for o in (engrave, grapes):
    for k in range(1, 5):
        instance(o, o.name, top, lid, k * 2 * pi / 5)
    for k in range(5):
        instance(o, o.name, low, cup, k * 2 * pi / 5 + pi + pi / 5, pi)
for C, p, sgn in [(top, lid, 1), (low, cup, -1)]:
    band("Meeting rail", 22.065, 1.13 * sgn, 0.87, 2.12, 0.135, aged, C, p)
    for h in (0.26, 1.99):
        tor("Brightcut", 22.464, 0.056, bright, C, p, (0, 0, h * sgn), seg=200, h=8)
    tor("Oxide", 22.488, 0.026, ink, C, p, (0, 0, 1.79 * sgn), seg=200, h=6)
    for i in range(3):
        tor(
            "Boss",
            4.43 - i * 0.65,
            0.19,
            silver,
            C,
            p,
            (0, 0, sgn * (22.05 + 0.135 * i)),
            seg=92,
        )
    dots = [
        ((3.84 * cos(t), 3.84 * sin(t), sgn * 22.14), 0.227, 0.239)
        for t in np.arange(32) * pi / 16
    ]
    balls("Stippled coronet", dots, bright, C, p)
# true concentrics
for rad, width, p in [(19.84, 1.96, a), (16.67, 1.75, b)]:
    band("Articulated silver race", rad, 0, width, 1.32, 0.157, silver, hoop, p)
    for u in (-1, 1):
        for h in (-1, 1):
            tor(
                "Knife edge",
                rad + u * (width * 0.5 - 0.27),
                0.052,
                bright,
                hoop,
                p,
                (0, 0, 0.656 * h),
                seg=172,
                h=8,
            )
            tor(
                "Incised line",
                rad + u * (width * 0.5 - 0.413),
                0.029,
                ink,
                hoop,
                p,
                (0, 0, 0.644 * h),
                seg=172,
                h=6,
            )
# axes
for upper, lower, pos, axis, C in [
    (cup, a, 21.31, "X", low),
    (a, b, 18.20, "Y", hoop),
    (b, g, 14.92, "X", hoop),
]:
    for s in (-1, 1):

        def xyz(r):
            return (s * r, 0, 0) if axis == "X" else (0, s * r, 0)

        peg("Trunnion • " + axis, 0.425, 2.46, bright, C, upper, xyz(pos), axis)
        peg("Ferrule", 0.65, 0.39, aged, C, upper, xyz(pos + 0.13), axis)
        peg("Collar", 0.53, 0.31, lip, hoop, lower, xyz(pos - 0.25), axis)
        if C == low:
            peg("Exterior stud", 0.73, 0.525, silver, C, upper, xyz(22.46), axis, 0.23)
# clasp and hinge aligned along the seam
for x, L, p, c in [(-2.05, 1.25, lid, top), (0, 2.7, cup, low), (2.05, 1.25, lid, top)]:
    peg("Knuckle", 0.75, L, silver, c, p, (x, 22.45, 0), "X")
peg("Hinge rod", 0.329, 5.91, aged, low, cup, (0, 22.45, 0), "X")
for z, p, c in ((1.35, lid, top), (-1.35, cup, low)):
    peg("Latch boss", 1.09, 0.38, aged, c, p, (0, -22.60, z), "Y")
    peg("Rivet", 0.48, 0.86, bright, c, p, (0, -22.94, z), "Y", 0.16)
wires(
    "Swing catch",
    [
        (
            0.232,
            [
                (0, -23.18, 1.72),
                (-0.55, -23.25, 1.48),
                (-0.65, -23.23, 0.8),
                (0.51, -23.23, -0.72),
                (0.63, -23.23, -1.39),
                (0.31, -23.22, -1.94),
                (-0.275, -23.22, -1.92),
                (-0.59, -23.2, -1.64),
            ],
        )
    ],
    bright,
    top,
    lid,
    res=3,
)
# raised and planished golden cup; double-walled meridian
prof = (
    [(0.012, -12.75)]
    + [(13.73 * sin(t), -12.75 * cos(t)) for t in np.linspace(0.025, pi / 2, 52)]
    + [(13.78, 0.34), (13.67, 0.58), (13.42, 0.57), (13.24, 0.42)]
    + [(13.24 * sin(t), -12.26 * cos(t)) for t in np.linspace(pi / 2, 0.025, 52)]
    + [(0.012, -12.26)]
)
lathe("Hemispherical gold cup", prof, gold, bowl, g, seg=208)
tor("Rolled lip", 13.6, 0.388, lip, bowl, g, (0, 0, 0.24), seg=196, h=20)
for i in (1.07, 1.42, 2.01):
    tor(
        "Chased circle",
        13.73 * sqrt(1 - (i / 12.75) ** 2),
        0.073,
        lip if i != 1.42 else aged,
        bowl,
        g,
        (0, 0, -i),
        seg=168,
        h=8,
    )
# suspension
peg("Rosette", 1.97, 0.68, aged, top, lid, (0, 0, 22.58))
tor("Boss foot", 1.76, 0.161, bright, top, lid, (0, 0, 22.84))
tor("Bail", 1.448, 0.45, silver, top, lid, (0, 0, 23.96), "Y", 54)
for i in range(23):
    u = tor(
        "Interleaved oval",
        1.299,
        0.34,
        aged if i % 3 else silver,
        chain,
        link,
        (0, 0, 26.78 + i * 2.88),
        "X" if i % 2 == 0 else "Y",
        32,
        10,
    )
    if i % 2 == 0:
        u.scale.x = 1.45
    else:
        u.scale.y = 1.45
    u.rotation_euler.z += 0.22 * sin(i * 0.66)
wires(
    "Shepherd hook",
    [
        (
            0.45,
            [(0, 0, 91.2), (0, 0, 95.6)]
            + [
                (1.94 - 1.94 * cos(t), 0, 95.6 + 1.94 * sin(t))
                for t in np.linspace(0, pi * 1.28, 45)
            ],
        ),
        (
            0.195,
            [
                (0.578 * cos(t), 0.578 * sin(t), 92.25 + t * 0.065)
                for t in np.linspace(0, 14 * pi, 194)
            ],
        ),
    ],
    silver,
    chain,
    link,
    res=3,
)
# studio
world = B.data.worlds.new("Petrol | museum")
S.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.082, 0.11, 0.152, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.39


def point(o, tar):
    o.rotation_euler = (Vector(tar) - o.location).to_track_quat("-Z", "Y").to_euler()


def soft(n, loc, tar, w, h, power, col):
    l = B.data.lights.new(n, "AREA")
    l.shape = "RECTANGLE"
    l.size = w
    l.size_y = h
    l.energy = power
    l.color = col
    o = obj(n, l, studio, None, loc)
    point(o, tar)
    return o


soft("Silk", (-46, -32, 60), (0, 0, 0), 31, 58, 59000, (1, 0.837, 0.64))
soft("Icicle", (40, -14, 25), (0, 0, 0), 13, 79, 36000, (0.63, 0.804, 1))
soft("Edge", (-39, 20, 3), (0, 0, 0), 9, 55, 39000, (0.55, 0.8, 1))
soft("Sunset", (20, 32, 28), (0, 0, 0), 27, 39, 62000, (1, 0.525, 0.205))
soft("Flag", (-4, -46, -19), (0, 0, 0), 50, 7, 8400, (1, 0.68, 0.395))
soft("Top line", (3, 4, 60), (0, 0, 0), 52, 6, 32500, (1, 0.865, 0.669))


def camera(n, loc, target, focus=20, f=83, stop=0.23):
    d = B.data.cameras.new(n)
    d.lens = f
    d.clip_end = 1500
    d.dof.use_dof = True
    d.dof.aperture_fstop = stop
    d.dof.aperture_blades = 9
    o = obj(n, d, studio, None, loc)
    point(o, target)
    d.dof.focus_distance = (o.location - Vector(target)).length - focus
    return o


cam = camera("01 • Jade", (0, -217, 47), (0, 0, 2), 16, 84, 0.18)
S.camera = cam
body.rotation_euler = (0.057, 0.17, 0.271)


def stage():
    # gradient backdrop, unaffected by lighting
    me = geometry(
        "Velvet",
        [(-540, 98, -480), (540, 98, -480), (540, 98, 480), (-540, 98, 480)],
        [(0, 1, 2, 3)],
        ink,
        studio,
        None,
    )
    m = B.data.materials.new("Azul")
    me.data.materials[0] = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    def node(typ, x):
        o = nt.nodes.new(typ)
        o.location = (x, 0)
        return o

    co = node("ShaderNodeTexCoord", -800)
    dist = node("ShaderNodeVectorMath", -600)
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (-43, 98, 5)
    div = node("ShaderNodeMath", -380)
    div.operation = "DIVIDE"
    div.inputs[1].default_value = 137
    ramp = node("ShaderNodeValToRGB", -160)
    r = ramp.color_ramp
    r.elements[0].color = (0.029, 0.081, 0.093, 1)
    r.elements[1].color = (0.002, 0.003, 0.007, 1)
    r.elements.new(0.59).color = (0.006, 0.014, 0.019, 1)
    em = node("ShaderNodeEmission", 155)
    out = node("ShaderNodeOutputMaterial", 380)
    for a1, c1, a2, c2 in [
        (co, "Object", dist, 0),
        (dist, "Value", div, 0),
        (div, 0, ramp, 0),
        (ramp, 0, em, 0),
        (em, 0, out, 0),
    ]:
        nt.links.new(a1.outputs[c1], a2.inputs[c2])


stage()
if os.path.isfile("extras.py"):
    exec(open("extras.py").read())
B.context.view_layer.update()
print("STATS", S.statistics(B.context.view_layer), flush=True)
S.render.filepath = "//still.png"
for screen in B.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_distance = 108
            space.region_3d.view_rotation = Euler((1.22, 0, 0.16)).to_quaternion()
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.shading.light = "STUDIO"
            space.shading.show_cavity = True
            space.shading.cavity_type = "WORLD"
B.context.preferences.filepaths.save_version = 0
B.ops.wm.save_as_mainfile(filepath=os.path.join(P, "stage.blend"))
