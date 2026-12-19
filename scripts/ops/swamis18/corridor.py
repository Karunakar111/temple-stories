"""18 Swamis corridor, proof of concept: three stations (Kanne, Katti, Ganta) on one jungle path.
Blender owns the camera, path, torans, pedestals, objects and boards (Telugu masks made in code).

Usage: python corridor.py FIRST LAST     env: W3D_ROOT (output dir), VARIANT (A or D),
       W3D_SAMPLES, W3D_RES (e.g. 1080x1920), W3D_PREVIEW=1 for a quick local still.
A: pure Blender, Poly Haven CC0 plants and textures fetched on the runner.
D: same world, Muse Image 2 jungle backdrop and foliage cards; the pilgrim is composited later at a
   fixed screen position (the camera follows him at a fixed distance); a hidden stand-in casts his shadow.
Falls back to procedural materials when Poly Haven cannot be reached (local tests)."""
import json
import math
import os
import random
import sys
import urllib.request

import bpy  # noqa: I001 (bpy must load before bmesh)
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ASSETS = os.path.join(ROOT, "assets", "swamis18")
OUT = os.environ.get("W3D_ROOT", "/tmp/w3d")
VARIANT = os.environ.get("VARIANT", "A")
FPS = 30
SPEED = 1.15          # m/s, matched to the pilgrim's stride in the Muse clip
LEAD = 3.2            # pilgrim distance ahead of the camera (variant D)
CURVE = 0.035 if os.environ.get("VARIANT") == "D2" else 0.05   # path bends right: x = CURVE * (y - 1)^2
CACHE = os.environ.get("PH_CACHE", "/tmp/phcache")
random.seed(18)


def path_x(y):
    """The path bends steadily to the right, so the next station always shows beside the current one."""
    return CURVE * (y - 1.0) ** 2 if y > 1.0 else 0.0


def slope(y):
    return 2 * CURVE * (y - 1.0) if y > 1.0 else 0.0


_ARC = []


def _arc_table():
    y, s = -12.0, 0.0
    while y < 40:
        _ARC.append((s, y))
        dy = 0.01
        s += dy * math.sqrt(1 + slope(y) ** 2)
        y += dy


def y_at(s0):
    """y of the point at arc length s0 along the path (arc 0 at y = -12)."""
    if not _ARC:
        _arc_table()
    lo, hi = 0, len(_ARC) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if _ARC[m][0] < s0:
            lo = m
        else:
            hi = m
    return _ARC[lo][1]


def arc_of(y0):
    if not _ARC:
        _arc_table()
    for s_, y in _ARC:
        if y >= y0:
            return s_
    return _ARC[-1][0]


# D2 camera: push, settle, push. Speed dips to 0.35 m/s at each station and peaks at 2.05 m/s between them.
D2_FRAMES = 285                 # 9.5 s of corridor
D2_PERIOD, D2_T0, D2_SETTLE = 3.0, 0.9, 4.0   # s per station, first settle time, camera distance before the gate at settle
D2_LEAD, D2_WALK = 2.6, 1.15


def cam_arc_d2(t):
    a = 0.85 * D2_PERIOD / (2 * math.pi)
    return arc_of(0.0) + 1.2 * t - a * (math.sin(2 * math.pi * (t - D2_T0) / D2_PERIOD) - math.sin(-2 * math.pi * D2_T0 / D2_PERIOD))


if os.environ.get("VARIANT") == "D2":
    GATE_Y = [y_at(cam_arc_d2(D2_T0 + D2_PERIOD * k) + D2_SETTLE) for k in range(5)]
else:
    GATE_Y = [4.0, 6.6, 9.2, 11.8, 14.4]
GATES = [(path_x(y), y) for y in GATE_Y]   # (x, y) of each toran centre


# ---------------------------------------------------------------- Poly Haven (CC0)
_PH_OK = None


def _get(url, dest=None):
    req = urllib.request.Request(url, headers={"User-Agent": "gudikathalu-render/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(data)
        return dest
    return data


def ph_online():
    global _PH_OK
    if _PH_OK is None:
        try:
            _get("https://api.polyhaven.com/info/dark_wood")
            _PH_OK = True
        except Exception as e:
            print("Poly Haven offline, procedural fallback:", e)
            _PH_OK = False
    return _PH_OK


def ph_list(kind, cat=None):
    key = os.path.join(CACHE, f"list-{kind}-{cat}.json")
    if os.path.exists(key):
        return json.load(open(key))
    url = f"https://api.polyhaven.com/assets?t={kind}" + (f"&c={cat}" if cat else "")
    d = json.loads(_get(url))
    os.makedirs(CACHE, exist_ok=True)
    json.dump(d, open(key, "w"))
    return d


def ph_texture(asset, res="2k"):
    """Returns dict of local paths: diff, nor, rough, disp (whichever exist)."""
    if not ph_online():
        return None
    try:
        files = json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))
        out = {}
        for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")):
            if key in files:
                r = files[key].get(res) or files[key].get("1k")
                f = r.get("jpg") or r.get("png")
                dest = os.path.join(CACHE, asset, os.path.basename(f["url"]))
                if not os.path.exists(dest):
                    _get(f["url"], dest)
                out[name] = dest
        return out or None
    except Exception as e:
        print("texture failed", asset, e)
        return None


def ph_hdri(asset, res="2k"):
    if not ph_online():
        return None
    try:
        files = json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))
        f = files["hdri"][res]["hdr"]
        dest = os.path.join(CACHE, asset, os.path.basename(f["url"]))
        if not os.path.exists(dest):
            _get(f["url"], dest)
        return dest
    except Exception as e:
        print("hdri failed", asset, e)
        return None


