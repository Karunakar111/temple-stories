"""Turntable-style studio renders of the irumudi asset: front, side, three-quarter (+ optional colour test)."""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_irumudi as B

RES = int(os.environ.get("RES", "900"))
SAMPLES = int(os.environ.get("SAMPLES", "96"))
OUT = os.environ.get("OUT", os.path.join(HERE, "renders"))
os.makedirs(OUT, exist_ok=True)

B.clear_scene()
root, coll = B.build()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

world = bpy.data.worlds.new("Studio"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.32, 0.33, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.35

# floor (a head-pad stand-in so the shape reads as resting on something)
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -0.004))
floor = bpy.context.object
fm = bpy.data.materials.new("Floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.35, 0.36, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
floor.data.materials.append(fm)


def area(name, loc, energy, size, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.04)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

area("Key", (0.35, 0.45, 0.55), 9, 0.35)
area("Fill", (-0.5, 0.2, 0.25), 3, 0.6)
area("Rim", (-0.1, -0.55, 0.4), 8, 0.3, (0.85, 0.9, 1.0))

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 85
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = Vector((0, 0, 0.045))


def shoot(name, az_deg, el_deg=16, dist=0.85):
    az, el = math.radians(az_deg), math.radians(el_deg)
    # az 0 = camera in front of the bundle (+Y side) looking at the munmudi
    p = target + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * dist
    cam.location = p
    cam.rotation_euler = (target - p).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print("rendered", name)


views = os.environ.get("VIEWS", "front,side,threequarter").split(",")
if "front" in views: shoot("irumudi-front.png", 0)
if "side" in views: shoot("irumudi-side.png", 90, 8)
if "threequarter" in views: shoot("irumudi-three-quarter.png", 42, 22)
if "colour" in views:
    root["cloth_color"] = [0.45, 0.03, 0.02]
    bpy.context.view_layer.update()
    shoot("irumudi-colour-test-red.png", 42, 22)
