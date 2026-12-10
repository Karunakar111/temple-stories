"""Gudimallam finished-look test v1 (Cycles). Two shots, 24 fps, 1080x1920:
  1-108   APPROACH: the camera slides past a square granite pillar of the east gateway (plain shaft, block
          capital, lintel; as in Commons "Gudimallam Temple.jpg" and the gateway photo) and reveals the long,
          low temple: moulded plinth, pilastered walls with red-and-white (kavi) stripes, pillared front porch,
          flat roof with cornice and stucco parapet, and the apsidal (gaja-prishta) vimana rising behind it.
          Proportions estimated from photos; no sculpture is invented (vimana kept as plain stucco masses).
  109-204 FLOWER: close to the water, one flower opens; ring ripples spread; foliage layered behind (reeds,
          shrubs, canopy masses, palmyra palms), reflected in the water. Story space, not the real site.
The match-cut into an approved illustrated frame is assembled afterwards (look_post.py).
Usage: python3 gudimallam_look.py [first] [last]   env: W3D_ROOT"""
import math
import os
import sys
from pathlib import Path

import bpy
import addon_utils  # noqa: E402  (needs bpy first)
import numpy as np
from mathutils import Vector

F0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1
F1 = int(sys.argv[2]) if len(sys.argv) > 2 else 204
NF = 204
ROOT = Path(os.environ.get("W3D_ROOT", "/home/claude/temple-stories/episodes/ep-gudimallam/look"))
OUT = ROOT / "frames"
OUT.mkdir(parents=True, exist_ok=True)
RES = (int(os.environ.get("LOOK_W", 1080)), int(os.environ.get("LOOK_H", 1920)))
SAMPLES = int(os.environ.get("LOOK_SAMPLES", 24))

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("cycles", default_set=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, NF, 24
rng = np.random.default_rng(11)
_mats = {}


# ---------------- materials ----------------
def srgb(c):
    return tuple((x ** 2.2) for x in c) + (1.0,)


def mat(name, base, base2=None, scale=3.0, rough=0.8, bump=0.25, stripes=None, spec=0.3, detail=6.0):
    """Painterly surface: two-tone noise mottling (+ optional vertical kavi stripes) and a soft bump."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.7
    ramp.color_ramp.elements[0].color = srgb(base2 or tuple(c * 0.82 for c in base))
    ramp.color_ramp.elements[1].color = srgb(base)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if stripes:                                   # (red, period_m): vertical bands along object X and Y
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        nt.links.new(sep.outputs["X"], add.inputs[0]); nt.links.new(sep.outputs["Y"], add.inputs[1])
        mod = nt.nodes.new("ShaderNodeMath"); mod.operation = "PINGPONG"; mod.inputs[1].default_value = stripes[1] / 2
        nt.links.new(add.outputs[0], mod.inputs[0])
        stp = nt.nodes.new("ShaderNodeMath"); stp.operation = "GREATER_THAN"; stp.inputs[1].default_value = stripes[1] * 0.27
        nt.links.new(mod.outputs[0], stp.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        nt.links.new(stp.outputs[0], mix.inputs["Factor"])
        nt.links.new(col, mix.inputs["A"])
        mix.inputs["B"].default_value = srgb(stripes[0])
        col = mix.outputs["Result"]
    nt.links.new(col, bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _mats[name] = m
    return m


def obj_from(verts, faces, name, m, loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.data.materials.append(m)
    o.location = loc
    return o


def box(name, sx, sy, sz, m, loc, bevel=0.0):
    x, y = sx / 2, sy / 2
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj_from(v, f, name, m, loc)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width, b.segments = bevel, 2
    return o


def blob(name, r, m, loc, scale=(1, 1, 1), sub=3, rough=0.45, seed=0):
    """Lumpy canopy / shrub mass: icosphere displaced by noise (painted foliage clump)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    tex = bpy.data.textures.new(name + "_t", "CLOUDS")
    tex.noise_scale = r * 0.55
    d = o.modifiers.new("disp", "DISPLACE"); d.texture, d.strength, d.mid_level = tex, r * rough, 0.5
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def cyl(name, r0, r1, h, m, loc, n=12, smooth=True):
    v = [(r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0) for k in range(n)]
    v += [(r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), h) for k in range(n)]
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n, 2 * n))]
    return obj_from(v, f, name, m, loc, smooth)


