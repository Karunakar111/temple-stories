"""Tirumala fly-over v2 for the hundi episode: starts at the Govindaraja temple gopuram in Tirupati town (R02),
the Alipiri footpath gopuram (R04b) at the foot, then the climb to Tirumala. From v1: seven hills on a serpent ridge, the temple (east gopuram, golden
vimana, flag post), Swami Pushkarini to its north, a few houses for scale, pilgrims' route from Alipiri.
Illustrative terrain, not real elevation. Lighting is baked into vertex colours (warm sun, cool shade) and
rendered with Workbench FLAT so the palette is ours, not a renderer's. Route and labels: projected to 2D
(route2d.json) and drawn in PIL. Usage: python3 tirumala_v1.py [first] [last]"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

F0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1
F1 = int(sys.argv[2]) if len(sys.argv) > 2 else 240
NF = 240
ROOT = Path(os.environ.get("W3D_ROOT", "/home/claude/temple-stories/episodes/ep-tirumala-hundi/world3d"))
ENGINE = os.environ.get("W3D_ENGINE", "WORKBENCH")   # WORKBENCH (default) or EEVEE
OUT = ROOT / "frames"
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, NF, 30
sc.render.resolution_x, sc.render.resolution_y = 810, 1440          # upscaled to 1080x1920 in the composite
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.compression = 60
rng = np.random.default_rng(23)

SUN = Vector((0.45, -0.55, 0.70)).normalized()                      # low morning sun from the south-east
WARM, SHADE = np.array([1.00, 0.88, 0.70]), np.array([0.52, 0.56, 0.74])


def lit(base, normal):
    k = max(0.0, normal.dot(SUN))
    c = np.clip(np.array(base) * (SHADE * (1 - k) + WARM * k) * 1.05, 0, 1)
    return c ** 2.2                                                  # colours are given in sRGB; Blender wants linear


# ---------- terrain ----------
N, SX, SY = 240, 110.0, 200.0
X, Y = np.meshgrid(np.linspace(-SX / 2, SX / 2, N), np.linspace(-SY / 2, SY / 2, N))
Z = np.zeros_like(X)
TX, TY = 0.0, 34.0
ridge = [(-30, 6), (-24, 22), (-14, 36), (-2, 48), (14, 46), (26, 34), (30, 16)]   # seven hills, a serpent's arc
for i, (px, py) in enumerate(ridge):
    Z += (17.0 + 3.0 * math.sin(i * 2.3)) * np.exp(-(((X - px) / 8.5) ** 2 + ((Y - py) / 8.5) ** 2))
Z += 7.0 * np.exp(-(((X - TX) / 26.0) ** 2 + ((Y - TY) / 22.0) ** 2))
for k in range(4):
    f = 0.06 * (2 ** k)
    Z += (1.0 / (k + 1)) * np.sin(X * f + rng.uniform(0, 6)) * np.cos(Y * f * 1.3 + rng.uniform(0, 6))
Z *= np.clip((Y + 36) / 30.0, 0, 1) ** 1.3
Z += 0.0 * Y
d = np.hypot(X - TX, Y - TY)
plateau = float(np.percentile(Z[d < 7], 85))
wgt = np.clip(1 - (d - 9.0) / 9.0, 0, 1)
wgt = wgt * wgt * (3 - 2 * wgt)
Z = Z * (1 - wgt) + plateau * wgt


def H(x, y):
    i = float(np.clip((y + SY / 2) / SY * (N - 1), 0, N - 1.001))
    j = float(np.clip((x + SX / 2) / SX * (N - 1), 0, N - 1.001))
    i0, j0, a, b = int(i), int(j), i - int(i), j - int(j)
    return float(Z[i0, j0] * (1 - a) * (1 - b) + Z[i0, j0 + 1] * (1 - a) * b + Z[i0 + 1, j0] * a * (1 - b) + Z[i0 + 1, j0 + 1] * a * b)


def mesh(name, verts, faces, colour_of_face, link=True):
    """Flat-coloured mesh: one colour per face corner, computed by colour_of_face(face_index, normal)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    a = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        c = colour_of_face(p.index, p.normal)
        for li in p.loop_indices:
            a.data[li].color = (*c, 1.0)
    o = bpy.data.objects.new(name, me)
    if link:
        sc.collection.objects.link(o)
    return o


