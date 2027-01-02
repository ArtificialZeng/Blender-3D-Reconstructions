import bpy as B, numpy as np, gzip, struct, json, os

S = B.context.scene
S.frame_set(137)
D = B.context.evaluated_depsgraph_get()
out = []
buf = bytearray()
nt = 0
for ob in B.data.objects:
    if ob.type not in ["CURVE", "MESH"] or ob.users_collection[0].name[:2] not in [
        "02",
        "03",
        "04",
        "05",
        "06",
    ]:
        continue
    ev = ob.evaluated_get(D)
    mesh = ev.to_mesh()
    mesh.calc_loop_triangles()
    verts = np.empty((len(mesh.vertices), 3), dtype="f")
    mesh.vertices.foreach_get("co", verts.ravel())
    matrix = np.asarray(ob.matrix_local)
    verts = verts @ matrix[:3, :3].T + matrix[:3, 3]
    normals = np.empty((len(mesh.corner_normals), 3), dtype="f")
    mesh.corner_normals.foreach_get("vector", normals.ravel())
    normals = normals @ np.linalg.inv(matrix[:3, :3])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 0.00001)
    vi = np.empty(len(mesh.loops), dtype="i")
    mesh.loops.foreach_get("vertex_index", vi)
    pts = np.concatenate([np.rint(verts[vi] * 300), np.rint(normals * 2047)], axis=1).astype(
        "<i2"
    )
    pts, indices = np.unique(pts, axis=0, return_inverse=True)
    tris = np.empty((len(mesh.loop_triangles), 3), dtype="i")
    mesh.loop_triangles.foreach_get("loops", tris.ravel())
    ids = indices.flatten()[tris].astype("<u4")
    start = len(buf)
    buf.extend(pts.tobytes())
    buf.extend(ids.tobytes())
    rail = ob.name.startswith(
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
    out.append(
        [int(ob.parent.name[:2]), ob.data.materials[0].name, rail, start, len(pts), ids.size]
    )
    nt += len(ids)
    ev.to_mesh_clear()
with gzip.open("viewer/shape.gz", "wb", compresslevel=6) as f:
    f.write(buf)
json.dump(out, open("viewer/meta.json", "w"))
print(
    "Web triangles", nt // 3, "Objects", len(out), "Packed", os.stat("viewer/shape.gz").st_size
)