# palette (sRGB, warm)
GRANITE = mat("granite", (0.78, 0.68, 0.56), (0.58, 0.50, 0.42), scale=2.5, bump=0.35)
GRANITE_D = mat("granite_d", (0.64, 0.56, 0.47), (0.46, 0.40, 0.34), scale=3.0, bump=0.35)
WALL = mat("wall_kavi", (0.86, 0.78, 0.66), (0.70, 0.62, 0.52), scale=2.0, bump=0.2, stripes=((0.72, 0.34, 0.24), 0.9))
STUCCO = mat("stucco", (0.90, 0.86, 0.76), (0.72, 0.68, 0.60), scale=4.0, bump=0.2)
DARK = mat("dark_inside", (0.16, 0.11, 0.08), scale=5.0, bump=0.0, rough=1.0)
LAWN = mat("lawn", (0.50, 0.66, 0.26), (0.34, 0.50, 0.18), scale=0.6, bump=0.15, detail=4)
PATH = mat("path", (0.80, 0.70, 0.56), (0.62, 0.52, 0.40), scale=1.4, bump=0.3)
EARTH = mat("earth", (0.66, 0.46, 0.30), (0.48, 0.32, 0.20), scale=1.2, bump=0.3)
HEDGE = mat("hedge_red", (0.66, 0.20, 0.16), (0.34, 0.30, 0.12), scale=1.8, bump=0.4)
LEAF1 = mat("leaf1", (0.30, 0.50, 0.20), (0.16, 0.32, 0.12), scale=2.2, bump=0.5)
LEAF2 = mat("leaf2", (0.44, 0.58, 0.22), (0.24, 0.40, 0.14), scale=2.6, bump=0.5)
BARK = mat("bark", (0.42, 0.30, 0.22), (0.28, 0.20, 0.15), scale=6.0, bump=0.4)
GOLDM = mat("finial", (0.92, 0.70, 0.30), scale=6.0, rough=0.35, spec=0.6, bump=0.05)

# ---------------- light and world (late-afternoon sun from the south-west, behind-left) ----------------
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy, sun.data.angle = 5.0, math.radians(1.5)
sun.data.color = (1.0, 0.80, 0.58)
sun.rotation_mode = "QUATERNION"
sun.rotation_quaternion = Vector((-1.0, 0.45, -0.62)).normalized().to_track_quat("-Z", "Y")
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "PREETHAM"
sky.turbidity = 4.0
sky.sun_direction = -Vector((-1.0, 0.45, -0.62)).normalized()
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.45

# ================= SHOT 1: approach (x = east, y = north; the temple faces east) =================
box("lawn", 120, 90, 0.05, LAWN, (0, 0, -0.05))
box("path", 34, 3.2, 0.06, PATH, (19, 0, -0.02))
for s in (-1, 1):
    box(f"hedge_{s}", 26, 0.6, 0.45, HEDGE, (19, s * 2.4, 0))
# east gateway: four square granite pillars, block capitals, beams, flat roof; low walls with a moulded base
GX = 34.0
for i, (px, py) in enumerate(((GX - 1.0, -1.7), (GX - 1.0, 1.7), (GX + 1.0, -1.7), (GX + 1.0, 1.7))):
    box(f"g_pillar_{i}", 0.62, 0.62, 3.1, GRANITE, (px, py, 0), bevel=0.02)
    box(f"g_cap_{i}", 0.82, 0.82, 0.28, GRANITE_D, (px, py, 3.1), bevel=0.02)
for s in (-1, 1):
    box(f"g_beam_{s}", 2.9, 0.7, 0.45, GRANITE, (GX, s * 1.7, 3.38), bevel=0.02)
    box(f"g_wall_{s}", 1.6, 9.0, 1.5, GRANITE_D, (GX, s * 6.5, 0), bevel=0.03)
    box(f"g_wallcap_{s}", 1.9, 9.2, 0.18, GRANITE, (GX, s * 6.5, 1.5))
    box(f"g_cwall_{s}", 0.7, 30, 2.1, GRANITE_D, (GX, s * 26.0, 0))
