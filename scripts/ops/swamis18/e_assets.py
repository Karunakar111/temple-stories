"""Option E graphics, rendered front-on with transparency for compositing onto the Muse B take:
  board-face-<n>.png   maroon board, gold frame, raised gold Telugu (gates 2 and 3 have no board in B)
  letters-1.png        gold Telugu only, for B's own blank board at gate 1
  medal-<n>.png        gold-ringed number medallion
  bell/f%03d.png       bell on a pedestal, swinging, 48 frames at 24 fps (replaces B's lamp-and-bell stand)
Usage: python e_assets.py OUTDIR [board|medal|bell|all]"""
import math
import os
import runpy
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/e_assets"
WHAT = sys.argv[2] if len(sys.argv) > 2 else "all"
os.environ.setdefault("VARIANT", "D2")
L = runpy.run_path(os.path.join(HERE, "corridor.py"), run_name="lib")
ASSETS = L["ASSETS"]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.66, 0.55, 1)   # green-grey jungle fill
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 2.2
    sun.color = (1.0, 0.83, 0.6)
    so = L["link"](bpy.data.objects.new("sun", sun))
    so.rotation_euler = Vector((-0.35, 0.6, -0.55)).to_track_quat("-Z", "Y").to_euler()   # from behind-right, like B's sun
    fill = bpy.data.lights.new("fill", "AREA")
    fill.size = 3.0
    fill.energy = 45.0
    fill.color = (1.0, 0.9, 0.78)
    fo = L["link"](bpy.data.objects.new("fill", fill))
    fo.location = (0.6, -3.0, 1.2)
    fo.rotation_euler = Vector((-0.6, 3.0, 0.3)).to_track_quat("-Z", "Y").to_euler()
    return sc


def ortho_cam(sc, cx, cz, width, res_x, res_y, dist=5.0):
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = width
    co = L["link"](bpy.data.objects.new("cam", cd))
    co.location = (cx, -dist, cz)
    co.rotation_euler = (math.pi / 2, 0, 0)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    return co


def gold_mat():
    return L["mat_metal"]("gold", (1.0, 0.6, 0.16), rough=0.22, patina=0.2)


def board(n, letters_only=False):
    sc = reset()
    M_gold = gold_mat()
    bw, bh = 1.95, 0.63
    mask = os.path.join(ASSETS, f"board-{n}.png")
    if os.environ.get("E_BLANK"):
        from PIL import Image
        mask = os.path.join(OUT, "blank.png")
        Image.new("L", (64, 64), 0).save(mask)
    m = L["mat_board"](f"b{n}", mask, None, glow=0.35)
    if os.environ.get("E2") and not letters_only:   # face plane takes the same deep maroon
        bsdf = m.node_tree.nodes["Principled BSDF"]
        for nd in m.node_tree.nodes:
            if nd.type == "RGB":
                nd.outputs[0].default_value = (0.045, 0.006, 0.005, 1)
    if letters_only:      # transparent everywhere except the letters
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        mk = [x for x in nt.nodes if x.type == "TEX_IMAGE"][0]
        nt.links.new(mk.outputs["Color"], b.inputs["Alpha"])
    face = L["plane"]("face", bw, bh, m)
    face.rotation_euler = (math.pi / 2, 0, 0)
    face.location = (0, 0, 0)
    if not letters_only:
        maroon = (0.045, 0.006, 0.005) if os.environ.get("E2") else (0.09, 0.012, 0.01)
        L["box"]("panel", (bw + 0.16, 0.07, bh + 0.16), (0, 0.04, 0), L["mat_pbr"]("maroonwood", None, 3.0, None, maroon, 0.45, 0.15), 0.015)
        if os.environ.get("E2"):           # elegant inner gold line and corner bosses
            for s2 in (-1, 1):
                L["box"](f"iv{s2}", (0.014, 0.02, bh - 0.06), (s2 * (bw / 2 - 0.05), -0.012, 0), M_gold, 0.004)
                L["box"](f"ih{s2}", (bw - 0.1, 0.02, 0.014), (0, -0.012, s2 * (bh / 2 - 0.05)), M_gold, 0.004)
            L["spheres"]("bosses", [(sx * (bw / 2 + 0.03), -0.03, sz * (bh / 2 + 0.03)) for sx in (-1, 1) for sz in (-1, 1)], 0.045, M_gold, None, 2)
        for s in (-1, 1):
            L["box"](f"fv{s}", (0.06, 0.05, bh + 0.12), (s * (bw / 2 + 0.03), -0.005, 0), M_gold, 0.012)
            L["box"](f"fh{s}", (bw + 0.12, 0.05, 0.06), (0, -0.005, s * (bh / 2 + 0.03)), M_gold, 0.012)
            L["box"](f"chain{s}", (0.014, 0.014, 0.5), (s * bw * 0.4, 0.04, bh / 2 + 0.33), L["mat_metal"]("brass", (0.92, 0.66, 0.3)), 0)
        ortho_cam(sc, 0, 0.15, 2.3, 1150, int(1150 * 1.32 / 2.3))
    else:
        ortho_cam(sc, 0, 0, bw, 1150, int(1150 * bh / bw))
    sc.render.filepath = os.path.join(OUT, f"letters-{n}.png" if letters_only else f"board-face-{n}.png")
    bpy.ops.render.render(write_still=True)