zmax = float(Z.max())
G_LOW, G_MID, G_HIGH = np.array([0.40, 0.62, 0.22]), np.array([0.62, 0.66, 0.28]), np.array([0.80, 0.62, 0.38])
verts = [(X[r, c], Y[r, c], Z[r, c]) for r in range(N) for c in range(N)]
faces = [(r * N + c, r * N + c + 1, (r + 1) * N + c + 1, (r + 1) * N + c) for r in range(N - 1) for c in range(N - 1)]


def terrain_colour(i, n):
    r, c = divmod(i, N - 1)
    t = max(0.0, Z[r, c]) / zmax
    base = G_LOW + (G_MID - G_LOW) * min(1, t * 2) if t < 0.5 else G_MID + (G_HIGH - G_MID) * (t - 0.5) * 2
    town = float(np.clip((-38 - Y[r, c]) / 8.0, 0, 1))                             # Tirupati town ground: dusty ochre
    base = base * (1 - town) + np.array([0.80, 0.72, 0.56]) * town
    return lit(base, n)


mesh("terrain", verts, faces, terrain_colour)


def box_geo(loc, size):
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    x, y, z = loc
    v = [(x + sx * hx, y + sy * hy, z + sz * hz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return v, f


def box(loc, size, rgb):
    v, f = box_geo(loc, size)
    return mesh("b", v, f, lambda i, n: lit(rgb, n))


def frustum(loc, s0, s1, h, rgb, ratio=1.0):
    x, y, z = loc
    v = [(x + sx * s0 / 2, y + sy * s0 * ratio / 2, z) for sy in (-1, 1) for sx in (-1, 1)]
    v += [(x + sx * s1 / 2, y + sy * s1 * ratio / 2, z + h) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return mesh("f", v, f, lambda i, n: lit(rgb, n))


def dome(loc, r, rgb, rings=6, segs=12):
    x, y, z = loc
    v, f = [], []
    for i in range(rings + 1):
        a = (math.pi / 2) * i / rings
        for j in range(segs):
            b = 2 * math.pi * j / segs
            v.append((x + r * math.cos(a) * math.cos(b), y + r * math.cos(a) * math.sin(b), z + r * math.sin(a)))
    for i in range(rings):
        for j in range(segs):
            a0, a1 = i * segs + j, i * segs + (j + 1) % segs
            f.append((a0, a1, a1 + segs, a0 + segs))
    return mesh("d", v, f, lambda i, n: lit(rgb, n))


# ---------- trees ----------
seg = 7
cone_v = [(0, 0, 1.8)] + [(0.6 * math.cos(2 * math.pi * k / seg), 0.6 * math.sin(2 * math.pi * k / seg), 0.2) for k in range(seg)]
cone_f = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
tree = mesh("tree", cone_v, cone_f, lambda i, n: lit((0.20, 0.50, 0.20), n), link=False)
placed = 0
while placed < 650:
    x, y = rng.uniform(-SX / 2 + 2, SX / 2 - 2), rng.uniform(-30, SY / 2 - 2)
    if math.hypot(x - TX, y - TY) < 15 or H(x, y) < 0.8:
        continue
    o = bpy.data.objects.new("t", tree.data)
    s = rng.uniform(0.8, 1.4)
    o.location, o.scale = (x, y, H(x, y) - 0.1), (s, s, s * rng.uniform(0.9, 1.5))
    sc.collection.objects.link(o)
    placed += 1

# ---------- the temple, Swami Pushkarini and the town on the plateau ----------
TZ = plateau
CREAM, TERRA, GOLD, WALL, STONE = (0.96, 0.90, 0.78), (0.86, 0.58, 0.40), (1.0, 0.74, 0.22), (0.92, 0.84, 0.70), (0.82, 0.76, 0.64)
box((TX, TY, TZ + 0.15), (12.0, 9.0, 0.3), STONE)                                   # temple court
for sx, sy, lx, ly in ((0, 4.3, 11.4, 0.4), (0, -4.3, 11.4, 0.4), (5.7, 0, 0.4, 8.6), (-5.7, 0, 0.4, 8.6)):
    box((TX + sx, TY + sy, TZ + 0.85), (lx, ly, 1.1), WALL)                        # prakaram walls
gx = TX + 5.7                                                                       # east gopuram (faces east, +x)
z = TZ + 0.3
for k in range(7):
    s0 = 2.8 * (0.88 ** k)
    frustum((gx, TY, z), s0, s0 * 0.9, 0.52, CREAM, ratio=1.7)
    box((gx, TY, z + 0.52), (s0 * 0.92, s0 * 1.7 * 0.92, 0.06), TERRA)
    z += 0.58
box((gx, TY, z + 0.18), (0.7, 2.6, 0.36), TERRA)                                     # barrel top
for oy in (-0.9, 0, 0.9):
    box((gx, TY + oy, z + 0.5), (0.18, 0.18, 0.3), GOLD)                             # kalasams
vx, vy = TX - 1.4, TY                                                               # Ananda Nilayam vimana, gold
z = TZ + 0.3
box((vx, vy, z + 0.5), (2.4, 2.4, 1.0), GOLD)
z += 1.0
for k in range(3):
    s0 = 2.6 * (0.78 ** k)
    frustum((vx, vy, z), s0, s0 * 0.85, 0.45, GOLD)
    z += 0.45
dome((vx, vy, z), 0.75, GOLD)
box((vx, vy, z + 0.95), (0.16, 0.16, 0.5), GOLD)
box((TX + 3.4, TY, TZ + 1.6), (0.12, 0.12, 2.6), GOLD)                              # dhwajasthambham
px_, py_ = TX - 1.0, TY + 9.0                                                       # Swami Pushkarini, north
box((px_, py_, TZ + 0.05), (8.0, 6.0, 0.1), STONE)
box((px_, py_, TZ + 0.08), (6.6, 4.6, 0.1), (0.36, 0.62, 0.78))
box((px_, py_, TZ + 0.5), (0.8, 0.8, 0.9), CREAM)                                   # small mandapam in the tank
for i in range(26):                                                                 # houses around the plateau
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(10.5, 15.0)
    hx, hy = TX + r * math.cos(a), TY + r * math.sin(a) * 0.9
    if (hy > TY + 5 and abs(hx - px_) < 5) or (hx > TX and hy < TY):
        continue
    hz = H(hx, hy)
    w_, d_, h_ = rng.uniform(0.9, 1.6), rng.uniform(0.9, 1.6), rng.uniform(0.7, 1.4)
    box((hx, hy, hz + h_ / 2), (w_, d_, h_), (0.98, 0.95, 0.88))
    box((hx, hy, hz + h_ + 0.08), (w_ * 1.05, d_ * 1.05, 0.16), [(0.80, 0.30, 0.22), (0.24, 0.52, 0.42), (0.30, 0.42, 0.72)][i % 3])

# ---------- route from Alipiri (south) up to the temple ----------
ALIPIRI = (6.0, -48.0)
route = []
for i in range(40):                                                                  # through town, Govindaraja gate to Alipiri
    t = i / 39
    x = 21.0 + (ALIPIRI[0] - 21.0) * t
    y = -74.0 + (ALIPIRI[1] - 1.6 + 74.0) * t
    route.append(Vector((x, y, H(x, y) + 0.3)))
for i in range(1, 121):
    t = i / 120
    x = ALIPIRI[0] + (TX + 7.5 - ALIPIRI[0]) * t + 7.0 * math.sin(t * math.pi * 3.5) * (1 - t) ** 0.7
    y = ALIPIRI[1] + (TY - 1.0 - ALIPIRI[1]) * t
    route.append(Vector((x, y, H(x, y) + 0.3)))
gz = H(*ALIPIRI)
box((ALIPIRI[0], ALIPIRI[1], gz + 0.6), (2.6, 1.6, 1.2), CREAM)                       # Alipiri footpath gopuram (R04b)
z = gz + 1.2
for k in range(5):
    s0 = 2.4 * (0.86 ** k)
    frustum((ALIPIRI[0], ALIPIRI[1], z), s0, s0 * 0.9, 0.42, CREAM, ratio=0.62)
    z += 0.46
box((ALIPIRI[0], ALIPIRI[1], z + 0.12), (1.5, 0.45, 0.24), TERRA)
for k in range(6):                                                                   # pillared footpath corridor
    box((ALIPIRI[0] - 1.1, ALIPIRI[1] + 1.4 + k * 1.2, gz + 0.5), (0.25, 0.25, 1.0), WALL)
    box((ALIPIRI[0] + 1.1, ALIPIRI[1] + 1.4 + k * 1.2, gz + 0.5), (0.25, 0.25, 1.0), WALL)
box((ALIPIRI[0], ALIPIRI[1] + 4.4, gz + 1.05), (2.6, 7.4, 0.12), TERRA)

# ---------- Tirupati town and the Govindaraja temple (R02: tall white gopuram) ----------
GVX, GVY = 16.0, -74.0
GZ = H(GVX, GVY)
box((GVX, GVY, GZ + 0.12), (10.0, 13.0, 0.24), STONE)
for sx, sy, lx, ly in ((0, 6.3, 9.6, 0.35), (0, -6.3, 9.6, 0.35), (4.8, 0, 0.35, 12.6), (-4.8, 0, 0.35, 12.6)):
    box((GVX + sx, GVY + sy, GZ + 0.7), (lx, ly, 1.0), WALL)
z = GZ + 0.2                                                                         # main gopuram on the east side
for k in range(9):
    s0 = 3.6 * (0.9 ** k)
    frustum((GVX + 4.8, GVY, z), s0, s0 * 0.92, 0.62, CREAM, ratio=1.55)
    box((GVX + 4.8, GVY, z + 0.62), (s0 * 0.93, s0 * 1.55 * 0.93, 0.05), STONE)
    z += 0.66
box((GVX + 4.8, GVY, z + 0.25), (0.9, 3.2, 0.5), CREAM)
for oy in (-1.2, -0.6, 0, 0.6, 1.2):
    box((GVX + 4.8, GVY + oy, z + 0.68), (0.16, 0.16, 0.36), GOLD)
box((GVX - 1.2, GVY, GZ + 1.0), (3.0, 3.0, 1.6), CREAM)                              # inner shrine
frustum((GVX - 1.2, GVY, GZ + 1.8), 2.6, 1.6, 1.0, GOLD)
ROOFS = [(0.80, 0.30, 0.22), (0.24, 0.52, 0.42), (0.30, 0.42, 0.72), (0.92, 0.72, 0.30)]
for i in range(170):                                                                 # town blocks along streets
    hx, hy = rng.uniform(-40, 48), rng.uniform(-94, -38)
    if abs(hx - GVX) < 8 and abs(hy - GVY) < 9:
        continue
    if abs(hx - ALIPIRI[0]) < 6 and hy > -54:
        continue
    if math.hypot(hx - (GVX + 22), hy - (GVY - 16)) < 14:                         # keep the opening camera clear
        continue
    hz = H(hx, hy)
    w_, d_, h_ = rng.uniform(1.2, 2.4), rng.uniform(1.2, 2.4), rng.uniform(0.8, 2.6)
    box((hx, hy, hz + h_ / 2), (w_, d_, h_), (0.97, 0.94, 0.86))
    box((hx, hy, hz + h_ + 0.07), (w_ * 1.04, d_ * 1.04, 0.14), ROOFS[i % 4])

anchors = {"govindaraja": Vector((GVX + 4.8, GVY, GZ + 7.6)),
           "alipiri": Vector((ALIPIRI[0], ALIPIRI[1], H(*ALIPIRI) + 3.8)),
           "hills": Vector((ridge[3][0], ridge[3][1], H(*ridge[3]) + 2.0)),
           "temple": Vector((vx, vy, TZ + 5.2))}

# ---------- camera follows the route, then settles on the gopuram with the vimana behind ----------
target = bpy.data.objects.new("target", None)
sc.collection.objects.link(target)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens, cam.data.clip_end = 26, 600
sc.collection.objects.link(cam)
sc.camera = cam
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"


def ease(u):
    return u * u * (3 - 2 * u)


ROUTE_END = 170
OPEN = 40
NR = len(route)
heads = {}
T_CENTER = Vector((TX, TY, TZ + 1.8))


def route_cam(u):
    i = int(u * (NR - 1))
    back = route[max(0, i - 14)]
    ahead = route[min(NR - 1, i + 10)]
    tang = (ahead - back).normalized()
    side = Vector((-tang.y, tang.x, 0)).normalized()
    c = back - tang * (4.0 + 14.0 * (1 - u) ** 2) + side * -3.0
    c.z = max(H(c.x, c.y), back.z) + 10.0 + 6.0 * math.sin(math.pi * u) - 3.0 * (1 - u) ** 2
    t = ahead.lerp(T_CENTER, u ** 3) + Vector((0, 0, 1.5))
    return c, t, i


end_cam, _, _ = route_cam(1.0)
rel = end_cam - T_CENTER
a0, r0, h0 = math.atan2(rel.y, rel.x), math.hypot(rel.x, rel.y), end_cam.z
a1, r1, h1 = math.radians(-35), 19.0, TZ + 8.0
if a1 - a0 > math.pi:
    a1 -= 2 * math.pi
if a0 - a1 > math.pi:
    a1 += 2 * math.pi
for f in range(1, NF + 1):
    if f <= OPEN:                                                                   # hold on the Govindaraja gopuram, drifting
        u = ease(f / OPEN)
        c = Vector((GVX + 22.0 - 3.0 * u, GVY - 16.0 + 4.0 * u, GZ + 5.0 + 3.0 * u))
        t = Vector((GVX + 4.8, GVY, GZ + 3.6 + 1.0 * u)).lerp(route_cam(0.0)[1], 0.25 * u)
        heads[f] = 0
    elif f <= ROUTE_END:
        u = ease((f - OPEN) / (ROUTE_END - OPEN))
        c0 = Vector((GVX + 19.0, GVY - 12.0, GZ + 8.0))
        c, t, i = route_cam(u)
        if u < 0.25:
            k = ease(u / 0.25)
            c = c0.lerp(c, k)
            t = Vector((GVX + 4.8, GVY, GZ + 4.6)).lerp(t, k)
        heads[f] = i + 10
    else:
        u = ease((f - ROUTE_END) / (NF - ROUTE_END))
        ang, rad = a0 + (a1 - a0) * u, r0 + (r1 - r0) * u
        c = Vector((TX + rad * math.cos(ang), TY + rad * math.sin(ang), h0 + (h1 - h0) * u))
        _, t_end, _ = route_cam(1.0)
        t = t_end.lerp(T_CENTER + Vector((0.5, 1.5, 0)), u)
        heads[f] = NR - 1
    if f % 2 == 1 or f == NF:
        cam.location, target.location = c, t
        cam.keyframe_insert("location", frame=f)
        target.keyframe_insert("location", frame=f)

# ---------- render ----------
if ENGINE == "EEVEE":
    # Flat look: baked vertex colours straight to emission, so Eevee keeps our palette.
    mat = bpy.data.materials.new("flat_col")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(at.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    for o in sc.objects:
        if o.type == "MESH" and not o.data.materials:
            o.data.materials.append(mat)
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
else:
  sc.render.engine = "BLENDER_WORKBENCH"
  sh = sc.display.shading
  sh.light, sh.color_type = "FLAT", "VERTEX"
  sh.show_cavity, sh.cavity_type = True, "WORLD"
  sh.show_object_outline, sh.object_outline_color = True, (0.22, 0.12, 0.05)
  sc.display.render_aa = "8"
  sc.view_settings.view_transform = "Standard"
  sc.render.film_transparent = True

old = json.loads((ROOT / "route2d.json").read_text()) if (ROOT / "route2d.json").exists() else {}
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    old[str(f)] = {"head": heads[f], "route": [list(world_to_camera_view(sc, cam, p))[:3] for p in route],
                   **{k: list(world_to_camera_view(sc, cam, v))[:3] for k, v in anchors.items()}}
    sc.render.filepath = str(OUT / f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    if f % 30 == 0:
        (ROOT / "route2d.json").write_text(json.dumps(old))
(ROOT / "route2d.json").write_text(json.dumps(old))
print("done", F0, F1)