box("g_roof", 3.4, 4.4, 0.35, GRANITE, (GX, 0, 3.83), bevel=0.03)
# temple: moulded plinth, pilastered kavi-striped walls, cornice, parapet; porch on the east
TX0, TX1, TW = -16.0, 6.0, 12.0
box("t_plinth", TX1 - TX0 + 0.8, TW + 0.8, 0.7, GRANITE_D, ((TX0 + TX1) / 2, 0, 0), bevel=0.04)
box("t_plinth_band", TX1 - TX0 + 0.5, TW + 0.5, 0.18, GRANITE, ((TX0 + TX1) / 2, 0, 0.7))
box("t_body", TX1 - TX0, TW, 3.6, WALL, ((TX0 + TX1) / 2, 0, 0.88))
for k in range(int((TX1 - TX0) / 1.8) + 1):                                     # pilasters on the long sides
    x = TX0 + 0.4 + k * 1.8
    for s in (-1, 1):
        box(f"t_pil_{k}_{s}", 0.5, 0.06, 3.6, WALL, (x, s * (TW / 2 + 0.03), 0.88))
for k in range(int(TW / 1.8)):                                                  # pilasters on the east face
    box(f"t_pile_{k}", 0.06, 0.5, 3.6, WALL, (TX1 + 0.03, -TW / 2 + 0.9 + k * 1.8, 0.88))
box("t_cornice", TX1 - TX0 + 1.4, TW + 1.4, 0.42, GRANITE, ((TX0 + TX1) / 2, 0, 4.48), bevel=0.08)
box("t_parapet", TX1 - TX0 + 0.6, TW + 0.6, 0.55, STUCCO, ((TX0 + TX1) / 2, 0, 4.9), bevel=0.05)
PX0, PX1 = TX1, TX1 + 5.0                                                        # porch (mukha mandapa)
box("p_floor", PX1 - PX0 + 0.6, 8.6, 0.9, GRANITE_D, ((PX0 + PX1) / 2 + 0.3, 0, 0), bevel=0.04)
box("p_dark", 0.2, 5.0, 3.0, DARK, (TX1 + 0.12, 0, 0.9))
for i in range(3):
    for j in range(4):
        box(f"p_pillar_{i}_{j}", 0.5, 0.5, 2.9, GRANITE, (PX0 + 1.2 + i * 1.6, -3.3 + j * 2.2, 0.9), bevel=0.02)
        box(f"p_cap_{i}_{j}", 0.72, 0.72, 0.22, GRANITE_D, (PX0 + 1.2 + i * 1.6, -3.3 + j * 2.2, 3.8))
box("p_roof", PX1 - PX0 + 1.0, 9.0, 0.38, GRANITE, ((PX0 + PX1) / 2 + 0.2, 0, 4.02), bevel=0.06)
box("p_parapet", PX1 - PX0 + 0.4, 8.6, 0.4, STUCCO, ((PX0 + PX1) / 2 + 0.2, 0, 4.4), bevel=0.04)
# apsidal vimana over the sanctum (west end): stucco tala + barrel vault with apsidal back, three finials
VX0, VX1, VW = TX0 + 0.8, TX0 + 10.5, 5.4          # gaja-prishta: clearly longer than wide
box("v_tala", VX1 - VX0, VW, 1.8, STUCCO, ((VX0 + VX1) / 2, 0, 5.45), bevel=0.05)
box("v_tala_cornice", VX1 - VX0 + 0.5, VW + 0.5, 0.28, STUCCO, ((VX0 + VX1) / 2, 0, 7.25), bevel=0.05)
seg, xs, R, ZV = 14, np.linspace(VX1, VX0 + 1.6, 6), VW / 2 - 0.1, 7.5
vv, vf = [], []
for x in xs:
    for k in range(seg + 1):
        a = math.pi * k / seg
        vv.append((x, R * math.cos(a), ZV + 2.8 * math.sin(a)))
