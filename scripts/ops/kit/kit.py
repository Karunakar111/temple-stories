"""Gudi Kathalu Blender kit v0: flat illustrated pieces built in code, so every episode reuses the same look.
Lighting is baked into a corner colour attribute "col" (warm sun, cool shade), rendered with Workbench FLAT
plus outline, or Eevee emission (see render_setup). Colours are given in sRGB.

Pieces: primitives, swami (hero with mala, beard, optional irumudi), steps18 (eighteen golden steps and a
shrine block, illustrative), chariot (temple-shaped vehicle carrying a golden attire bundle, no idol).
Every builder returns a root Empty so the piece can be moved, scaled and animated as one."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

SUN = Vector((0.45, -0.55, 0.70)).normalized()
WARM = np.array([1.06, 0.98, 0.86])
SHADE = np.array([0.62, 0.66, 0.80])

# palette (sRGB)
SKIN = (0.62, 0.42, 0.30)
BLACK_CLOTH = (0.17, 0.17, 0.21)
HAIR = (0.08, 0.07, 0.07)
GOLD = (0.95, 0.72, 0.22)
GOLD_DARK = (0.72, 0.50, 0.16)
STONE = (0.78, 0.70, 0.60)
WOOD = (0.48, 0.30, 0.18)
CREAM = (0.95, 0.90, 0.80)
RED = (0.72, 0.16, 0.12)
SANDAL = (0.93, 0.80, 0.55)
BEAD = (0.36, 0.20, 0.12)
IRUMUDI = (0.12, 0.16, 0.34)
WHITE = (0.96, 0.95, 0.92)


def lit(base, normal):
    k = max(0.0, Vector(normal).dot(SUN))
    c = np.clip(np.array(base) * (SHADE * (1 - k) + WARM * k) * 1.05, 0, 1)
    return c ** 2.2


def scene():
    return bpy.context.scene


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    scene().collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def mesh(name, verts, faces, colour, parent=None, smooth=False):
    """colour: an sRGB tuple, or a function (face_index, normal) -> sRGB tuple."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    a = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        base = colour(p.index, p.normal) if callable(colour) else colour
        for li in p.loop_indices:
            n = me.vertices[me.loops[li].vertex_index].normal if smooth else p.normal
            a.data[li].color = (*lit(base, n), 1.0)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene().collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


