"""Render the irumudi lit and posed to sit on Kanne Swami's head pad in the motion-test start frame.
Outputs RGBA (bundle + contact shadow on a shadow-catcher pad) and a JSON with where the asset origin lands."""
import json, math, os, sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_irumudi as B

P = dict(
    yaw=float(os.environ.get("YAW", "152")),      # front lobe turned toward camera-left (he faces screen-left)
    tilt=float(os.environ.get("TILT", "7")),       # head tilted back, looking up
    roll=float(os.environ.get("ROLL", "-3")),
    elev=float(os.environ.get("ELEV", "9")),
    ppm=float(os.environ.get("PPM", "2470")),       # pixels per metre in the 1536x2752 frame
    w=int(os.environ.get("W", "700")), h=int(os.environ.get("H", "460")),
    samples=int(os.environ.get("SAMPLES", "128")),
    key=float(os.environ.get("KEY", "6")), warm=float(os.environ.get("WARM", "1.2")),
    sky=float(os.environ.get("SKY", "0.6")),
)
OUT = os.environ.get("OUT", "/tmp/irm")
os.makedirs(OUT, exist_ok=True)

B.clear_scene()
root, coll = B.build()
root.rotation_euler = (math.radians(P["tilt"]), math.radians(P["roll"]), math.radians(P["yaw"]))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = P["samples"]; sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = P["w"], P["h"]
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.color_mode = 'RGBA'

world = bpy.data.worlds.new("Night"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.030, 0.042, 0.075, 1); bg.inputs[1].default_value = P["sky"]

# shadow-catcher stand-in for the folded white pad, curved like the head
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=1)
pad = bpy.context.object; pad.name = "PadCatcher"
for v in pad.data.vertices:
    x, y = v.co.x * 0.16, v.co.y * 0.19
    v.co = (x, y, 0.004 - (y * y) / (2 * B.BEND_R) - (x * x) / (2 * 0.12))
pad.parent = root
pad.is_shadow_catcher = True


def light(name, kind, direction_from, energy, color, size=0.2, dist=1.5):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    if kind == 'SUN': d.angle = math.radians(size)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    o.location = Vector(direction_from).normalized() * dist
    o.rotation_euler = (Vector((0, 0, 0.04)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    return o

# camera looks along +Y; screen-right = +X; temple is up and to screen-left, moon high behind-right
light("Moon", 'SUN', (0.55, 0.65, 0.9), P["key"], (0.62, 0.74, 1.0), size=18)
light("TempleGlow", 'SUN', (-0.9, 0.25, 0.35), P["warm"], (1.0, 0.58, 0.28), size=12)
light("BounceFromPad", 'AREA', (0.0, -0.2, -0.6), 0.25, (0.8, 0.85, 0.95), size=0.25, dist=0.12)

cam_d = bpy.data.cameras.new("Cam"); cam_d.type = 'ORTHO'
cam_d.ortho_scale = max(P["w"], P["h"]) / P["ppm"]
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
el = math.radians(P["elev"]); tgt = Vector((0, 0, 0.05))
cam.location = tgt + Vector((0, -math.cos(el), math.sin(el))) * 1.0
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

bpy.context.view_layer.update()
co = world_to_camera_view(sc, cam, root.matrix_world.translation)
origin_px = (co.x * P["w"], (1 - co.y) * P["h"])
sc.render.filepath = os.path.join(OUT, "irumudi_matched.png")
bpy.ops.render.render(write_still=True)
# second pass: bundle only (pad hidden) so the contact shadow can be separated in compositing
pad.hide_render = True
sc.render.filepath = os.path.join(OUT, "irumudi_matched_body.png")
bpy.ops.render.render(write_still=True)
json.dump(dict(origin_px=origin_px, **P), open(os.path.join(OUT, "irumudi_matched.json"), "w"), indent=1)
print("origin", origin_px)