for i in range(len(xs) - 1):
    for k in range(seg):
        a, b = i * (seg + 1) + k, (i + 1) * (seg + 1) + k
        vf.append((a, a + 1, b + 1, b))
base = len(vv)
for r in range(1, 7):
    t = math.pi / 2 * r / 6
    for k in range(seg + 1):
        a = math.pi * k / seg
        vv.append((xs[-1] - R * math.sin(t) * math.sin(a), R * math.cos(a), ZV + 2.8 * math.cos(t) * math.sin(a)))
rings = [list(range((len(xs) - 1) * (seg + 1), len(xs) * (seg + 1)))] + [list(range(base + (r - 1) * (seg + 1), base + r * (seg + 1))) for r in range(1, 7)]
for ra, rb in zip(rings, rings[1:]):
    for k in range(seg):
        vf.append((ra[k], ra[k + 1], rb[k + 1], rb[k]))
front = [k for k in range(seg + 1)]
vf.append(tuple(front))                                                          # east gable face
obj_from(vv, vf, "v_vault", STUCCO, smooth=True)
for k, x in enumerate((VX1 - 0.9, (VX0 + VX1) / 2 + 0.2, VX0 + 1.9)):
    cyl(f"v_finial_{k}", 0.24, 0.05, 0.95, GOLDM, (x, 0, ZV + 2.75), n=10)
# trees behind and around (canopy masses), palmyra palms
for k in range(16):
    a = rng.uniform(-2.2, 2.2)
    x, y = rng.uniform(-48, -18), rng.uniform(-40, 40)
    if abs(y) < 9 and x > -24:
        continue
    h = rng.uniform(7, 12)
    cyl(f"tr_trunk{k}", 0.45, 0.32, h * 0.55, BARK, (x, y, 0), n=8)
    for j in range(3):
        blob(f"tr_can{k}_{j}", rng.uniform(3.0, 4.6), LEAF1 if j % 2 else LEAF2,
             (x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), h * 0.55 + rng.uniform(0.5, 3.0)), scale=(1, 1, 0.75), sub=3)
for k in range(10):
    x, y = rng.uniform(-20, 30), rng.choice([-1, 1]) * rng.uniform(16, 32)
    blob(f"sh_{k}", rng.uniform(1.4, 2.6), LEAF2, (x, y, 0.6), scale=(1.3, 1, 0.7), sub=3)


def palmyra(name, loc, h):
    cyl(name + "_trunk", 0.32, 0.24, h, BARK, loc, n=8)
    top = Vector(loc) + Vector((0, 0, h))
    for k in range(14):
        a = 2 * math.pi * k / 14
        el = rng.uniform(-0.2, 0.6)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        v = [top, top + d * 1.6 + Vector((-d.y, d.x, 0)) * 0.9, top + d * 2.2, top + d * 1.6 - Vector((-d.y, d.x, 0)) * 0.9]
        obj_from(v, [(0, 1, 2, 3)], f"{name}_fan{k}", LEAF1)


palmyra("palm_a", (-30, 22, 0), 14)
palmyra("palm_b", (-34, -18, 0), 12)
cd = bpy.data.cameras.new("cam1"); cd.lens, cd.clip_end = 24, 800
cam1 = bpy.data.objects.new("cam1", cd); sc.collection.objects.link(cam1)
tgt1 = bpy.data.objects.new("tgt1", None); sc.collection.objects.link(tgt1)
c = cam1.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = tgt1, "TRACK_NEGATIVE_Z", "UP_Y"

