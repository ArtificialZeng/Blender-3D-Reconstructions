"""Draw and pierce a five-repeat, domed silver sheet. All dimensions in mm."""

import numpy as np, shapely as sh, triangle as tr, pickle
from shapely.geometry import Polygon, Point, LineString
from shapely.affinity import rotate
from shapely.geometry.polygon import orient
from math import pi, cos, sin
from PIL import Image, ImageDraw

R = 22.5
W = 2 * pi * R / 5
H = pi * R * 0.5
blanks = []
grooves = []
beads = []


def path(*co, n=15):
    p = np.array(co).reshape(-1, 2)
    assert len(p) % 3 == 1
    t = np.linspace(0, 1, n + 1)[:, None]
    return np.vstack(
        [p[:1]]
        + [
            (
                (1 - t) ** 3 * a
                + 3 * (1 - t) ** 2 * t * b
                + 3 * t * t * (1 - t) * c
                + t**3 * d
            )[1:]
            for a, b, c, d in (p[i : i + 4] for i in range(0, len(p) - 1, 3))
        ]
    )


def polar(pts, sign=1):
    x, y = np.array(pts).T
    a = x / R * sign
    return np.c_[np.sin(a) * (H - y), -np.cos(a) * (H - y)]


def cut(p, s=1, r=0.051):
    grooves.append((r, polar(p, s)))


def fill(p, s=1):
    blanks.append(Polygon(polar(p, s)).buffer(0))


def branch(p, s=1, r=0.215):
    blanks.append(LineString(polar(p, s)).buffer(r, quad_segs=5))


def gem(x, y, r, s=1):
    a = polar([(x, y)], s)[0]
    beads.append((a, r))
    blanks.append(Point(a).buffer(r * 1.10, quad_segs=7))


def leaf(x, y, X, Y, w, s=1, bend=0, detail=1):
    u, v = X - x, Y - y
    t = np.linspace(0, 1, 21)[:, None]
    k = np.sin(t * pi)
    n = np.array([-v, u]) / (u * u + v * v) ** 0.5
    spine = np.array([x, y]) + t * np.array([u, v]) + n * k * bend
    left = spine + n * w * k**0.84
    right = spine - n * w * k**0.84
    fill(np.vstack((left, right[::-1])), s)
    if detail:
        cut(spine[2:18], s)
    if detail == 2:
        for i in (5, 8, 11):
            for leafedge in (left, right):
                cut([spine[i], leafedge[i + 3] * 0.74 + spine[i + 3] * 0.26], s, 0.035)


def curl(x, y, r, a, s=1, m=1, times=1.18, th=0.19):
    t = np.linspace(0, 1, 64)
    ang = a + t * pi * 2 * m * times
    rad = r * (1 - 0.87 * t)
    p = np.c_[x + np.cos(ang) * rad, y + np.sin(ang) * rad]
    branch(p, s, th)
    gem(*p[-1], th * 1.6, s)
    return p[0]