# ---------- primitives (all local to their own origin) ----------
def box(name, sx, sy, sz, colour, parent=None, loc=(0, 0, 0), base_at_zero=True):
    z0 = 0 if base_at_zero else -sz / 2
    x, y = sx / 2, sy / 2
    v = [(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0),
         (-x, -y, z0 + sz), (x, -y, z0 + sz), (x, y, z0 + sz), (-x, y, z0 + sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, v, f, colour, parent)
    o.location = loc
    return o


def frustum(name, r0, r1, h, colour, parent=None, loc=(0, 0, 0), n=12, rx=None, ry=None, smooth=False):
    """Cylinder or cone (r1=0) standing on z=0. rx/ry scale an oval cross-section."""
    sx, sy = (rx or 1.0), (ry or 1.0)
    v, f = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        v.append((r0 * math.cos(a) * sx, r0 * math.sin(a) * sy, 0))
    for k in range(n):
        a = 2 * math.pi * k / n
        v.append((r1 * math.cos(a) * sx, r1 * math.sin(a) * sy, h))
    for k in range(n):
        f.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
    f.append(tuple(reversed(range(n))))
    if r1 > 1e-6:
        f.append(tuple(range(n, 2 * n)))
    o = mesh(name, v, f, colour, parent, smooth=smooth)
    o.location = loc
    return o


def sphere(name, r, colour, parent=None, loc=(0, 0, 0), seg=16, rings=10, scale=(1, 1, 1), smooth=True):
    v, f = [(0, 0, -r)], []
    for i in range(1, rings):
        t = math.pi * i / rings - math.pi / 2
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((r * math.cos(t) * math.cos(a), r * math.cos(t) * math.sin(a), r * math.sin(t)))
    v.append((0, 0, r))
    top = len(v) - 1
    for k in range(seg):
        f.append((0, 1 + (k + 1) % seg, 1 + k))
    for i in range(rings - 2):
        for k in range(seg):
            a, b = 1 + i * seg + k, 1 + i * seg + (k + 1) % seg
            f.append((a, b, b + seg, a + seg))
    last = 1 + (rings - 2) * seg
    for k in range(seg):
        f.append((last + k, last + (k + 1) % seg, top))
    o = mesh(name, v, f, colour, parent, smooth=smooth)
    o.location = loc
    o.scale = scale
    return o


def limb(name, p0, p1, r0, r1, colour, parent=None, n=12):
    """Tapered cylinder from p0 to p1 (parent space), with a round joint cap at p0."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    sphere(name + "_joint", r0, colour, parent, loc=tuple(p0), seg=10, rings=6)
    o = frustum(name, r0, r1, d.length, colour, parent, n=n, smooth=True)
    o.location = p0
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


# ---------- hero: swami ----------
def swami(name="swami", loc=(0, 0, 0), rot_z=0.0, pose="stand", irumudi=False, mala=True, height=1.0):
    """A kanni swami in black: dhoti, upper cloth, beard, sandal mark, bead mala.
    pose: stand | namaskaram (palms joined) | receive (head bowed, arms forward)."""
    root = empty(name, loc=loc)
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (height, height, height)
    # dhoti: wide tapered skirt to the ankles
    frustum(f"{name}_dhoti", 0.22, 0.17, 0.82, BLACK_CLOTH, root, loc=(0, 0, 0.06), n=18, ry=0.8, smooth=True)
    # feet
    for s in (-1, 1):
        box(f"{name}_foot{s}", 0.09, 0.2, 0.06, SKIN, root, loc=(0.08 * s, -0.04, 0))
    # torso (black upper cloth) and shoulders
    frustum(f"{name}_torso", 0.18, 0.21, 0.5, BLACK_CLOTH, root, loc=(0, 0, 0.86), n=18, ry=0.7, smooth=True)
    sphere(f"{name}_shoulders", 0.21, BLACK_CLOTH, root, loc=(0, 0, 1.36), scale=(1.15, 0.72, 0.42))
    # neck and head
    frustum(f"{name}_neck", 0.055, 0.05, 0.12, SKIN, root, loc=(0, 0, 1.4), n=8)
    head = empty(f"{name}_headpivot", root, loc=(0, 0, 1.46))
    sphere(f"{name}_head", 0.13, SKIN, head, loc=(0, 0, 0.15), scale=(0.9, 0.95, 1.1))
    sphere(f"{name}_hair", 0.132, HAIR, head, loc=(0, 0.025, 0.2), scale=(0.94, 0.98, 0.82))
    sphere(f"{name}_beard", 0.105, HAIR, head, loc=(0, -0.045, 0.05), scale=(0.92, 0.72, 0.78))
    for s in (-1, 1):
        sphere(f"{name}_eye{s}", 0.016, (0.08, 0.06, 0.05), head, loc=(0.045 * s, -0.112, 0.17), seg=8, rings=6)
        box(f"{name}_brow{s}", 0.045, 0.012, 0.01, HAIR, head, loc=(0.047 * s, -0.115, 0.198))
    frustum(f"{name}_nose", 0.018, 0.0, 0.04, SKIN, head, loc=(0, -0.118, 0.125), n=6).rotation_euler = (-1.2, 0, 0)
    # forehead sandal mark (thin bar) and kumkum dot
    box(f"{name}_sandal", 0.08, 0.01, 0.016, SANDAL, head, loc=(0, -0.118, 0.228))
    box(f"{name}_kumkum", 0.016, 0.01, 0.016, RED, head, loc=(0, -0.121, 0.212))
    # arms
    sh = {s: Vector((0.24 * s, 0, 1.33)) for s in (-1, 1)}
    if pose == "namaskaram":
        for s in (-1, 1):
            el = Vector((0.2 * s, -0.16, 1.08))
            hand = Vector((0.03 * s, -0.24, 1.18))
            limb(f"{name}_upper{s}", sh[s], el, 0.055, 0.045, BLACK_CLOTH, root)
            limb(f"{name}_fore{s}", el, hand, 0.042, 0.035, SKIN, root)
        for s in (-1, 1):
            box(f"{name}_palm{s}", 0.028, 0.06, 0.15, SKIN, root, loc=(0.014 * s, -0.25, 1.13))
    elif pose == "receive":
        for s in (-1, 1):
            el = Vector((0.24 * s, -0.12, 1.08))
            hand = Vector((0.1 * s, -0.32, 1.05))
            limb(f"{name}_upper{s}", sh[s], el, 0.055, 0.045, BLACK_CLOTH, root)
            limb(f"{name}_fore{s}", el, hand, 0.042, 0.035, SKIN, root)
        head.rotation_euler = (0.3, 0, 0)
    else:
        for s in (-1, 1):
            el = Vector((0.27 * s, 0.0, 1.04))
            hand = Vector((0.26 * s, -0.04, 0.8))
            limb(f"{name}_upper{s}", sh[s], el, 0.055, 0.045, BLACK_CLOTH, root)
            limb(f"{name}_fore{s}", el, hand, 0.042, 0.035, SKIN, root)
    # mala: beads in a drooping loop over the chest, plus a gold pendant
    if mala:
        n = 22
        for k in range(n):
            t = k / (n - 1)
            a = math.pi * (0.15 + 0.7 * t)
            x = 0.13 * math.cos(a) * -1
            y = -0.12 - 0.035 * math.sin(a)
            z = 1.38 - 0.2 * math.sin(a)
            sphere(f"{name}_bead{k}", 0.014, BEAD, root, loc=(x, y, z), seg=6, rings=4)
        sphere(f"{name}_pendant", 0.022, GOLD, root, loc=(0, -0.16, 1.16), seg=8, rings=6)
    if irumudi:
        bundle = empty(f"{name}_irumudi", root, loc=(0, 0.02, 1.71))
        for s in (-1, 1):
            sphere(f"{name}_mudi{s}", 0.1, IRUMUDI, bundle, loc=(0, 0.07 * s, 0.03), scale=(1.0, 0.9, 0.75))
        frustum(f"{name}_tie", 0.035, 0.035, 0.06, WHITE, bundle, loc=(0, 0, 0.0), n=8)
    return root


# ---------- eighteen steps and shrine (illustrative) ----------
def steps18(name="steps18", loc=(0, 0, 0), width=3.2, rise=0.22, run=0.36):
    """Eighteen gold-covered steps climbing toward +y, rails on both sides, a shrine block with a
    sloped golden roof and a flag post at the top. Illustrative massing, not a survey."""
    root = empty(name, loc=loc)
    for i in range(18):
        box(f"{name}_s{i}", width, run, rise * (i + 1), GOLD if i % 2 == 0 else GOLD_DARK, root,
            loc=(0, run * i + run / 2, 0))
    top_y, top_z = run * 18, rise * 18
    for s in (-1, 1):
        for i in range(18):
            box(f"{name}_side{s}_{i}", 0.3, run, rise * (i + 1) + 0.35, STONE, root, loc=(s * (width / 2 + 0.15), run * i + run / 2, 0))
            if i % 3 == 0:
                frustum(f"{name}_post{s}_{i}", 0.05, 0.05, 0.7, GOLD, root, loc=(s * (width / 2 + 0.15), run * i + run / 2, rise * (i + 1) + 0.35), n=8)
    # landing and shrine
    box(f"{name}_landing", width + 4, 6, top_z, STONE, root, loc=(0, top_y + 3, 0))
    box(f"{name}_shrine", 3.4, 3.4, 2.4, CREAM, root, loc=(0, top_y + 3.8, top_z))
    box(f"{name}_door", 1.0, 0.05, 1.6, WOOD, root, loc=(0, top_y + 2.08, top_z))
    roof = [(-1.9, -1.9, 0), (1.9, -1.9, 0), (1.9, 1.9, 0), (-1.9, 1.9, 0), (0, 0, 1.3)]
    r = mesh(f"{name}_roof", roof, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], GOLD, root)
    r.location = (0, top_y + 3.8, top_z + 2.2)
    sphere(f"{name}_kalasam", 0.18, GOLD, root, loc=(0, top_y + 3.8, top_z + 3.55), seg=8, rings=6)
    frustum(f"{name}_flagpost", 0.09, 0.06, 5.0, GOLD, root, loc=(2.6, top_y + 1.2, top_z), n=8)
    return root


# ---------- chariot carrying the golden attire ----------
def chariot(name="chariot", loc=(0, 0, 0), rot_z=0.0):
    """Motor chariot with a small temple-shaped cabin (sloped Kerala-style roof) carrying the golden attire
    as a folded, glinting bundle on a pedestal. No idol."""
    root = empty(name, loc=loc)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_base", 2.0, 4.0, 0.5, RED, root, loc=(0, 0, 0.45))
    for sx in (-1, 1):
        for sy in (-1.3, 1.3):
            w = frustum(f"{name}_wheel{sx}{sy}", 0.38, 0.38, 0.2, (0.15, 0.15, 0.16), root, n=14)
            w.rotation_euler = (0, math.pi / 2, 0)
            w.location = (sx * 1.0 + (0.1 if sx < 0 else -0.1), sy, 0.38)
    box(f"{name}_deck", 1.9, 3.0, 0.15, CREAM, root, loc=(0, 0.3, 0.95))
    for sx in (-1, 1):
        for sy in (-1.0, 1.4):
            frustum(f"{name}_pillar{sx}{sy}", 0.06, 0.06, 1.4, GOLD, root, loc=(sx * 0.8, sy, 1.1), n=8)
    roof = [(-1.15, -1.35, 0), (1.15, -1.35, 0), (1.15, 1.75, 0), (-1.15, 1.75, 0), (0, -0.9, 0.9), (0, 1.3, 0.9)]
    r = mesh(f"{name}_roof", roof, [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (3, 2, 1, 0)], GOLD_DARK, root)
    r.location = (0, 0, 2.5)
    sphere(f"{name}_kalasam", 0.12, GOLD, root, loc=(0, 0.2, 3.45), seg=8, rings=6)
    frustum(f"{name}_pedestal", 0.42, 0.36, 0.35, CREAM, root, loc=(0, 0.2, 1.1), n=12)
    attire = empty(f"{name}_attire", root, loc=(0, 0.2, 1.45))
    box(f"{name}_attire_fold", 0.7, 0.45, 0.22, GOLD, attire)
    box(f"{name}_attire_band", 0.72, 0.1, 0.24, (0.85, 0.28, 0.18), attire)
    for k, (dx, dy) in enumerate([(-0.4, -0.5), (0.4, -0.5), (-0.4, 0.9), (0.4, 0.9)]):
        sphere(f"{name}_garland{k}", 0.09, (0.98, 0.62, 0.12), root, loc=(dx, dy + 0.2, 1.05), seg=8, rings=5)
    return root


# ---------- render setup ----------
def render_setup(res=(810, 1440), engine=None):
    sc = scene()
    engine = engine or os.environ.get("W3D_ENGINE", "WORKBENCH")
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    if engine == "EEVEE":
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
    else:
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light, sh.color_type = "FLAT", "VERTEX"
        sh.show_cavity, sh.cavity_type = True, "WORLD"
        sh.show_object_outline, sh.object_outline_color = True, (0.22, 0.12, 0.05)
        sc.display.render_aa = "8"


def camera(loc, target, lens=35):
    sc = scene()
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    t = empty("cam_target", loc=target)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = t, "TRACK_NEGATIVE_Z", "UP_Y"
    sc.camera = cam
    return cam, t


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