def medal(n):
    sc = reset()
    M_gold = gold_mat()
    disc = L["lathe"]("disc", [(0.0, 0), (0.29, 0), (0.29, 0.05), (0.0, 0.05)], L["mat_plain"]("maroon", (0.09, 0.012, 0.01), 0.5), 64)
    disc.rotation_euler = (math.pi / 2, 0, 0)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=0.24, segments=64)
    nmask = os.path.join(ASSETS, f"num-{n}.png")
    if os.environ.get("E_BLANK"):
        nmask = os.path.join(OUT, "blank.png")
    num = L["obj_from_bm"]("num", bm, L["mat_board"](f"num{n}", nmask, None, glow=0.4), smooth=False)
    num.rotation_euler = (math.pi / 2, 0, 0)
    num.location = (0, -0.052, 0)
    L["uv_unit"](num, circle=True)
    ring = L["lathe"]("ring", [(0.255, 0.0), (0.31, 0.0), (0.31, 0.07), (0.255, 0.07), (0.255, 0.0)], M_gold, 96, caps=False)
    ring.rotation_euler = (math.pi / 2, 0, 0)
    beads = L["spheres"]("beads", [(0.345 * math.cos(2 * math.pi * k / 36), 0.0, 0.345 * math.sin(2 * math.pi * k / 36)) for k in range(36)], 0.022, M_gold, None, 2)
    ortho_cam(sc, 0, 0, 0.98, 500, 500)
    sc.render.filepath = os.path.join(OUT, f"medal-{n}.png")
    bpy.ops.render.render(write_still=True)


def bell_anim():
    sc = reset()
    M = L["make_mats"]()
    ped = L["pedestal"]("ped", (0, 0, 0), M, M.velvet_red)
    obj = bpy.data.objects.new("objroot", None)
    L["link"](obj)
    obj.parent = ped
    obj.location = (0, 0, -1.17 * 0.5)
    obj.scale = (1.5, 1.5, 1.5)
    L["bell"](obj, M)
    cd = bpy.data.cameras.new("cam")
    cd.lens = 50
    co = L["link"](bpy.data.objects.new("cam", cd))
    co.location = (0.35, -6.0, 1.45)
    co.rotation_euler = (Vector((0, 0, 1.05)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 420, 900
    sc.render.fps = 30
    sc.cycles.samples = 32
    os.makedirs(os.path.join(OUT, "bell"), exist_ok=True)
    # bell keys are at 30 fps in corridor.py (period 1.9 s); render 57 frames = one full swing
    for f in range(1, 58):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, "bell", f"f{f:03d}.png")
        bpy.ops.render.render(write_still=True)


os.makedirs(OUT, exist_ok=True)
if WHAT in ("board", "all"):
    for n in (2, 3) if not os.environ.get("E_BLANK") else (2,):
        board(n)
    if not os.environ.get("E_BLANK"):
        board(1, letters_only=True)
if WHAT in ("medal", "all"):
    for n in (1, 2, 3) if not os.environ.get("E_BLANK") else (1,):
        medal(n)
if WHAT in ("bell", "all"):
    bell_anim()
print("done")