# bottom rosette and first vine
for s in (-1, 1):
    branch(path(0, 1.7, 0.1, 4.8, 6.2, 3.1, 6, 7, 5.8, 9.8, 2, 10.1, 1.3, 12), s)
    leaf(0, 2.35, 4, 4.5, 0.68, s, -0.45)
    leaf(0, 4.4, 5.25, 7.9, 1.07, s, 0.5, 2)
    leaf(0, 4.65, 3, 9, 0.94, s, 0.54)
    branch(path(6, 7, 6.5, 4, 10.5, 5, 10.4, 1.95), s)
    leaf(10.4, 2.25, 7.2, 4, 0.78, s, -0.18)
    leaf(10.4, 2.25, 13.55, 4.75, 0.81, s, 0.3)
    leaf(10.4, 2.5, 10.05, 5.6, 0.76, s, -0.14)
    curl(7.65, 6.94, 1.73, pi, s, 1)
    branch(
        path(6.1, 6.1, 6, 10.4, 11.6, 8.8, 12.7, 12.2, 13.4, 14, 12.9, 16.1, 14.3, 17.2),
        s,
        0.24,
    )
    curl(11.0, 8.0, 1.96, pi * 0.45, s, -1)
    branch(
        path(0, 10.95, 4, 7.0, 8.7, 11.6, 11.15, 14.23, 13.5, 16.7, 13.38, 20.8, 10.8, 22.0),
        s,
        0.18,
    )
    leaf(0.1, 11.4, 5.94, 9.8, 0.48, s, -0.42)
    # wings
    fill(
        path(
            0.43,
            11.4,
            4.8,
            10.55,
            5.53,
            12.06,
            11.2,
            11.9,
            10.85,
            13.32,
            9.2,
            14.92,
            7.1,
            15.1,
            5.6,
            15.46,
            4.4,
            15.6,
            3.44,
            14.5,
            2,
            14.12,
            0.58,
            13.85,
            0.43,
            11.4,
        ),
        s,
    )
    cut(path(0.96, 11.85, 3.28, 11.93, 4.56, 13.9, 7.11, 14.72), s, 0.074)
    cut(path(1.18, 12.15, 2.75, 12.72, 3.87, 13.96, 5, 14.4), s, 0.048)
    for i in range(7):
        a = 1.55 + i * 1.22
        b = 11.55 + 0.098 * i
        cut(
            path(
                a,
                b,
                a + 0.4,
                b + 0.25,
                a + 0.68 + i * 0.15,
                b + 0.57,
                a + 1.38 + 0.82 * sin(pi * i / 6),
                b + 0.75 + 1.24 * sin(pi * i / 6),
            ),
            s,
            0.064,
        )
    for i in range(4):
        cut([(2.7 + i * 0.68, 13.58 + 0.26 * i), (2.98 + i * 0.68, 13.88 + 0.26 * i)], s)
    # tall twin trefoil vines
    branch(path(1, 13, 4.7, 14.35, 8.3, 17, 8, 20.8, 7.65, 25, 1.3, 23.8, 0, 27), s, 0.23)
    curl(5.2, 18.22, 2.82, 0, s, -1, 1.18, 0.18)
    curl(10.73, 18.98, 2.66, pi, s, 1, 1.26, 0.185)
    branch(path(6.86, 22.6, 10.3, 20.5, 12.36, 23.6, 14.4, 21.64), s)
    leaf(0, 19.8, 5.9, 22.85, 1.08, s, 0.48, 2)
    leaf(0, 20.1, 3.59, 24.66, 1.28, s, 0.32)
    leaf(0.1, 19.7, 5.4, 20.52, 0.64, s, 0.28)
    leaf(14.137, 20, 10.22, 23.24, 0.82, s, -0.35)
    branch(
        path(0, 25.6, 3.6, 23.35, 11.3, 24.47, 12.88, 27.3, 13.79, 29.8, 6.21, 30.5, 0, 31.1),
        s,
        0.20,
    )
    curl(6.54, 26.64, 2.05, -pi * 0.5, s, -1, 1.16, 0.153)
    leaf(0, 31.85, 7.48, 28.38, 1.15, s, 0, 1)
leaf(0, 4.6, 0, 10.6, 1.51, 1, 0, 2)
gem(0, 4.6, 0.59)
# bird with swept head, engraved breast and beak
fill(
    path(
        -1,
        11.1,
        -2,
        11.65,
        -2.4,
        13.14,
        -1.6,
        14.0,
        -1.24,
        14.64,
        -1.34,
        15.89,
        0.67,
        16.24,
        1.96,
        16.46,
        2.38,
        15.98,
        2.55,
        15.69,
        3,
        15.72,
        3.98,
        15.42,
        4.38,
        14.9,
        3.1,
        15.07,
        2.24,
        14.95,
        1.48,
        14.62,
        0.69,
        13.68,
        2.79,
        12.71,
        1.83,
        11.79,
        1.41,
        11.16,
        0.2,
        10.56,
        -1,
        11.1,
    )
)
gem(1.23, 15.47, 0.24)
cut(path(-1.36, 13.97, -0.5, 15.08, 0.61, 14.55, 2.5, 15.28), 1, 0.072)
cut(path(-1.42, 14.21, -0.43, 15.29, 0.25, 14.78, 0.74, 15.24))
for i in range(3):
    for j in range(4 - i):
        x = -1.25 + 0.66 * j + i * 0.29
        y = 12.87 - i * 0.58
        cut([(x, y + 0.23), (x + 0.18, y - 0.08)], 1, 0.069)
