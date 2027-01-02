data = json.load(open("series.json"))


def animate(o, attr, val, frame):
    setattr(o, attr, val)
    o.keyframe_insert(data_path=attr, frame=frame)


def pose(f, loc, tar, focus, stop=0.155, shift=0, optics=84):
    cam.location = loc
    point(cam, tar)
    for attr in ["location", "rotation_euler"]:
        cam.keyframe_insert(data_path=attr, frame=f)
    for attr, value in [("lens", optics), ("shift_x", shift)]:
        animate(cam.data, attr, value, f)
    animate(cam.data.dof, "focus_distance", (Vector(loc) - Vector(tar)).length - focus, f)
    animate(cam.data.dof, "aperture_fstop", stop, f)


def motion(f, rot, sep=0, trans=0, angles=(0, 0, 0)):
    animate(body, "rotation_euler", rot, f)
    for p, t in [(lid, 1), (cup, -1)]:
        animate(p, "location", (-0.65 * sep * t, 0, sep * t), f)
        animate(p, "rotation_euler", (0, -0.006 * sep * t, 0.007 * sep * t), f)
    for i, p in enumerate([a, b, g]):
        xyz = [0, 0, 0]
        xyz[i % 2] = angles[i]
        animate(p, "rotation_euler", xyz, f)


for f, n in [
    (1, "I   |   雕银"),
    (97, "II   |   香囊"),
    (193, "III   |   分解"),
    (289, "IV   |   缓翻"),
    (433, "V   |   急翻 × 1/15"),
    (577, "VI   |   余摆"),
    (673, "VII   |   复合"),
]:
    S.timeline_markers.new(n, frame=f)
# macro & portrait
pose(1, (-13, -73, 26), (0, -16, 11), 2.65, 0.115, -0.055, 88)
pose(96, (7, -95, 33), (0, -15, 10), 4, 0.115, 0.01, 86)
motion(1, (0.025, -0.11, -0.29))
motion(96, (0.055, 0.09, 0.086))
pose(97, (6, -204, 46), (0, 0, 1.5), 17, 0.157, -0.158)
pose(192, (-9, -244, 32), (0, 0, 2.0), 16, 0.172, -0.134)
motion(97, (0.055, 0.105, 0.121))
motion(192, (0.025, 0.024, 0.47))
pose(193, (-21, -260, 112), (0, 0, 0.5), 10, 0.35, -0.086)
pose(232, (0, -348, 153), (0, 0, 0.5), 6, 0.451, -0.08)
pose(248, (4, -348, 153), (0, 0, 0.5), 6, 0.451, -0.08)
pose(288, (15, -169, 118), (0, 0, -1), 7, 0.39, 0)
motion(193, (0.025, 0.024, 0.47))
motion(228, (0, 0, 0.24), 20, 0, (0.35, -0.35, -0.30))
motion(246, (0, 0, 0.18), 20, 0, (0.35, -0.35, -0.30))
motion(288, (0, 0, 0), 84, 0, (0, 0, 0))
# comparison rig. Duplicate child objects use linked geometry.
twin = group("07   Locked control   |   锁定对照")
double = joint("07 • LOCKED")


def switch(o, f, on):
    for k in ("hide_render", "hide_viewport"):
        animate(o, k, not on, f)


show = [(1, False), (289, True), (577, False)]
for ob in list(B.data.objects):
    if ob.type not in {"MESH", "CURVE"} or studio in ob.users_collection:
        continue
    isrim = ob.name.startswith(
        (
            "Meeting",
            "Brightcut",
            "Oxide",
            "Knuckle",
            "Hinge",
            "Exterior",
            "Latch",
            "Rivet",
            "Swing",
            "Trunnion",
        )
    )
    if ob.users_collection[0] in (top, low, chain) and not isrim:
        for f, on in show:
            switch(ob, f, not on)
        continue
    v = ob.copy()
    v.parent = double
    twin.objects.link(v)
    for f, on in show:
        switch(v, f, on)
# cuts
for f in [289, 576]:
    pose(f, (0, -279, 90), (0, 0, -0.9), 5, 0.62, 0, 86)
animate(body, "location", (0, 0, 0), 288)
animate(body, "location", (-28.2, 0, 0), 289)
animate(body, "location", (-28.2, 0, 0), 576)
animate(body, "location", (0, 0, 0), 577)
double.location = (28.2, 0, 0)
for f in range(289, 577):
    D, k, fac = ("3.6", 289, 1) if f < 433 else ("0.24", 433, 15)
    rows = data[D]
    s = rows[max(0, min(round((f - k - 12) * 25 / fac), len(rows) - 1))]
    r = (s["C"], s["B"], s["yaw"])
    motion(f, r, 0, 0, (s["x"], s["y"], s["z"]))
    animate(double, "rotation_euler", r, f)
# fast detailed view
for ob in [o for C in (top, low, chain) for o in C.objects if not o.animation_data]:
    switch(ob, 576, True)
    switch(ob, 577, False)
    switch(ob, 673, True)
for ob in [o for C in (top, low, chain) for o in C.objects if o.animation_data]:
    switch(ob, 577, False)
    switch(ob, 673, True)
for f in range(577, 673):
    s = data["0.24"][115 + 8 * (f - 577)]
    motion(f, (s["C"], s["B"], s["yaw"]), 0, 0, (s["x"], s["y"], s["z"]))
pose(577, (-18, -166, 87), (0, 0, -3), 5, 0.39, -0.167, 80)
pose(672, (18, -180, 67), (0, 0, -3), 5, 0.39, -0.167, 80)
pose(673, (8, -236, 81), (0, 0, 1), 12, 0.3, -0.14)
pose(717, (5, -235, 56), (0, 0, 2), 16, 0.18, -0.14)
pose(768, (0, -232, 42), (0, 0, 2), 16, 0.177, -0.14)
motion(673, (0, 0, 0.21), 55)
motion(715, (0.06, -0.1, 0.25))
motion(768, (0.045, -0.173, 0.42))
for ob in [cam, cam.data, body, lid, cup, a, b, g, double]:
    if ob.animation_data:
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
                if k.co.x in (193, 228, 246, 288, 673, 715, 768) and ob != double:
                    k.interpolation = "BEZIER"
                    k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
for f in (1, 97, 193, 289, 433, 577, 673):
    S.timeline_markers.new(" ", frame=f).camera = cam
S.frame_set(137)