def ph_model(asset, res="1k"):
    """Appends the model's objects into a hidden collection; returns the collection or None."""
    if not ph_online():
        return None
    try:
        files = json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))
        b = files["blend"][res]["blend"]
        base = os.path.join(CACHE, asset)
        dest = os.path.join(base, os.path.basename(b["url"]))
        if not os.path.exists(dest):
            _get(b["url"], dest)
            for rel, inc in b.get("include", {}).items():
                _get(inc["url"], os.path.join(base, rel))
        with bpy.data.libraries.load(dest, link=False) as (src, dst):
            dst.objects = list(src.objects)
        col = bpy.data.collections.new("ph_" + asset)
        for o in dst.objects:
            if o is not None and o.type == "MESH":
                col.objects.link(o)
        if not col.objects:
            return None
        # normalise: put lowest point at z=0, centre on origin
        return col
    except Exception as e:
        print("model failed", asset, e)
        return None


def ph_find(kind, words, avoid=(), cat=None, limit=6):
    if not ph_online():
        return []
    try:
        ids = list(ph_list(kind, cat).keys())
    except Exception as e:
        print("list failed", e)
        return []
    hits = []
    for w in words:
        for i in ids:
            if w in i and i not in hits and not any(a in i for a in avoid):
                hits.append(i)
    return hits[:limit]


# ---------------------------------------------------------------- materials
def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    return m, nt, bsdf