leaf(0, 19.85, 0, 26.08, 1.38, 1, 0, 2)
leaf(0, 31.7, 0, 25.7, 1.87, 1, 0.2)
branch(path(0, 26, 0, 23, 0.15, 20, 0, 19.68, -0.09, 18.18, -2.92, 17.65, -0.43, 15.7))
# grape clusters hanging between birds
for row in range(4):
    for j in range(4 - row):
        x = W / 2 + (j - (3 - row) * 0.5) * 1.42
        y = 10.77 - 1.24 * row + 0.19 * sin(j + row)
        gem(x, y, 0.795)
branch(path(W / 2, 10.55, W / 2 - 0.58, 14.6, W / 2 + 1, 17, W / 2, 20.35))
leaf(W / 2, 11.62, W / 2 - 3.5, 15.9, 0.81, 1, -0.62, 2)
leaf(W / 2, 11.62, W / 2 + 3.5, 15.9, 0.81, 1, 0.62, 2)
leaf(W / 2, 12.85, W / 2, 17.78, 1.12, 1, 0, 2)
leaf(W / 2, 19.55, W / 2, 25.45, 1.93, 1, -0.43, 2)
# fuse
sector = sh.union_all(blanks)
outer = Point(0, 0).buffer(H - 1.92, quad_segs=150)
plate = sh.union_all(
    [rotate(sector, k * 72, origin=(0, 0)) for k in range(5)]
    + [outer.difference(outer.buffer(-0.49)), Point(0, 0).buffer(4.70)]
).intersection(outer)
plate = plate.buffer(0.092, quad_segs=3).buffer(-0.092, quad_segs=3).simplify(0.026)
items = sorted(sh.get_parts(plate), key=lambda x: -x.area)
print(
    len(items),
    [(round(i.area, 3), round(i.centroid.x, 1), round(i.centroid.y, 1)) for i in items[:11]],
)
sheet = items[0]
sheet = orient(
    Polygon(sheet.exterior, [p for p in sheet.interiors if Polygon(p).area > 0.138]), sign=1
)
print("Piercings", len(sheet.interiors), "area", round(sheet.area))
im = Image.new("RGB", (1600, 1600), "#171821")
d = ImageDraw.Draw(im)
for i, c in enumerate([sheet.exterior] + list(sheet.interiors)):
    d.polygon(
        [tuple(x) for x in np.array(c.coords) * 23.6 + 800],
        fill=("#e0c3a6" if i == 0 else "#171821"),
    )
for r, p in grooves:
    d.line([tuple(x) for x in p * 23.6 + 800], fill="#664633", width=round(r * 46))
im.resize((870, 870)).save("plan.png")
verts = []
edges = []
holes = []
for i, c in enumerate([sheet.exterior] + list(sheet.interiors)):
    pts = np.array(c.coords[:-1])
    v = len(verts)
    n = len(pts)
    edges.extend((v + j, v + (j + 1) % n) for j in range(n))
    verts.extend(pts)
    if i:
        holes.append(Polygon(c).representative_point().coords[0])
result = tr.triangulate(dict(vertices=verts, segments=edges, holes=holes), "pa0.32Q")


def mapxyz(p, r):
    x, y = p.T
    t = np.hypot(x, y) / R
    f = np.sinc(t / pi) * r / R
    return np.c_[x * f, y * f, r * np.cos(t)]


vs = result["vertices"]
fs = result["triangles"].astype(int)
n = len(vs)
top = mapxyz(vs, 22.47)
bot = mapxyz(vs, 21.95)
sides = []
for i, j in result["segments"].astype(int):
    sides.append([i, i + n, j + n, j])
# all orientations corrected in blender
pickle.dump(
    (
        np.vstack((top, bot)).tolist(),
        fs.tolist() + (fs[:, ::-1] + n).tolist() + sides,
        [(r, mapxyz(p, 22.46).tolist()) for r, p in grooves],
        [(mapxyz(a[None, :], 22.44)[0].tolist(), r) for a, r in beads],
    ),
    open("tracery.dat", "wb"),
    protocol=4,
)
print(len(top), len(sides))
