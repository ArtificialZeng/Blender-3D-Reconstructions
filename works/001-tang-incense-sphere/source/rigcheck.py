import bpy as B, numpy as np, json, math, os

S = B.context.scene
data = json.load(open("series.json"))
gold = B.data.objects["05 • GOLD | X"]
control = B.data.objects["07 • LOCKED"]
tally = []
for f in range(289, 577):
    S.frame_set(f)
    row = (
        data["3.6"][min(3000, max(0, (f - 301) * 25))]
        if f < 433
        else data["0.24"][max(0, round((f - 445) * 25 / 15))]
    )
    for ob, key in [(gold, "d"), (control, "lock")]:
        z = ob.matrix_world.to_3x3().col[2]
        degree = math.degrees(math.atan2(math.hypot(z.x, z.y), z.z))
        tally.append(abs(degree - row[key]))
print("Sampled transforms", len(tally), "max delta deg", max(tally))
print("Missing external resources", B.utils.blend_paths(absolute=True, packed=False))
assert max(tally) < 0.0001