def mat_pbr(name, asset, scale=1.0, tint=None, fallback=(0.5, 0.5, 0.5), rough=0.7, bump=0.3):
    m, nt, b = node_mat(name)
    tex = ph_texture(asset) if asset else None
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(coord.outputs["UV"], mp.inputs["Vector"])
    if tex and "diff" in tex:
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(tex["diff"])
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
        col = im.outputs["Color"]
        if tint:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(col, mix.inputs[6])
            mix.inputs[7].default_value = (*tint, 1)
            col = mix.outputs[2]
        nt.links.new(col, b.inputs["Base Color"])
        if "rough" in tex:
            r = nt.nodes.new("ShaderNodeTexImage")
            r.image = bpy.data.images.load(tex["rough"])
            r.image.colorspace_settings.name = "Non-Color"
            nt.links.new(mp.outputs["Vector"], r.inputs["Vector"])
            nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
        if "nor" in tex:
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(tex["nor"])
            n.image.colorspace_settings.name = "Non-Color"
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
            nt.links.new(n.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    else:
        # procedural fallback: noise-varied colour with bump
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.0 * scale
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        base = tint or fallback
        ramp.color_ramp.elements[0].color = (*[c * 0.6 for c in base], 1)
        ramp.color_ramp.elements[1].color = (*base, 1)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(noise.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_metal(name, col, rough=0.25, patina=0.35):
    m, nt, b = node_mat(name)
    b.inputs["Metallic"].default_value = 1.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * (1 - patina) for c in col], 1)
    ramp.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough * 0.6
    rr.inputs["To Max"].default_value = rough * 1.5
    nt.links.new(noise.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_plain(name, col, rough=0.6, emit=0.0, emit_col=None, sss=0.0):
    m, nt, b = node_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def mat_board(name, mask_path, wood_mat_asset, glow=0.0):
    """Maroon carved wood with raised gold letters from a code-made mask. glow lifts the gold so it reads on a phone."""
    m, nt, b = node_mat(name)
    tex = ph_texture(wood_mat_asset) if wood_mat_asset else None
    mask = nt.nodes.new("ShaderNodeTexImage")
    mask.image = bpy.data.images.load(mask_path)
    mask.image.colorspace_settings.name = "Non-Color"
    maroon = (0.16, 0.025, 0.02)
    gold = (1.0, 0.70, 0.26)
    if tex and "diff" in tex:
        wi = nt.nodes.new("ShaderNodeTexImage")
        wi.image = bpy.data.images.load(tex["diff"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0
        nt.links.new(wi.outputs["Color"], tint.inputs[6])
        tint.inputs[7].default_value = (0.75, 0.16, 0.12, 1)
        wood = tint.outputs[2]
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*maroon, 1)
        wood = rgb.outputs[0]
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mask.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(wood, mix.inputs[6])
    mix.inputs[7].default_value = (*gold, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(mask.outputs["Color"], b.inputs["Metallic"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.55
    rr.inputs["To Max"].default_value = 0.2
    nt.links.new(mask.outputs["Color"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.9
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(mask.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if glow:
        b.inputs["Emission Color"].default_value = (1.0, 0.74, 0.32, 1)
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = glow
        nt.links.new(mask.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


def mat_cutout(name, path, emit=0.0):
    m, nt, b = node_mat(name)
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(path)
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.15
    if emit:
        nt.links.new(im.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ---------------------------------------------------------------- geometry helpers
def link(obj, col=None):
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def obj_from_bm(name, bm, mat=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def box(name, size, loc, mat, bevel=0.0, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = obj_from_bm(name, bm, mat, smooth=False, parent=parent)
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    uv_cube(o)
    return o


def uv_cube(o, scale=1.0):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co * scale
            if ax == 0:
                uv[li].uv = (v.y, v.z)
            elif ax == 1:
                uv[li].uv = (v.x, v.z)
            else:
                uv[li].uv = (v.x, v.y)


def lathe(name, prof, mat, seg=48, parent=None, loc=(0, 0, 0), caps=True):
    """prof: list of (radius, z) from bottom to top. Closed ends."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    if prof[0][0] > 0 and caps:
        bm.faces.new(list(reversed(rings[0])))
    if prof[-1][0] > 0 and caps:
        bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat, parent=parent)
    o.location = loc
    return o


def spheres(name, pts, radius, mat, parent=None, subdiv=2, scale=(1, 1, 1)):
    bm = bmesh.new()
    for p in pts:
        m = Matrix.Translation(Vector(p)) @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius, matrix=m)
    return obj_from_bm(name, bm, mat, parent=parent)


def plane(name, w, h, mat, parent=None):
    """w x h quad in the XY plane centred on the origin, UVs 0..1."""
    bm = bmesh.new()
    vs = [bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    return obj_from_bm(name, bm, mat, smooth=False, parent=parent)


def catenary(p0, p1, sag, n):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        p = Vector(p0).lerp(Vector(p1), t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(tuple(p))
    return pts


# ---------------------------------------------------------------- set pieces
class Mats:
    pass


def make_mats():
    M = Mats()
    M.stone = mat_pbr("path_stone", "cobblestone_large_01", scale=0.5, fallback=(0.42, 0.40, 0.36))
    M.ground = mat_pbr("forest_floor", (ph_find("textures", ["forest_floor", "forest_leaves", "brown_mud_leaves", "forrest_ground"]) or [None])[0],
                       scale=0.35, fallback=(0.18, 0.14, 0.08))
    M.teak = mat_pbr("teak", "dark_wood", scale=1.0, tint=(0.55, 0.36, 0.26), fallback=(0.20, 0.11, 0.06), rough=0.55)
    M.roof = mat_pbr("clay_tiles", "clay_roof_tiles", scale=1.0, fallback=(0.55, 0.20, 0.10))
    M.bark = mat_pbr("bark", (ph_find("textures", ["bark_brown_02", "tree_bark_03", "bark_brown_01", "bark"]) or [None])[0],
                     scale=0.6, fallback=(0.20, 0.16, 0.12))
    M.granite = mat_pbr("plinth", "granite_tile", scale=1.0, fallback=(0.30, 0.29, 0.28), rough=0.5)
    M.gold = mat_metal("gold", (1.0, 0.72, 0.30), rough=0.22, patina=0.25)
    M.brass = mat_metal("brass", (0.92, 0.66, 0.30), rough=0.32, patina=0.45)
    M.bronze = mat_metal("bronze", (0.78, 0.48, 0.26), rough=0.35, patina=0.5)
    M.steel = mat_metal("steel", (0.85, 0.86, 0.88), rough=0.14, patina=0.15)
    M.velvet_red = mat_plain("velvet_red", (0.35, 0.02, 0.03), rough=0.85)
    M.velvet_green = mat_plain("velvet_green", (0.02, 0.18, 0.06), rough=0.85)
    M.marigold = mat_plain("marigold", (1.0, 0.38, 0.02), rough=0.8, sss=0.3)
    M.marigold_y = mat_plain("marigold_y", (1.0, 0.62, 0.03), rough=0.8, sss=0.3)
    M.leaf = mat_plain("mango_leaf", (0.05, 0.20, 0.03), rough=0.5, sss=0.2)
    M.jasmine = mat_plain("jasmine", (0.95, 0.94, 0.88), rough=0.7, sss=0.4)
    M.bead_red = mat_plain("bead_red", (0.55, 0.02, 0.03), rough=0.3)
    M.shaft = mat_plain("arrow_shaft", (0.45, 0.30, 0.16), rough=0.6)
    M.feather = mat_plain("feather", (0.92, 0.90, 0.84), rough=0.9, sss=0.3)
    M.earth = mat_plain("earth", (0.10, 0.06, 0.03), rough=0.95)
    M.flame = mat_plain("flame", (1.0, 0.5, 0.12), emit=40.0, emit_col=(1.0, 0.55, 0.15))
    M.oil = mat_plain("ghee", (0.7, 0.5, 0.1), rough=0.1)
    return M


def toran(i, gx, gy, M, name_mask, num_mask):
    root = bpy.data.objects.new(f"toran{i}", None)
    link(root)
    root.location = (gx, gy, 0)
    # slight yaw to follow the path
    root.rotation_euler = (0, 0, -math.atan(slope(gy)))
    root.scale = (1.12, 1.12, 1.12)
    W = 2.9
    for s in (-1, 1):
        x = s * W / 2
        box(f"t{i}_base{s}", (0.46, 0.46, 0.34), (x, 0, 0.17), M.granite, 0.02, root)
        p = lathe(f"t{i}_post{s}", [(0.15, 0.34), (0.15, 0.5), (0.18, 0.55), (0.18, 0.62), (0.13, 0.7), (0.13, 1.6), (0.165, 1.65),
                                   (0.165, 1.72), (0.13, 1.78), (0.13, 2.7), (0.17, 2.76), (0.17, 2.84), (0.19, 2.9), (0.19, 2.95)],
                  M.teak, seg=8, parent=root, loc=(x, 0, 0))
        md = p.modifiers.new("bevel", "BEVEL")
        md.width = 0.01
        uv_cyl(p)
        # jasmine strand with red beads hanging inside each post
        pts = [(x - s * 0.22, -0.12, 2.82 - k * 0.045) for k in range(18)]
        spheres(f"t{i}_jas{s}", [p for k, p in enumerate(pts) if k % 6 != 5], 0.018, M.jasmine, root, 1)
        spheres(f"t{i}_jbead{s}", [p for k, p in enumerate(pts) if k % 6 == 5], 0.022, M.bead_red, root, 1)
    beam = box(f"t{i}_beam", (W + 0.7, 0.3, 0.26), (0, 0, 3.08), M.teak, 0.03, root)
    box(f"t{i}_beam2", (W + 0.4, 0.24, 0.12), (0, 0, 2.9), M.teak, 0.02, root)
    # gable roof of clay tiles
    bm = bmesh.new()
    L, D, H = W + 1.2, 0.75, 0.48
    v = [bm.verts.new(c) for c in [(-L / 2, -D, 0), (L / 2, -D, 0), (L / 2, 0, H), (-L / 2, 0, H), (-L / 2, D, 0), (L / 2, D, 0)]]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[3], v[2], v[5], v[4]))
    r = obj_from_bm(f"t{i}_roof", bm, M.roof, smooth=False, parent=root)
    r.location = (0, 0, 3.2)
    sd = r.modifiers.new("solid", "SOLIDIFY")
    sd.thickness = 0.06
    uv_planar_slope(r)
    box(f"t{i}_ridge", (L, 0.09, 0.09), (0, 0, 3.2 + H + 0.02), M.roof, 0.02, root)
    # board hanging under the beam on short chains
    bw, bh = 1.95, 0.63
    bz = 2.42
    box(f"t{i}_panel", (bw + 0.16, 0.07, bh + 0.16), (0, 0, bz), M.teak, 0.015, root)
    for s in (-1, 1):
        box(f"t{i}_chain{s}", (0.012, 0.012, 0.17), (s * bw * 0.4, 0, bz + bh / 2 + 0.13), M.brass, 0, root)
        box(f"t{i}_fv{s}", (0.06, 0.05, bh + 0.12), (s * (bw / 2 + 0.03), -0.045, bz), M.gold, 0.012, root)
    for s in (-1, 1):
        box(f"t{i}_fh{s}", (bw + 0.12, 0.05, 0.06), (0, -0.045, bz + s * (bh / 2 + 0.03)), M.gold, 0.012, root)
    face = plane(f"t{i}_face", bw, bh, mat_board(f"board{i}", name_mask, "dark_wood", 1.1 if VARIANT == "D2" else 0.0), root)
    face.rotation_euler = (math.pi / 2, 0, 0)
    face.location = (0, -0.041, bz)
    # number roundel on the beam front
    disc = lathe(f"t{i}_roundel", [(0.0, 0), (0.2, 0), (0.2, 0.035), (0.0, 0.035)], M.gold, 48, root)
    disc.rotation_euler = (math.pi / 2, 0, 0)
    disc.location = (0, -0.16, 3.1)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=0.165, segments=48)
    num = obj_from_bm(f"t{i}_num", bm, mat_board(f"num{i}", num_mask, None, 1.4 if VARIANT == "D2" else 0.0), smooth=False, parent=root)
    num.rotation_euler = (math.pi / 2, 0, 0)
    num.location = (0, -0.196, 3.1)
    uv_unit(num, circle=True)
    if VARIANT == "D2":                     # bigger medallion with a raised gold ring, and a warm light on board and medallion
        for o in (disc, num):
            o.scale = (1.45, 1.45, 1.45)
            o.location.z = 2.98
        num.location.y = -0.216
        ring = lathe(f"t{i}_ring", [(0.255, 0.0), (0.29, 0.0), (0.29, 0.03), (0.255, 0.03), (0.255, 0.0)], M.gold, 64, root, caps=False)
        ring.rotation_euler = (math.pi / 2, 0, 0)
        ring.location = (0, -0.205, 2.98)
        li = bpy.data.lights.new(f"boardlight{i}", "AREA")
        li.shape = "RECTANGLE"
        li.size, li.size_y = 2.2, 0.8
        li.energy = 32.0
        li.color = (1.0, 0.86, 0.66)
        lo = link(bpy.data.objects.new(f"boardlight{i}", li))
        lo.parent = root
        lo.location = (0, -1.4, 2.05)
        lo.rotation_euler = Vector((0, 1.4, 0.75)).to_track_quat("-Z", "Y").to_euler()
        lo.visible_camera = False
    # marigold garlands and mango leaf fringe across the beam front
    for k, (sag, mat) in enumerate(((0.28, M.marigold), (0.16, M.marigold_y))):
        pts = catenary((-W / 2 - 0.1, -0.2 - k * 0.03, 2.98), (W / 2 + 0.1, -0.2 - k * 0.03, 2.98), sag, 70)
        spheres(f"t{i}_mg{k}", pts, 0.042 - 0.006 * k, mat, root, 2, (1, 1, 0.8))
    for s in (-1, 1):
        pts = [(s * (W / 2 + 0.05), -0.2, 2.98 - k * 0.07) for k in range(10)]
        spheres(f"t{i}_mgv{s}", pts, 0.04, M.marigold, root, 2, (1, 1, 0.8))
    bm = bmesh.new()
    n = 26
    for k in range(n):
        x = -W / 2 - 0.25 + (W + 0.5) * k / (n - 1)
        a = bm.verts.new((x - 0.035, -0.17, 2.97))
        b = bm.verts.new((x + 0.035, -0.17, 2.97))
        c = bm.verts.new((x + 0.012, -0.19, 2.80))
        d = bm.verts.new((x, -0.2, 2.74))
        e = bm.verts.new((x - 0.012, -0.19, 2.80))
        bm.faces.new((a, b, c, d, e))
    lf = obj_from_bm(f"t{i}_leaves", bm, M.leaf, smooth=False, parent=root)
    lf.modifiers.new("solid", "SOLIDIFY").thickness = 0.003
    return root


def uv_unit(o, circle=False):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for li, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co
        uv[li].uv = ((v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0))


def uv_cyl(o):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for li, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co
        uv[li].uv = ((math.atan2(v.y, v.x) / math.pi + 1) * 0.5, v.z * 0.5)


def uv_planar_slope(o):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for li, l in enumerate(me.loops):
        v = me.vertices[me.loops[li].vertex_index].co
        uv[li].uv = (v.x * 0.8, (abs(v.y) + v.z) * 0.8)


def pedestal(name, loc, M, cloth):
    root = bpy.data.objects.new(name, None)
    link(root)
    root.location = loc
    box(name + "_plinth", (0.78, 0.78, 0.42), (0, 0, 0.21), M.granite, 0.02, root)
    lathe(name + "_skirt", [(0.34, 0.42), (0.36, 0.5), (0.33, 0.78), (0.0, 0.78)], cloth, 48, root)
    g = lathe(name + "_tiers", [(0.30, 0.78), (0.30, 0.83), (0.25, 0.85), (0.25, 0.9), (0.18, 0.92), (0.13, 1.0), (0.13, 1.05),
                                (0.2, 1.1), (0.26, 1.13), (0.26, 1.17), (0.0, 1.17)], M.gold, 64, root)
    spheres(name + "_lotus", [(0.27 * math.cos(a * math.pi / 8), 0.27 * math.sin(a * math.pi / 8), 1.17) for a in range(16)],
            0.03, M.gold, root, 1, (1, 1, 1.6))
    return root


def arrows(root, M):
    urn = lathe("urn", [(0.0, 0), (0.09, 0), (0.15, 0.08), (0.16, 0.16), (0.11, 0.24), (0.1, 0.3), (0.14, 0.34), (0.14, 0.36),
                        (0.12, 0.36), (0.0, 0.33)], M.brass, 48, root, (0, 0, 1.17))
    lathe("urn_earth", [(0.0, 0.335), (0.12, 0.335), (0.0, 0.345)], M.earth, 32, root, (0, 0, 1.17))
    rnd = random.Random(1)
    for k in range(7):
        a = 2 * math.pi * k / 7
        tilt = 0.12 + rnd.random() * 0.08
        arm = bpy.data.objects.new(f"arrow{k}", None)
        link(arm)
        arm.parent = root
        arm.location = (0.03 * math.cos(a), 0.03 * math.sin(a), 1.5)
        arm.rotation_euler = (tilt * math.sin(a), -tilt * math.cos(a), rnd.random() * 6)
        lathe(f"shaft{k}", [(0.0, -0.1), (0.008, -0.1), (0.008, 0.95), (0.0, 0.95)], M.shaft, 8, arm)
        h = lathe(f"head{k}", [(0.0, 0.93), (0.022, 0.95), (0.026, 0.99), (0.0, 1.08)], M.steel, 4, arm)
        h.scale = (1, 0.25, 1)
        bm = bmesh.new()
        for f in range(3):
            ang = 2 * math.pi * f / 3
            c, s = math.cos(ang), math.sin(ang)
            vs = [bm.verts.new((c * r, s * r, z)) for r, z in ((0.006, 0.02), (0.006, 0.16), (0.03, 0.13), (0.03, 0.05))]
            bm.faces.new(vs)
        obj_from_bm(f"fletch{k}", bm, M.feather, False, arm)


def sword(root, M):
    arm = bpy.data.objects.new("sword", None)
    link(arm)
    arm.parent = root
    arm.location = (0, 0, 1.17)
    lathe("sw_stand", [(0.0, 0), (0.07, 0), (0.05, 0.05), (0.03, 0.1), (0.045, 0.14), (0.0, 0.14)], M.gold, 32, arm)
    lathe("sw_pommel", [(0.0, 0.14), (0.035, 0.16), (0.03, 0.19), (0.0, 0.2)], M.gold, 24, arm)
    lathe("sw_grip", [(0.0, 0.19), (0.018, 0.19), (0.016, 0.33), (0.0, 0.33)], M.velvet_red, 16, arm)
    box("sw_guard", (0.24, 0.035, 0.035), (0, 0, 0.345), M.gold, 0.01, arm)
    spheres("sw_guard_ends", [(-0.13, 0, 0.345), (0.13, 0, 0.345), (0, 0, 0.375)], 0.022, M.gold, arm, 2)
    # curved blade (katti): widening towards a curved tip
    bm = bmesh.new()
    N = 40
    L = 0.78
    front, back = [], []
    for k in range(N + 1):
        t = k / N
        z = 0.37 + L * t
        bend = 0.16 * t ** 2
        wdt = 0.03 + 0.045 * math.sin(math.pi * min(t, 0.92) / 1.15) if t < 0.92 else 0.075 * (1 - t) / 0.08
        x0 = bend - wdt * 0.25
        x1 = bend + wdt * 0.75
        for side, th in ((front, -0.004), (back, 0.004)):
            side.append((bm.verts.new((x0, th, z)), bm.verts.new((x1, 0.0, z))))
    for k in range(N):
        a0, b0 = front[k]
        a1, b1 = front[k + 1]
        bm.faces.new((a0, b0, b1, a1))
        a0, b0 = back[k]
        a1, b1 = back[k + 1]
        bm.faces.new((a1, b1, b0, a0))
        bm.faces.new((front[k][0], front[k + 1][0], back[k + 1][0], back[k][0]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj_from_bm("sw_blade", bm, M.steel, True, arm)
    lathe("sw_tassel", [(0.0, 0.0), (0.03, 0.03), (0.012, 0.14), (0.0, 0.14)], M.velvet_red, 16, arm, (0.13, 0, 0.2))


def bell(root, M):
    arm = bpy.data.objects.new("bellstand", None)
    link(arm)
    arm.parent = root
    arm.location = (0, 0, 1.17)
    for s in (-1, 1):
        lathe(f"bs_post{s}", [(0.0, 0), (0.025, 0), (0.02, 0.62), (0.0, 0.64)], M.brass, 16, arm, (s * 0.22, 0, 0))
    box("bs_bar", (0.5, 0.035, 0.035), (0, 0, 0.63), M.brass, 0.01, arm)
    spheres("bs_finials", [(-0.22, 0, 0.67), (0.22, 0, 0.67)], 0.03, M.gold, arm, 2)
    pivot = bpy.data.objects.new("bell_pivot", None)
    link(pivot)
    pivot.parent = arm
    pivot.location = (0, 0, 0.61)
    b = lathe("bell", [(0.0, -0.02), (0.035, -0.02), (0.06, -0.05), (0.095, -0.09), (0.11, -0.18), (0.125, -0.28), (0.16, -0.34),
                       (0.17, -0.36), (0.15, -0.355), (0.115, -0.30), (0.1, -0.2), (0.085, -0.1), (0.0, -0.08)], M.bronze, 64, pivot)
    lathe("bell_ring", [(0.17, -0.365), (0.175, -0.36), (0.17, -0.345)], M.gold, 64, pivot)
    spheres("bell_clapper", [(0, 0, -0.31)], 0.03, M.bronze, pivot, 2)
    for f in range(1, 241, 1):
        t = (f - 1) / FPS
        pivot.rotation_euler = (0.16 * math.sin(2 * math.pi * t / 1.9), 0, 0)
        pivot.keyframe_insert("rotation_euler", frame=f)


def lamp(x, y, M):
    root = bpy.data.objects.new("lamp", None)
    link(root)
    root.location = (x, y, 0)
    lathe("lamp_body", [(0.0, 0), (0.12, 0), (0.1, 0.04), (0.03, 0.08), (0.022, 0.75), (0.04, 0.78), (0.075, 0.8), (0.07, 0.84),
                        (0.0, 0.83)], M.brass, 24, root)
    fl = spheres("flame", [(0.0, 0, 0.88)], 0.018, M.flame, root, 2, (0.7, 0.7, 2.2))
    li = bpy.data.lights.new("lampglow", "POINT")
    li.energy = 6.0
    li.color = (1.0, 0.6, 0.25)
    li.shadow_soft_size = 0.03
    lo = link(bpy.data.objects.new("lampglow", li))
    lo.parent = root
    lo.location = (0, 0, 0.9)
    return root


# ---------------------------------------------------------------- build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = make_mats()
    # ground and path (path follows the curve)
    g = plane("ground", 80, 160, M.ground)
    g.location = (0, 30, -0.02)
    for l, d in zip(g.data.loops, g.data.uv_layers.active.data):
        v = g.data.vertices[l.vertex_index].co
        d.uv = ((v.x) * 0.35, (v.y + 30) * 0.35)
    bm = bmesh.new()
    seg = 120
    W = 2.4
    rows = []
    for k in range(seg + 1):
        y = -6 + (36 if VARIANT == "D2" else 30) * k / seg
        x = path_x(y)
        rows.append((bm.verts.new((x - W / 2, y, 0)), bm.verts.new((x + W / 2, y, 0))))
    for k in range(seg):
        bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
    p = obj_from_bm("path", bm, M.stone, smooth=False)
    uv_world(p, 1.0)
    # kerbs
    for s in (-1, 1):
        bm = bmesh.new()
        prev = None
        for k in range(seg + 1):
            y = -6 + (36 if VARIANT == "D2" else 30) * k / seg
            x = path_x(y) + s * (W / 2 + 0.08)
            ring = [bm.verts.new((x - 0.1, y, 0)), bm.verts.new((x - 0.1, y, 0.1)), bm.verts.new((x + 0.1, y, 0.1)), bm.verts.new((x + 0.1, y, 0))]
            if prev:
                for a in range(3):
                    bm.faces.new((prev[a], prev[a + 1], ring[a + 1], ring[a]))
            prev = ring
        kb = obj_from_bm(f"kerb{s}", bm, M.granite, smooth=False)
        uv_world(kb, 1.0)
    # torans, pedestals, objects
    builders = [arrows, sword, bell]
    for i, (gx, gy) in enumerate(GATES):
        toran(i, gx, gy, M, os.path.join(ASSETS, f"board-{i + 1}.png"), os.path.join(ASSETS, f"num-{i + 1}.png"))
        if i < len(builders):
            d = Vector((slope(gy), 1.0, 0)).normalized()
            n = Vector((d.y, -d.x, 0))
            pl = Vector((gx, gy, 0)) + 0.95 * n - 0.95 * d
            ped = pedestal(f"ped{i}", tuple(pl), M, M.velvet_red if i != 1 else M.velvet_green)
            ped.rotation_euler = (0, 0, 0.5)
            ped.scale = (0.9, 0.9, 0.9)
            obj = bpy.data.objects.new(f"objroot{i}", None)      # the sacred object at 1.5x, its base on the pedestal top
            link(obj)
            obj.parent = ped
            obj.location = (0, 0, -1.17 * 0.5)
            obj.scale = (1.5, 1.5, 1.5)
            builders[i](obj, M)
    # lamps along both kerbs
    y = -1.0
    while y < (28 if VARIANT == "D2" else 20):
        for s in (-1, 1):
            if all(abs(y - gy) > 1.1 for _, gy in GATES):
                lamp(path_x(y) + s * (W / 2 + 0.35), y, M)
        y += 1.7
    # tree trunks for vertical structure
    rnd = random.Random(7)
    for k in range(34):
        s = rnd.choice((-1, 1))
        y = rnd.uniform(-2, 34)
        x = path_x(y) + s * rnd.uniform(3.6, 11.0)
        r = rnd.uniform(0.25, 0.75)
        t = lathe(f"trunk{k}", [(r * 1.6, 0), (r * 1.15, 0.5), (r, 1.4), (r * 0.85, 18.0), (0.0, 18.2)], M.bark, 20)
        t.location = (x, y, 0)
        t.rotation_euler = (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(0, 6))
        uv_cyl(t)
    vegetation(M)
    world_and_light(sc)
    if VARIANT in ("D", "D2"):
        muse_environment()
    if VARIANT == "D":
        stand_in()
    if VARIANT == "D2":
        pilgrim_card()
    camera(sc)
    render_settings(sc)


def uv_world(o, scale):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for li, l in enumerate(me.loops):
        v = o.matrix_world @ me.vertices[l.vertex_index].co
        uv[li].uv = (v.x * scale, v.y * scale)


def vegetation(M):
    """CC0 plants from Poly Haven scattered either side of the path (both variants; D adds Muse cards)."""
    ids = ph_find("models", ["fern", "shrub", "bush", "plant", "palm", "banana", "monstera", "calathea", "anthurium"],
                  avoid=("pot", "potted", "succulent", "cactus", "dead"), cat=None, limit=6)
    cols = [c for c in (ph_model(i) for i in ids) if c]
    print("plants:", ids, len(cols))
    if not cols:
        return
    rnd = random.Random(3)
    n = 140 if VARIANT == "A" else 60
    for k in range(n):
        s = rnd.choice((-1, 1))
        y = rnd.uniform(-3, 26)
        x = path_x(y) + s * rnd.uniform(1.75, 6.5)
        if any(abs(x - gx) < 2.8 and abs(y - gy) < 1.6 for gx, gy in GATES):
            continue
        col = rnd.choice(cols)
        inst = bpy.data.objects.new(f"plant{k}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = col
        inst.location = (x, y, 0)
        inst.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        sz = rnd.uniform(1.1, 2.0)
        inst.scale = (sz, sz, sz)
        link(inst)


def muse_environment():
    """Muse Image 2 plates: far jungle backdrop (unlit) and foliage cut-out cards lit by the sun."""
    bg = mat_cutout("backdrop", os.path.join(ASSETS, "backdrop.jpg"), emit=1.0)
    nt = bg.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    for l in list(nt.links):
        if l.to_socket == b.inputs["Base Color"]:
            nt.links.remove(l)
    o = plane("backdrop", 34, 60.7, bg)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = (5.5, 40, 22)
    o.visible_shadow = False
    fol = mat_cutout("foliage", os.path.join(ASSETS, "foliage-cut.png"))
    if VARIANT == "D2":
        billboard_foliage(fol)
        return
    rnd = random.Random(11)
    for k in range(28):
        s = 1 if k % 2 else -1
        y = -2 + k * 0.95 + rnd.uniform(-0.3, 0.3)
        depth = rnd.uniform(2.0, 4.6)
        x = path_x(y) + s * depth
        w = rnd.uniform(3.2, 4.8)
        c = plane(f"fcard{k}", w, w * 0.5615, fol)
        c.rotation_euler = (math.pi / 2, 0, s * rnd.uniform(1.1, 1.45))
        c.location = (x, y, w * 0.5615 / 2 - 0.08)
        if rnd.random() < 0.5:
            c.scale.x = -1


def plane_xz(name, w, h, mat, base=0.0):
    """Vertical card facing -Y, bottom edge at z = base; UVs 0..1."""
    bm = bmesh.new()
    vs = [bm.verts.new((x * w / 2, 0, base + z * h)) for x, z in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x / w + 0.5, (l.vert.co.z - base) / h)
    return obj_from_bm(name, bm, mat, smooth=False)


def face_camera(o):
    c = o.constraints.new("LOCKED_TRACK")
    c.target = bpy.context.scene.camera
    c.track_axis = "TRACK_NEGATIVE_Y"
    c.lock_axis = "LOCK_Z"


_BILLBOARDS = []


def billboard_foliage(mat):
    """Layered cut-out jungle cards that always face the camera, so no edge or flat plane ever shows."""
    rnd = random.Random(21)
    for k in range(90):
        s = 1 if k % 2 else -1
        far = k % 3 == 0
        y = -3 + rnd.uniform(0, 30)
        depth = rnd.uniform(6.5, 12.0) if far else rnd.uniform(1.75, 5.5)
        x = path_x(y) + s * depth
        w = rnd.uniform(4.5, 8.0) if far else rnd.uniform(2.2, 4.4)
        c = plane_xz(f"fcard{k}", w, w * 0.5615, mat, base=-0.1)
        c.location = (x, y, 0)
        if rnd.random() < 0.5:
            c.scale.x = -1
        _BILLBOARDS.append(c)


def pilgrim_card():
    """The keyed Muse pilgrim as a camera-facing card inside the world: real occlusion and a real cast shadow."""
    meta = json.load(open(os.path.join(ASSETS, "pilgrim", "pilgrim.json")))
    hm = 1.72 / meta["height_px"]                   # metres per pixel
    w, h = meta["w"] * hm, meta["h"] * hm
    base = -(meta["h"] - meta["foot_y"]) * hm
    m, nt, b = node_mat("pilgrim")
    im = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(ASSETS, "pilgrim", "p01.png"))
    img.source = "SEQUENCE"
    im.image = img
    im.image_user.frame_duration = meta["frames"]
    im.image_user.frame_start = 1
    im.image_user.use_cyclic = True
    im.image_user.use_auto_refresh = True
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
    nt.links.new(im.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.55
    b.inputs["Roughness"].default_value = 0.6
    o = plane_xz("pilgrim", w, h, m, base=base)
    o.location.x -= (meta["cx"] - meta["w"] / 2) * hm
    global PILGRIM
    PILGRIM = o


PILGRIM = None


def stand_in():
    """Hidden pilgrim proxy: casts his shadow and lamp light falloff; invisible to the camera."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.5)
    o = obj_from_bm("pilgrim_shadow", bm, mat_plain("proxy", (0.3, 0.2, 0.15)), True)
    o.scale = (0.24, 0.16, 0.86)
    o.visible_camera = False
    o.visible_glossy = False
    for f in range(1, 241):
        cy = y_at(arc_of(cam_y(f)) + LEAD)
        o.location = (path_x(cy), cy, 0.86)
        o.keyframe_insert("location", frame=f)


def world_and_light(sc):
    w = bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bgn = nt.nodes["Background"]
    hdr = ph_hdri((ph_find("hdris", ["forest_slope", "forest", "woods", "jungle", "bamboo"], avoid=("autumn", "night", "snow", "birch")) or [None])[0])
    if hdr:
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr)
        nt.links.new(env.outputs["Color"], bgn.inputs["Color"])
        bgn.inputs["Strength"].default_value = 0.55
    else:
        bgn.inputs["Color"].default_value = (0.55, 0.62, 0.55, 1)
        bgn.inputs["Strength"].default_value = 0.6
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 5.2 if VARIANT == "D2" else 4.2
    sun.color = (1.0, 0.82, 0.6)
    sun.angle = math.radians(1.5)
    so = link(bpy.data.objects.new("sun", sun))
    d = Vector((0.45, -0.75, -0.42)).normalized()        # light travels towards the camera: rim light, long shadows
    so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # morning haze for light shafts
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    vo = obj_from_bm("haze", bm, None, False)
    vo.scale = (30, 60, 14)
    vo.location = (2, 22, 7)
    vm = bpy.data.materials.new("haze")
    vm.use_nodes = True
    vnt = vm.node_tree
    vnt.nodes.remove(vnt.nodes["Principled BSDF"])
    pv = vnt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.013 if VARIANT == "D2" else 0.008
    pv.inputs["Anisotropy"].default_value = 0.55
    pv.inputs["Color"].default_value = (0.95, 0.9, 0.82, 1)
    vnt.links.new(pv.outputs[0], vnt.nodes["Material Output"].inputs["Volume"])
    vo.data.materials.append(vm)


def cam_y(f):
    """Camera moves along the path's arc length at walking speed."""
    s0 = arc_of(GATE_Y[0]) - 2.8 - (2.0 * SPEED if VARIANT == "A" else 0.0)
    return y_at(s0 + SPEED * (f - 1) / FPS)


def camera(sc):
    cd = bpy.data.cameras.new("cam")
    cd.lens = 20
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.0
    co = link(bpy.data.objects.new("cam", cd))
    sc.camera = co
    frames = 240 if VARIANT == "A" else 180
    if VARIANT == "D2":
        camera_d2(sc, co, cd)
        return
    for f in range(1, frames + 1):
        y = cam_y(f)
        bob = 0.012 * math.sin(2 * math.pi * (f - 1) / FPS / 1.05)      # a soft walking sway
        pos = Vector((path_x(y) + 0.06 * math.sin((f - 1) / FPS * 0.9), y, 1.55 + bob))
        ya = y_at(arc_of(y) + LEAD)
        ahead = Vector((path_x(ya), ya, 1.9))
        q = (ahead - pos).to_track_quat("-Z", "Y")
        co.location = pos
        co.rotation_euler = q.to_euler()
        co.keyframe_insert("location", frame=f)
        co.keyframe_insert("rotation_euler", frame=f)
        cd.dof.focus_distance = LEAD if VARIANT == "D" else 4.0
    sc.frame_start = 1
    sc.frame_end = frames


def camera_d2(sc, co, cd):
    for c in _BILLBOARDS:
        face_camera(c)
    face_camera(PILGRIM)
    cd.dof.focus_object = PILGRIM
    cd.dof.aperture_fstop = 4.0
    for f in range(1, D2_FRAMES + 1):
        t = (f - 1) / FPS
        sa = cam_arc_d2(t)
        y = y_at(sa)
        bob = 0.010 * math.sin(2 * math.pi * t / 1.17)
        pos = Vector((path_x(y), y, 1.55 + bob))
        ya = y_at(sa + 3.0)
        q = (Vector((path_x(ya), ya, 1.95)) - pos).to_track_quat("-Z", "Y")
        co.location = pos
        co.rotation_euler = q.to_euler()
        co.keyframe_insert("location", frame=f)
        co.keyframe_insert("rotation_euler", frame=f)
        yp = y_at(cam_arc_d2(0) + D2_LEAD + D2_WALK * t)
        PILGRIM.location = (path_x(yp), yp, 0.0)
        PILGRIM.keyframe_insert("location", frame=f)
    sc.frame_start = 1
    sc.frame_end = D2_FRAMES


def render_settings(sc):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("W3D_SAMPLES", "28"))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    res = os.environ.get("W3D_RES", "720x1280").split("x")
    sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1])
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.4
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"


def main():
    a, b = (int(sys.argv[-2]), int(sys.argv[-1])) if len(sys.argv) >= 3 and sys.argv[-1].isdigit() else (1, 1)
    build()
    sc = bpy.context.scene
    if os.environ.get("W3D_PROJECT"):            # pilgrim feet/head screen positions per frame, for compositing
        from bpy_extras.object_utils import world_to_camera_view
        res = {}
        for f in range(1, sc.frame_end + 1):
            sc.frame_set(f)
            py = y_at(arc_of(cam_y(f)) + LEAD)
            ft = world_to_camera_view(sc, sc.camera, Vector((path_x(py), py, 0.0)))
            hd = world_to_camera_view(sc, sc.camera, Vector((path_x(py), py, 1.72)))
            res[f] = [ft.x, 1 - ft.y, hd.x, 1 - hd.y]
        json.dump(res, open(os.environ["W3D_PROJECT"], "w"))
        return
    os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
    open(os.path.join(OUT, "tag.txt"), "w").write("swamis18-" + VARIANT.lower() + ("-stills" if os.environ.get("W3D_STILLS") else ""))
    b = min(b, sc.frame_end)
    frames = list(range(a, b + 1))
    if os.environ.get("W3D_STILLS"):          # test mode: chunk k renders one spread-out frame
        frames = [int(x) for x in os.environ["W3D_STILLS"].split(",")][a - 1:b]
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, "frames", f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)


if __name__ == "__main__":
    main()
