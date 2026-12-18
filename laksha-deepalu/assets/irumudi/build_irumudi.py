"""Procedural Sabarimala irumudi (two-compartment cloth bundle), reusable asset.

Local axes of the asset (root empty "Irumudi_root"):
  +Y = front (munmudi, offerings, ghee coconut), -Y = back (pinmudi, personal items)
  +X = wearer's left, Z up. Origin = centre of the contact patch on the head pad.
Units: metres. Sized for a ~8-year-old (head width ~14 cm).

Cloth colour is configurable: Irumudi_root > custom property "cloth_color" (RGB, linear).
Usage:  python3 build_irumudi.py  -> writes irumudi.blend next to this file.
"""
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 7
random.seed(SEED)

# ---------------- dimensions (child sized) ----------------
L = 0.195   # front-to-back length
W = 0.118   # width across the head (≈ 0.85 x head width)
H = 0.088   # height of the lobes
BEND_R = 0.21  # drape radius over the head curvature


def fbm(p, octaves=4):
    return noise.fractal(Vector(p), 1.0, 2.0, octaves, noise_basis='PERLIN_NEW')


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------- material ----------------
def make_material(root):
    m = bpy.data.materials.new("Irumudi_Cotton")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    col = nt.nodes.new("ShaderNodeRGB"); col.name = col.label = "ClothColor"
    col.outputs[0].default_value = (0.016, 0.016, 0.019, 1)
    # drive the colour from the root's custom property (no Python needed for evaluation)
    for i in range(3):
        fc = col.outputs[0].driver_add("default_value", i)
        d = fc.driver; d.type = 'AVERAGE'
        v = d.variables.new(); v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = root
        v.targets[0].data_path = f'["cloth_color"][{i}]'

    # subtle per-area dye variation (faded black cotton is never uniform)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nvar = nt.nodes.new("ShaderNodeTexNoise"); nvar.inputs["Scale"].default_value = 18; nvar.inputs["Detail"].default_value = 3
    mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = 'RGBA'; mixv.blend_type = 'MULTIPLY'
    mixv.inputs["Factor"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = 0.75; ramp.inputs["To Max"].default_value = 1.35
    nt.links.new(tc.outputs["Object"], nvar.inputs["Vector"])
    nt.links.new(nvar.outputs["Fac"], ramp.inputs["Value"])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(ramp.outputs["Result"], comb.inputs[k])
    nt.links.new(col.outputs[0], mixv.inputs["A"])
    nt.links.new(comb.outputs[0], mixv.inputs["B"])
    nt.links.new(mixv.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    bsdf.inputs["Sheen Weight"].default_value = 0.55
    bsdf.inputs["Sheen Roughness"].default_value = 0.45
    bsdf.inputs["Sheen Tint"].default_value = (0.75, 0.8, 0.9, 1)

    # fabric texture: fine weave grain + small creases
    weave_u = nt.nodes.new("ShaderNodeTexWave"); weave_u.inputs["Scale"].default_value = 260
    weave_u.bands_direction = 'X'
    weave_v = nt.nodes.new("ShaderNodeTexWave"); weave_v.inputs["Scale"].default_value = 260
    weave_v.bands_direction = 'Y'
    grain = nt.nodes.new("ShaderNodeTexNoise"); grain.inputs["Scale"].default_value = 900; grain.inputs["Detail"].default_value = 2
    crease = nt.nodes.new("ShaderNodeTexNoise"); crease.inputs["Scale"].default_value = 70
    crease.inputs["Detail"].default_value = 8; crease.inputs["Roughness"].default_value = 0.65
    for t in (weave_u, weave_v, grain, crease):
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
    add1 = nt.nodes.new("ShaderNodeMath"); add1.operation = 'ADD'
    nt.links.new(weave_u.outputs["Fac"], add1.inputs[0]); nt.links.new(weave_v.outputs["Fac"], add1.inputs[1])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.015; b1.inputs["Distance"].default_value = 0.0004
    nt.links.new(add1.outputs[0], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.05; b2.inputs["Distance"].default_value = 0.0004
    nt.links.new(grain.outputs["Fac"], b2.inputs["Height"]); nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    b3 = nt.nodes.new("ShaderNodeBump"); b3.inputs["Strength"].default_value = 0.14; b3.inputs["Distance"].default_value = 0.0015
    nt.links.new(crease.outputs["Fac"], b3.inputs["Height"]); nt.links.new(b2.outputs["Normal"], b3.inputs["Normal"])
    nt.links.new(b3.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m


# ---------------- geometry helpers ----------------
def mesh_from_bm(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def body_mesh():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=96, radius=1.0)
    a, b, c = W / 2, L / 2, H / 2
    rng = np.random.default_rng(SEED)
    phase = rng.uniform(0, 6.28, 4)
    for v in bm.verts:
        px, py, pz = v.co
        # fuller, bag-like ends instead of an egg
        y = math.copysign(abs(py) ** 0.72, py) * b
        t = y / b                       # -1 back .. +1 front
        front = t > 0
        # lobes: front holds the coconut (rounder, taller), back is softer and slumps sideways
        lobe_h = 1.0 + (0.10 if front else -0.06) * min(1, abs(t) * 1.6)
        lobe_w = 1.0 + (0.00 if front else 0.07) * min(1, abs(t) * 1.6)
        x = px * a * lobe_w
        z = pz * c * lobe_h + c        # base sits at z≈0
        if not front:
            x += 0.006 * abs(t) ** 1.5  # back lobe slumps to one side
        # flatten the underside where it rests on the pad
        if z < 0.32 * c:
            z = 0.32 * c - (0.32 * c - z) * 0.42
        top = max(0.0, pz)              # 0 at equator .. 1 on top
        # waist: the tied mouth pulls the top cloth in at the centre
        g = math.exp(-(t / 0.24) ** 2)
        prof = 1.0 - 0.13 * g             # whole cross-section narrows at the tie
        x *= prof * (1.0 - 0.22 * g * (0.3 + 0.7 * top))
        z = (z - 0.32 * c) * (1.0 - 0.10 * g) + 0.32 * c
        z -= 0.36 * c * g * top ** 1.2
        # gathered folds radiating from the knot
        psi = math.atan2(x / a, t)
        d = math.sqrt((x / a) ** 2 + t ** 2)
        warp = 0.9 * fbm((px * 2.1 + 3, py * 2.1, pz * 2.1), 3)
        s = math.sin(6 * psi + warp + phase[0])
        ridge = s
        amp = 0.0075 * math.exp(-d * 2.2) * (0.45 + 0.55 * top) * (0.7 + 0.6 * abs(fbm((px * 2, py * 2 + 7, pz * 2), 2)))
        n = Vector((x / a ** 2, y / b ** 2, (z - c) / c ** 2)).normalized()
        disp = amp * ridge
        # slack wrinkles across the lobes + lumpy contents
        disp += 0.0007 * fbm((px * 1.6, py * 1.6, pz * 1.6 + 11), 2)
        # long soft creases running along the bag's length on the sides
        disp += 0.0 * math.sin(7 * pz + 3 * fbm((px * 2, py * 1.2 + 1, pz * 2), 2) + phase[1]) * (1 - top) * (1 - g)
        for k_, (ang0, wdt, dep) in enumerate(((0.50, 0.07, 0.0075), (-0.80, 0.06, 0.0060), (1.25, 0.09, 0.0045), (2.40, 0.08, 0.0068), (-2.55, 0.07, 0.0055), (-1.75, 0.10, 0.0040))):
            dang = math.atan2(math.sin(psi - ang0), math.cos(psi - ang0))
            fall = math.exp(-((d - 0.60) / 0.40) ** 2) * (0.6 + 0.4 * abs(fbm((px * 1.3 + k_, py * 1.3, pz), 2)) * 2)
            disp -= dep * math.exp(-(dang / wdt) ** 2) * fall
        x += n.x * disp; y += n.y * disp; z += n.z * disp
        # drape over the head's curvature
        z -= (y * y) / (2 * BEND_R)
        v.co = (x, y, z)
    ob = mesh_from_bm("Irumudi_Body", bm)
    ob.data.shade_smooth()
    sub = ob.modifiers.new("Subsurf", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    return ob


def top_z_at_centre(body):
    me = body.data
    co = np.array([v.co[:] for v in me.vertices])
    sel = (np.abs(co[:, 0]) < 0.006) & (np.abs(co[:, 1]) < 0.006)
    return float(co[sel, 2].max())


def lumpy_sphere(name, r, scale, seed, amp=0.18, freq=3.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=r)
    for v in bm.verts:
        p = v.co / r
        k = 1 + amp * fbm((p.x * freq + seed, p.y * freq, p.z * freq), 3)
        k += 0.10 * math.sin(9 * math.atan2(p.y, p.x) + seed) * max(0, 1 - abs(p.z))
        v.co = Vector((p.x * scale[0], p.y * scale[1], p.z * scale[2])) * r * k
    ob = mesh_from_bm(name, bm); ob.data.shade_smooth()
    return ob


def gathered_neck(name, h, r0, r1, seed):
    bm = bmesh.new()
    seg, rings = 48, 16
    verts = []
    for j in range(rings + 1):
        u = j / rings
        row = []
        for i in range(seg):
            ang = 2 * math.pi * i / seg
            r = r0 + (r1 - r0) * u
            r *= 1 + 0.16 * math.sin(10 * ang + 2.2 * fbm((math.cos(ang) * 2 + seed, math.sin(ang) * 2, u * 2), 2))
            row.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), h * u)))
        verts.append(row)
    for j in range(rings):
        for i in range(seg):
            bm.faces.new((verts[j][i], verts[j][(i + 1) % seg], verts[j + 1][(i + 1) % seg], verts[j + 1][i]))
    ob = mesh_from_bm(name, bm); ob.data.shade_smooth()
    return ob


def tie_band(name, R, r, seed):
    bm = bmesh.new()
    seg, sides = 64, 16
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for k in range(sides):
            b = 2 * math.pi * k / sides
            rr = r * (1 + 0.25 * fbm((math.cos(a) * 3 + seed, math.sin(a) * 3, b), 2))
            cx = (R + rr * math.cos(b)) * math.cos(a)
            cy = (R + rr * math.cos(b)) * math.sin(a)
            cz = rr * math.sin(b) * 0.8 + 0.0015 * math.sin(a * 2 + seed)
            row.append(bm.verts.new((cx, cy, cz)))
        rows.append(row)
    for i in range(seg):
        for k in range(sides):
            bm.faces.new((rows[i][k], rows[(i + 1) % seg][k], rows[(i + 1) % seg][(k + 1) % sides], rows[i][(k + 1) % sides]))
    ob = mesh_from_bm(name, bm); ob.data.shade_smooth()
    return ob


def cloth_end(name, length, width, yaw, droop, twist, seed):
    """A loose cloth end sticking out of the knot: thin, curved, with folds."""
    bm = bmesh.new()
    nu, nv = 24, 10
    grid = []
    for j in range(nu + 1):
        u = j / nu
        row = []
        for i in range(nv + 1):
            v = (i / nv - 0.5)
            w = width * (1 - 0.35 * u) * (1 + 0.15 * fbm((u * 3 + seed, v * 3, 0), 2))
            x = u * length
            y = v * w
            # cup across the width + flutter
            z = -droop * u ** 1.6 + (v * v) * 0.010 * (1 - 0.4 * u)
            z += 0.0022 * math.sin(v * 9 + u * 5 + seed) * u
            # twist along length
            ca, sa = math.cos(twist * u), math.sin(twist * u)
            y, z = y * ca - z * sa * 0.3, y * sa * 0.3 + z * ca
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(nu):
        for i in range(nv):
            bm.faces.new((grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]))
    ob = mesh_from_bm(name, bm); ob.data.shade_smooth()
    sol = ob.modifiers.new("Thickness", 'SOLIDIFY'); sol.thickness = 0.0016; sol.offset = 0
    sub = ob.modifiers.new("Subsurf", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    ob.rotation_euler = (0, 0, yaw)
    return ob



def ruffled_crown(name, h, r0, seed):
    """Gathered cloth above the tie: flares out in irregular ruffles, like a tied sack mouth."""
    bm = bmesh.new()
    seg, rings = 96, 18
    rows = []
    for j in range(rings + 1):
        u = j / rings
        row = []
        for i in range(seg):
            ang = 2 * math.pi * i / seg
            nz = fbm((math.cos(ang) * 1.5 + seed, math.sin(ang) * 1.5, 0.3), 3)
            r = r0 * (1 + 0.85 * u ** 1.4 * (0.75 + 0.5 * (nz + 0.5)))
            r *= 1 + 0.10 * u ** 0.8 * math.sin(7 * ang + 2.0 * nz)
            z = h * u - 0.55 * h * u ** 2.2 * (0.6 + 0.8 * (fbm((math.cos(ang) * 2, math.sin(ang) * 2 + seed, 1), 2) + 0.5))
            z += 0.0015 * u * math.sin(5 * ang + 3 * nz)
            row.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
        rows.append(row)
    for j in range(rings):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i]))
    ob = mesh_from_bm(name, bm); ob.data.shade_smooth()
    sol = ob.modifiers.new("Thickness", 'SOLIDIFY'); sol.thickness = 0.0016; sol.offset = 0
    sub = ob.modifiers.new("Subsurf", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    return ob

def build(color=(0.016, 0.016, 0.019)):
    root = bpy.data.objects.new("Irumudi_root", None)
    bpy.context.scene.collection.objects.link(root)
    root["cloth_color"] = list(color)
    ui = root.id_properties_ui("cloth_color")
    ui.update(subtype='COLOR', min=0.0, max=1.0, description="Irumudi cloth colour (linear RGB). Black by default; red/saffron variants for Kanni swami if confirmed.")
    mat = make_material(root)

    body = body_mesh()
    zt = top_z_at_centre(body)
    neck = gathered_neck("Irumudi_Neck", 0.020, 0.019, 0.0118, seed=2.0)
    neck.location = (0.0, 0.0, zt - 0.006)
    band = tie_band("Irumudi_Tie", 0.0140, 0.0046, seed=4.0)
    band.location = (0.0, 0.0, zt + 0.011); band.rotation_euler = (0.12, -0.08, 0.4)
    crown = ruffled_crown("Irumudi_Crown", 0.014, 0.0105, seed=3.3)
    crown.location = (0.0, 0.0, zt + 0.011); crown.rotation_euler = (0.10, -0.12, 0.3)

    coll = bpy.data.collections.new("Irumudi")
    bpy.context.scene.collection.children.link(coll)
    for ob in (root, body, neck, band, crown):
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
        if ob is not root:
            ob.parent = root
            ob.data.materials.append(mat)
    return root, coll


if __name__ == "__main__":
    clear_scene()
    root, coll = build()
    try:
        coll.asset_mark()
        coll.asset_data.description = "Kanne Swami irumudi kettu: two-compartment cloth bundle, front-to-back, centre knot. Colour: Irumudi_root['cloth_color']."
    except Exception as e:
        print("asset mark skipped:", e)
    out = os.path.join(HERE, "irumudi.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("saved", out)