# ================= SHOT 2: pond (separate set at y = 400) =================
P = Vector((0, 400, 0))
WATER = bpy.data.materials.new("water"); WATER.use_nodes = True
wn = WATER.node_tree
wb = wn.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = srgb((0.10, 0.22, 0.20))
wb.inputs["Roughness"].default_value = 0.04
wb.inputs["IOR"].default_value = 1.33
wv = wn.nodes.new("ShaderNodeTexWave"); wv.wave_type, wv.rings_direction = "RINGS", "SPHERICAL"
wv.inputs["Scale"].default_value = 1.6
wv.inputs["Distortion"].default_value = 0.6
tcw = wn.nodes.new("ShaderNodeTexCoord")
wn.links.new(tcw.outputs["Object"], wv.inputs["Vector"])
nzw = wn.nodes.new("ShaderNodeTexNoise"); nzw.inputs["Scale"].default_value = 6.0
wn.links.new(tcw.outputs["Object"], nzw.inputs["Vector"])
mixh = wn.nodes.new("ShaderNodeMath"); mixh.operation = "ADD"
wn.links.new(wv.outputs["Fac"], mixh.inputs[0]); wn.links.new(nzw.outputs["Fac"], mixh.inputs[1])
bw = wn.nodes.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.08
wn.links.new(mixh.outputs[0], bw.inputs["Height"]); wn.links.new(bw.outputs["Normal"], wb.inputs["Normal"])
for f, ph in ((109, 0.0), (204, -22.0)):                                         # rings travel outward
    wv.inputs["Phase Offset"].default_value = ph
    wv.inputs["Phase Offset"].keyframe_insert("default_value", frame=f)
box("pond_water", 40, 40, 0.01, WATER, P + Vector((0, 0, -0.01)))
box("pond_bed", 60, 60, 0.05, EARTH, P + Vector((0, 0, -0.6)))
for k in range(5):                                                                  # lily pads
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 2.4)
    o = cyl(f"pad{k}", 0.32, 0.32, 0.01, LEAF2, P + Vector((r * math.cos(a), r * math.sin(a), 0.005)), n=18, smooth=False)
# bank: earth rim, reeds, shrubs, canopy masses, palmyra palms (layered depth behind the flower)
box("bank", 40, 6, 0.5, EARTH, P + Vector((0, 9.0, -0.3)))
for k in range(70):
    x, y = rng.uniform(-9, 9), rng.uniform(6.2, 7.6)
    h = rng.uniform(0.6, 1.4)
    cyl(f"reed{k}", 0.03, 0.002, h, LEAF1, P + Vector((x, y, 0.15)), n=5)
for k in range(12):
    blob(f"psh{k}", rng.uniform(0.8, 1.6), LEAF1 if k % 2 else LEAF2, P + Vector((rng.uniform(-10, 10), rng.uniform(8, 11), 0.6)), scale=(1.3, 1, 0.8), sub=3)
for k in range(9):
    x, y = rng.uniform(-16, 16), rng.uniform(13, 22)
    h = rng.uniform(6, 10)
    cyl(f"ptr{k}", 0.35, 0.25, h * 0.6, BARK, P + Vector((x, y, 0)), n=8)
    for j in range(3):
        blob(f"pcan{k}_{j}", rng.uniform(2.4, 3.6), LEAF1 if j % 2 else LEAF2,
             P + Vector((x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1, 1), h * 0.6 + rng.uniform(0.5, 2.5))), scale=(1, 1, 0.8), sub=3)
for k in range(26):
    blob(f"pwall{k}", rng.uniform(2.6, 4.2), LEAF1 if k % 3 else LEAF2, P + Vector((rng.uniform(-18, 18), rng.uniform(11, 16), rng.uniform(1.0, 5.5))), scale=(1.4, 1, 0.9), sub=3)
