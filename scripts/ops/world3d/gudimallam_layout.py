"""Gudimallam rough camera/layout test v1 (blockout only, no detail, no relief).
Five sets, one camera each, cut with timeline markers (24 fps, 480 frames = 20 s):
  1-96    MAP: Tirupati -> Gudimallam (1 unit = 100 m; positions from coordinates, hills illustrative)
  97-216  TEMPLE exterior: east entrance gopuram, raised mandapa, apsidal (gaja-prishta) sanctum and vimana
  217-336 SANCTUM section: steps down to the sunken sanctum floor, railing, linga as a plain placeholder;
          camera ends tight on the front-face region where the relief will be modelled (no full profile)
  337-432 POND (story space, not the real site): forest clearing, one flower opening
  433-480 PALLAM explainer: ground section showing the sanctum below the surrounding ground (real fact);
          the battle-pit origin is a local account and gets its label in 2D later
Layout is approximate: building proportions are not surveyed. Labels are drawn later in 2D from labels2d
(written as route2d.json so the CI merge picks it up).
Usage: python3 gudimallam_layout.py [first] [last]   env: W3D_ROOT, W3D_ENGINE (WORKBENCH | EEVEE)"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import kit  # noqa: E402
from kit import box, frustum, sphere, mesh, empty  # noqa: E402

F0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1
F1 = int(sys.argv[2]) if len(sys.argv) > 2 else 480
NF = 480
ROOT = Path(os.environ.get("W3D_ROOT", "/home/claude/temple-stories/episodes/ep-gudimallam/layout"))
OUT = ROOT / "frames"
OUT.mkdir(parents=True, exist_ok=True)

kit.clear()
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, NF, 24

# palette (sRGB)
GRASS, DIRT, FIELD = (0.46, 0.60, 0.30), (0.70, 0.58, 0.42), (0.62, 0.70, 0.36)
HILL, WATER, GRANITE = (0.52, 0.56, 0.36), (0.20, 0.44, 0.52), (0.74, 0.68, 0.58)
GRANITE_D, BRICK, GOLD = (0.58, 0.52, 0.44), (0.66, 0.36, 0.24), (0.95, 0.72, 0.22)
LINGA = (0.36, 0.22, 0.15)        # polished dark reddish-brown (reference sheet)
EARTH, EARTH_D = (0.62, 0.46, 0.30), (0.46, 0.32, 0.20)
LEAF, TRUNK = (0.26, 0.46, 0.22), (0.40, 0.26, 0.16)
PETAL, PETAL_IN, SEED = (0.97, 0.80, 0.86), (0.99, 0.90, 0.93), (0.96, 0.82, 0.30)
cams, anchors = {}, {}


def cam_at(name, lens=32):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.05, 5000
    c = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(c)
    t = empty(name + "_t")
    k = c.constraints.new("TRACK_TO")
    k.target, k.track_axis, k.up_axis = t, "TRACK_NEGATIVE_Z", "UP_Y"
    cams[name] = (c, t)
    return c, t


def move(name, f0, f1, p0, p1, t0, t1, ease=True):
    """Keyframe camera position and target from f0 to f1 (smooth ease in/out)."""
    c, t = cams[name]
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / max(1, f1 - f0)
        u = 0.5 - 0.5 * math.cos(math.pi * u) if ease else u
        c.location = Vector(p0).lerp(Vector(p1), u)
        t.location = Vector(t0).lerp(Vector(t1), u)
        c.keyframe_insert("location", frame=f)
        t.keyframe_insert("location", frame=f)


def grid(name, x0, x1, y0, y1, n, zf, colour_f, loc):
    xs, ys = np.linspace(x0, x1, n), np.linspace(y0, y1, n)
    v = [(x, y, zf(x, y)) for y in ys for x in xs]
    f = [(r * n + c, r * n + c + 1, (r + 1) * n + c + 1, (r + 1) * n + c) for r in range(n - 1) for c in range(n - 1)]
    cols = [colour_f(v[a][0], v[a][1], v[a][2]) for a, _, _, _ in f]
    o = mesh(name, v, f, lambda i, nrm: cols[i])
    o.location = loc
    return o


def prism(name, pts, z0, z1, colour, loc=(0, 0, 0), parent=None):
    """Vertical prism from a closed 2D outline (counter-clockwise)."""
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    o = mesh(name, v, f, colour, parent)
    o.location = loc
    return o


def apse_outline(x_front, x_back, half_w, seg=16):
    """Apsidal plan: straight sides from x_front to x_back, semicircle beyond x_back (west, -x). CCW."""
    pts = [(x_front, -half_w), (x_front, half_w), (x_back, half_w)]
    for k in range(1, seg):
        a = math.pi / 2 + math.pi * k / seg
        pts.append((x_back + half_w * math.cos(a), half_w * math.sin(a)))
    pts.append((x_back, -half_w))
    return pts


# ---------------- 1. MAP (origin; 1 unit = 100 m) ----------------
TIR = (0.0, 0.0)
GUD = ((79.576767 - 79.4192) * 111.32 * math.cos(math.radians(13.62)) * 10, (13.603425 - 13.6288) * 110.57 * 10)


def map_z(x, y):
    z = 26 * math.exp(-(((x + 55) / 38) ** 2 + ((y - 85) / 30) ** 2))          # hills NW of Tirupati (illustrative)
    z += 14 * math.exp(-(((x + 10) / 30) ** 2 + ((y - 60) / 18) ** 2))
    return z + 0.6 * math.sin(x * 0.05) * math.cos(y * 0.04)


def map_col(x, y, z):
    if z > 6:
        return HILL
    town = math.exp(-((x / 14) ** 2 + (y / 12) ** 2))
    c = np.array(FIELD) * (1 - town) + np.array(DIRT) * town
    return tuple(c)


grid("map_ground", -400, 520, -420, 420, 140, map_z, map_col, (0, 0, 0))
for nm, (x, y), col in (("pin_tirupati", TIR, (0.95, 0.92, 0.84)), ("pin_gudimallam", GUD, (0.98, 0.55, 0.12))):
    frustum(nm, 0.0, 7.0, 20, col, loc=(x, y, map_z(x, y) + 0.5), n=10)
    sphere(nm + "_head", 7.0, col, loc=(x, y, map_z(x, y) + 21), seg=12, rings=8)
anchors["Tirupati"] = Vector((TIR[0], TIR[1], map_z(*TIR) + 30))
anchors["Gudimallam"] = Vector((GUD[0], GUD[1], map_z(*GUD) + 30))
cam_at("cam_map", lens=30)
move("cam_map", 1, 96, (-10, -70, 260), (GUD[0] - 6, GUD[1] - 45, 75), (0, 5, 0), (GUD[0], GUD[1], 2))

# ---------------- 2. TEMPLE exterior (x = east, y = north; metres) ----------------
T = Vector((1000, 0, 0))
grid("t_ground", -45, 50, -35, 35, 40, lambda x, y: 0.0, lambda x, y, z: GRASS if abs(y) > 17 or abs(x) > 23 else DIRT, T)
wall_h, wt = 3.5, 0.8
for nm, sx, sy, cx, cy in (("t_wall_n", 44, wt, 0, 16), ("t_wall_s", 44, wt, 0, -16), ("t_wall_w", wt, 32, -22, 0),
                           ("t_wall_e1", wt, 12, 22, 10), ("t_wall_e2", wt, 12, 22, -10)):
    box(nm, sx, sy, wall_h, GRANITE, loc=T + Vector((cx, cy, 0)))
box("t_gopuram", 4.5, 8.0, 6.2, GRANITE, loc=T + Vector((22.5, 0, 0)))                 # flat-roofed entrance
box("t_gopuram_door", 0.3, 2.6, 4.0, (0.18, 0.14, 0.12), loc=T + Vector((24.85, 0, 0)))
box("t_mandapa_base", 10, 10, 1.0, GRANITE_D, loc=T + Vector((5, 0, 0)))               # raised mandapa
for i in range(4):
    for j in range(3):
        box(f"t_pillar_{i}{j}", 0.5, 0.5, 3.0, GRANITE, loc=T + Vector((1 + i * 2.7, -4 + j * 4, 1.0)))
box("t_mandapa_roof", 11, 11, 0.5, GRANITE_D, loc=T + Vector((5, 0, 4.0)))
box("t_antarala", 3.2, 5.0, 4.2, GRANITE, loc=T + Vector((-1.6, 0, 0)))
SAN = apse_outline(-3.0, -8.0, 3.4)
prism("t_sanctum", SAN, 0, 4.6, GRANITE, loc=T)
prism("t_vimana_tala", [(x * 0.9 - 0.5, y * 0.9) for x, y in SAN], 4.6, 6.8, BRICK, loc=T)
# gaja-prishta roof: barrel vault along x with a half-dome over the apse
vv, vf, seg = [], [], 12
xs = np.linspace(-3.2, -7.7, 6)
for x in xs:
    for k in range(seg + 1):
        a = math.pi * k / seg
        vv.append((x, 3.0 * math.cos(a), 6.8 + 2.4 * math.sin(a)))
for i in range(len(xs) - 1):
    for k in range(seg):
        a, b = i * (seg + 1) + k, (i + 1) * (seg + 1) + k
        vf.append((a, b, b + 1, a + 1))
base = len(vv)
for r in range(1, 7):                                                           # quarter-sphere apse
    for k in range(seg + 1):
        t, a = math.pi / 2 * r / 6, math.pi * k / seg
        vv.append((-7.7 - 3.0 * math.sin(t) * math.sin(a), 3.0 * math.cos(a) * 1.0, 6.8 + 2.4 * math.cos(t) * math.sin(a)))
last_ring = (len(xs) - 1) * (seg + 1)
rings = [list(range(last_ring, last_ring + seg + 1))] + [list(range(base + (r - 1) * (seg + 1), base + r * (seg + 1))) for r in range(1, 7)]
for ra, rb in zip(rings, rings[1:]):
    for k in range(seg):
        vf.append((ra[k], rb[k], rb[k + 1], ra[k + 1]))
o = mesh("t_vimana_vault", vv, vf, BRICK)
o.location = T
for k, x in enumerate((-3.6, -5.6, -7.6)):                                       # three metal finials on the ridge
    frustum(f"t_finial_{k}", 0.28, 0.02, 1.0, GOLD, loc=T + Vector((x, 0, 9.15)), n=8)
anchors["vimana"] = T + Vector((-5.6, 0, 10.4))
anchors["gopuram"] = T + Vector((22.5, 0, 6.6))
cam_at("cam_temple", lens=28)
move("cam_temple", 97, 216, T + Vector((48, -16, 2.2)), T + Vector((16, -20, 15)), T + Vector((22, 0, 3.5)), T + Vector((-5, 0, 6)))

# ---------------- 3. SANCTUM section (metres; sanctum floor 1.5 m below the mandapa floor) ----------------
S = Vector((2000, 0, 0))
SF = -1.5
box("s_mandapa_floor", 8, 8, 0.4, GRANITE_D, loc=S + Vector((8.7, 0, -0.4)))
for k in range(6):                                                              # steps down, east to west
    box(f"s_step_{k}", 0.38, 2.2, 0.25 * (6 - k), GRANITE, loc=S + Vector((4.5 - 0.38 * k, 0, SF)))
box("s_floor", 8.0, 7.5, 0.2, GRANITE_D, loc=S + Vector((0.0, 0, SF - 0.2)))
_ap = apse_outline(0.6, -1.4, 3.0, seg=16)
back = _ap[1:] + [_ap[0]]                                                       # open on the east side
ring_o, ring_i = back, [(x * 0.88 + 0.1, y * 0.88) for x, y in back]
vv = [(x, y, SF) for x, y in ring_o] + [(x, y, SF + 4.2) for x, y in ring_o] + [(x, y, SF) for x, y in ring_i] + [(x, y, SF + 4.2) for x, y in ring_i]
n = len(ring_o)
vf = [(n * 2 + k, n * 2 + k + 1, n * 3 + k + 1, n * 3 + k) for k in range(n - 1)] + [(n + k, n + k + 1, n * 3 + k + 1, n * 3 + k) for k in range(n - 1)]
o = mesh("s_apse_wall", vv, vf, GRANITE)
o.location = S
# railing: square stone surround, plain outside, three carved rails on the inside (bands only)
R, RH, RT = 0.65, 0.55, 0.12
for nm, sx, sy, cx, cy in (("n", 2 * R, RT, 0, R), ("s", 2 * R, RT, 0, -R), ("w", RT, 2 * R, -R, 0), ("e", RT, 2 * R, R, 0)):
    box("s_rail_" + nm, sx, sy, RH, GRANITE, loc=S + Vector((cx, cy, SF)))
    for b in range(3):
        ix, iy = (-0.07 if cx > 0 else 0.07 if cx < 0 else 0), (-0.07 if cy > 0 else 0.07 if cy < 0 else 0)
        box(f"s_rail_{nm}_band{b}", sx if sy == RT else 0.03, sy if sx == RT else 0.03, 0.06, GRANITE_D,
            loc=S + Vector((cx + ix, cy + iy, SF + 0.1 + b * 0.15)))
# linga placeholder: 7-faced shaft (front = +x) and a wider cap; plain, no relief, no profile detail
hept = [(0.17 * math.cos(2 * math.pi * k / 7), 0.17 * math.sin(2 * math.pi * k / 7)) for k in range(7)]
prism("s_linga_shaft", hept, SF, SF + 1.05, LINGA, loc=S)
prism("s_linga_cap", [(x * 1.12, y * 1.12) for x, y in hept], SF + 1.05, SF + 1.40, LINGA, loc=S)
frustum("s_linga_top", 0.19, 0.10, 0.12, LINGA, loc=S + Vector((0, 0, SF + 1.40)), n=14)
anchors["relief"] = S + Vector((0.18, 0, SF + 0.55))
anchors["sanctum_floor"] = S + Vector((1.2, -1.6, SF))
cam_at("cam_sanctum", lens=70)          # long lens at floor level: railing + lower shaft (relief zone); the top stays out of frame
move("cam_sanctum", 217, 336, S + Vector((3.0, -1.6, SF + 0.9)), S + Vector((1.0, -0.15, SF + 0.70)), S + Vector((0.17, 0, SF + 0.30)), S + Vector((0.17, 0, SF + 0.55)))

# ---------------- 4. POND (story space) ----------------
P = Vector((3000, 0, 0))


def pond_z(x, y):
    r = math.hypot(x, y)
    return -0.6 * max(0.0, 1 - (r / 5.5) ** 2) + 0.15 * math.sin(x * 0.7) * math.cos(y * 0.6) * (r > 6)


grid("p_ground", -30, 30, -30, 30, 60, pond_z, lambda x, y, z: GRASS if math.hypot(x, y) > 5.8 else EARTH_D, P)
frustum("p_water", 5.4, 5.4, 0.02, WATER, loc=P + Vector((0, 0, -0.22)), n=40)
rng = np.random.default_rng(5)
for k in range(46):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(10, 27)
    x, y = r * math.cos(a), r * math.sin(a)
    h = rng.uniform(4, 8)
    frustum(f"p_trunk{k}", 0.25, 0.18, h * 0.5, TRUNK, loc=P + Vector((x, y, 0)), n=6)
    frustum(f"p_crown{k}", h * 0.32, 0.0, h * 0.75, LEAF, loc=P + Vector((x, y, h * 0.35)), n=8)
FL = empty("p_flower", loc=P + Vector((0, 0, -0.2)))
petals = []
for ring, (cnt, ln, col, z0) in enumerate(((8, 0.30, PETAL, 0.0), (8, 0.22, PETAL_IN, 0.03))):
    for k in range(cnt):
        piv = empty(f"p_piv{ring}_{k}", parent=FL)
        piv.rotation_euler = (0, 0, 2 * math.pi * (k + 0.5 * ring) / cnt)
        tilt = empty(f"p_tilt{ring}_{k}", parent=piv, loc=(0.03, 0, z0))
        sphere(f"p_petal{ring}_{k}", 1.0, col, parent=tilt, loc=(ln * 0.5, 0, 0), seg=10, rings=6, scale=(ln * 0.5, ln * 0.2, 0.025))
        petals.append((tilt, ring))
sphere("p_seed", 0.06, SEED, parent=FL, loc=(0, 0, 0.05), seg=10, rings=6, scale=(1, 1, 0.6))
frustum("p_pad", 0.55, 0.55, 0.01, (0.30, 0.52, 0.24), loc=P + Vector((0.2, -0.1, -0.21)), n=20)
for f in (337, 352, 420):
    u = 0.0 if f <= 352 else 1.0
    for tilt, ring in petals:
        closed, open_ = (-1.35, -0.35) if ring == 0 else (-1.45, -0.75)
        tilt.rotation_euler = (0, closed + (open_ - closed) * u, 0)
        tilt.keyframe_insert("rotation_euler", frame=f)
anchors["flower"] = P + Vector((0, 0, 0.1))
cam_at("cam_pond", lens=35)
move("cam_pond", 337, 432, P + Vector((13, -13, 5.5)), P + Vector((1.2, -1.2, 0.75)), P + Vector((0, 0, 0.3)), P + Vector((0, 0, -0.05)))

# ---------------- 5. PALLAM explainer: ground section (sanctum floor below the surrounding ground) ----------------
Q = Vector((4000, 0, 0))
box("q_earth_l", 14, 8, 3.0, EARTH, loc=Q + Vector((-11, 0, -3.0)))
box("q_earth_r", 14, 8, 3.0, EARTH, loc=Q + Vector((11, 0, -3.0)))
box("q_earth_floor", 8, 8, 1.5, EARTH_D, loc=Q + Vector((0, 0, -3.0)))                # sanctum floor 1.5 m down
box("q_sanctum", 3.0, 3.0, 2.6, GRANITE, loc=Q + Vector((0, 0, -1.5)))
box("q_mandapa", 5.0, 4.0, 1.8, GRANITE_D, loc=Q + Vector((6.5, 0, 0)))
anchors["pallam"] = Q + Vector((0, -4, -0.8))
cam_at("cam_pallam", lens=30)
move("cam_pallam", 433, 480, Q + Vector((2, -24, 3.0)), Q + Vector((-2, -20, 5.0)), Q + Vector((0, 0, -1.2)), Q + Vector((0, 0, -1.0)))

# ---------------- cuts and render ----------------
for f, nm in ((1, "cam_map"), (97, "cam_temple"), (217, "cam_sanctum"), (337, "cam_pond"), (433, "cam_pallam")):
    m = sc.timeline_markers.new(nm, frame=f)
    m.camera = cams[nm][0]
sc.camera = cams["cam_map"][0]
kit.render_setup(res=(540, 960))
sc.render.image_settings.compression = 60

SETS = {"cam_map": ("Tirupati", "Gudimallam"), "cam_temple": ("gopuram", "vimana"), "cam_sanctum": ("relief", "sanctum_floor"),
        "cam_pond": ("flower",), "cam_pallam": ("pallam",)}
labels = json.loads((ROOT / "route2d.json").read_text()) if (ROOT / "route2d.json").exists() else {}
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    active = [m for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]
    cam = active.camera
    sc.camera = cam
    labels[str(f)] = {"cam": cam.name, **{k: list(world_to_camera_view(sc, cam, anchors[k]))[:3] for k in SETS[cam.name]}}
    sc.render.filepath = str(OUT / f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
(ROOT / "route2d.json").write_text(json.dumps(labels))
print("done", F0, F1)