palmyra("ppalm_a", tuple(P + Vector((-5, 15, 0))), 11)
palmyra("ppalm_b", tuple(P + Vector((7, 18, 0))), 13)
# the flower: two rings of petals around a seed head; petals hinge open
PETAL = mat("petal", (0.99, 0.84, 0.88), (0.90, 0.56, 0.66), scale=9.0, rough=0.5, bump=0.05)
SEEDM = mat("seed", (0.98, 0.82, 0.34), scale=12.0, rough=0.6, bump=0.1)
FLOWER = P + Vector((0, 0, 0.04))
hinges = []
for ring, (cnt, ln, wd) in enumerate(((8, 0.26, 0.10), (8, 0.20, 0.085))):
    for k in range(cnt):
        hz = bpy.data.objects.new(f"h{ring}_{k}", None); sc.collection.objects.link(hz)
        hz.location = FLOWER
        hz.rotation_euler = (0, 0, 2 * math.pi * (k + 0.5 * ring) / cnt)
        tilt = bpy.data.objects.new(f"t{ring}_{k}", None); sc.collection.objects.link(tilt)
        tilt.parent = hz
        tilt.location = (0.025, 0, 0.02 * ring)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0)
        pt = bpy.context.active_object
        pt.parent = tilt
        pt.location = (ln * 0.5, 0, 0)
        pt.scale = (ln * 0.5, wd * 0.5, 0.018)
        pt.data.materials.append(PETAL)
        for p in pt.data.polygons:
            p.use_smooth = True
        hinges.append((tilt, ring))
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.05, location=FLOWER + Vector((0, 0, 0.03)))
sd = bpy.context.active_object; sd.scale = (1, 1, 0.6); sd.data.materials.append(SEEDM)
for f, u in ((1, 0.0), (112, 0.0), (190, 1.0)):
    for tilt, ring in hinges:
        closed, open_ = (-1.40, -0.30) if ring == 0 else (-1.50, -0.70)
        tilt.rotation_euler = (0, closed + (open_ - closed) * u, 0)
        tilt.keyframe_insert("rotation_euler", frame=f)
cd2 = bpy.data.cameras.new("cam2"); cd2.lens, cd2.clip_start, cd2.clip_end = 50, 0.02, 500
cd2.dof.use_dof, cd2.dof.aperture_fstop = True, 2.8
cam2 = bpy.data.objects.new("cam2", cd2); sc.collection.objects.link(cam2)
tgt2 = bpy.data.objects.new("tgt2", None); sc.collection.objects.link(tgt2)
c = cam2.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = tgt2, "TRACK_NEGATIVE_Z", "UP_Y"
cd2.dof.focus_object = tgt2


def move(cam, tgt, f0, f1, p0, p1, t0, t1, pc=None):
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / (f1 - f0)
        u = u * u * (3 - 2 * u) * 0.85 + u * 0.15                                 # moves from frame one, eases at the end
        if pc is None:
            cam.location = Vector(p0).lerp(Vector(p1), u)
        else:                                                                    # quadratic arc through a control point
            cam.location = Vector(p0) * (1 - u) ** 2 + Vector(pc) * 2 * u * (1 - u) + Vector(p1) * u * u
        tgt.location = Vector(t0).lerp(Vector(t1), u)
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)


move(cam1, tgt1, 1, 108, (GX + 2.6, -1.15, 1.6), (-7.0, 17.5, 4.3), (GX - 9, -4.5, 2.0), (-9.5, 0, 6.4), pc=(GX - 6, 3.0, 2.2))
move(cam2, tgt2, 109, 204, FLOWER + Vector((0.05, -1.35, 0.07)), FLOWER + Vector((0.0, -0.78, 0.16)),
     FLOWER + Vector((0, 0, 0.10)), FLOWER + Vector((0, 0, 0.08)))
for f, cam in ((1, cam1), (109, cam2)):
    m = sc.timeline_markers.new(cam.name, frame=f)
    m.camera = cam

# ---------------- render ----------------
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.film_transparent = False
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.compression = 40
sc.render.use_freestyle = True                                                     # thin ink outline, like our illustrations
sc.render.line_thickness_mode = "RELATIVE"
vl = sc.view_layers[0]
vl.use_freestyle = True
fs = vl.freestyle_settings
ls = fs.linesets.new("ink") if not fs.linesets else fs.linesets[0]
ls.select_by_visibility, ls.select_by_edge_types = True, True
ls.select_silhouette, ls.select_border, ls.select_crease = True, True, False
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new("ink")
ls.linestyle.color = (0.16, 0.08, 0.04)
ls.linestyle.thickness = 1.6
ls.linestyle.alpha = 0.85
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    sc.camera = cam1 if f < 109 else cam2
    sc.render.filepath = str(OUT / f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
print("done", F0, F1)
