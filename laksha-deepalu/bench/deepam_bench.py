"""Feasibility benchmark: N instanced diyas on a hill via Geometry Nodes, render one 1080x1920 frame.
Usage: python3 deepam_bench.py N LIT ENGINE SAMPLES OUT.png"""
import sys, time, math
import numpy as np
import bpy

N, LIT, ENGINE, SAMPLES, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(__import__("os").environ.get("PCT","100"))
sc.render.engine = {"EEVEE": "BLENDER_EEVEE", "CYCLES": "CYCLES", "WORKBENCH": "BLENDER_WORKBENCH"}[ENGINE]
if ENGINE == "EEVEE":
    sc.eevee.taa_render_samples = SAMPLES
if ENGINE == "CYCLES":
    sc.cycles.samples = SAMPLES; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True

def mat(name, col, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

# hill: displaced grid
bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=400)
hill = bpy.context.object
for v in hill.data.vertices:
    x, y = v.co.x, v.co.y
    v.co.z = 60 * math.exp(-((x) ** 2 + (y - 120) ** 2) / (2 * 110 ** 2)) + 2 * math.sin(x * 0.05) * math.cos(y * 0.04)
hill.data.materials.append(mat("ground", (0.035, 0.03, 0.03)))

# diya prototype: clay bowl + flame
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.18, radius2=0.28, depth=0.12, location=(0, 0, 0.06))
bowl = bpy.context.object; bowl.data.materials.append(mat("clay", (0.35, 0.16, 0.07)))
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.07, location=(0, 0, 0.2))
flame = bpy.context.object; flame.scale = (1, 1, 2.2); flame.data.materials.append(mat("flame", (1.0, 0.55, 0.12), emit=25))
proto = bpy.data.collections.new("proto")
for o in (bowl, flame):
    sc.collection.objects.unlink(o); proto.objects.link(o)

# deterministic positions on the hill surface (seeded), 'idx' order = deepam number
rng = np.random.default_rng(108)
pts = np.empty((N, 3)); k = 0
while k < N:
    x = rng.uniform(-170, 170, N); y = rng.uniform(-60, 300, N)
    keep = rng.random(N) < np.exp(-((x) ** 2 + (y - 120) ** 2) / (2 * 120 ** 2))
    x, y = x[keep], y[keep]; m = min(len(x), N - k)
    z = 60 * np.exp(-((x[:m]) ** 2 + (y[:m] - 120) ** 2) / (2 * 110 ** 2)) + 2 * np.sin(x[:m] * 0.05) * np.cos(y[:m] * 0.04)
    pts[k:k + m] = np.c_[x[:m], y[:m], z]; k += m
me = bpy.data.meshes.new("deepams"); me.vertices.add(N); me.vertices.foreach_set("co", pts.ravel())
pobj = bpy.data.objects.new("deepams", me); sc.collection.objects.link(pobj)

# geometry nodes: instance proto on points with index < LIT
ng = bpy.data.node_groups.new("Deepams", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
n = ng.nodes; L = ng.links
gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
m2p = n.new("GeometryNodeMeshToPoints")
idx = n.new("GeometryNodeInputIndex"); cmp = n.new("FunctionNodeCompare"); cmp.data_type = "INT"; cmp.operation = "LESS_THAN"
cmp.inputs["B"].default_value = LIT
ci = n.new("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = proto; ci.transform_space = "RELATIVE"
iop = n.new("GeometryNodeInstanceOnPoints")
rnd = n.new("FunctionNodeRandomValue"); rnd.data_type = "FLOAT_VECTOR"
L.new(gi.outputs[0], m2p.inputs[0]); L.new(m2p.outputs[0], iop.inputs["Points"])
L.new(idx.outputs[0], cmp.inputs["A"]); L.new(cmp.outputs[0], iop.inputs["Selection"])
L.new(ci.outputs[0], iop.inputs["Instance"]); L.new(iop.outputs[0], go.inputs[0])
pobj.modifiers.new("gn", "NODES").node_group = ng

# night sky, moon fill, camera
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.02, 1)
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(60), 0, math.radians(30))); bpy.context.object.data.energy = 0.08
bpy.ops.object.camera_add(location=(0, -95, 28), rotation=(math.radians(80), 0, 0))
cam = bpy.context.object; cam.data.lens = 35; sc.camera = cam

t1 = time.time()
import os
times = []
for f in range(int(os.environ.get("FRAMES", "1"))):
    cam.location.y = -95 + f * 1.5; cam.location.z = 28 + f * 0.4
    sc.render.filepath = OUT.replace(".png", f"_{f}.png")
    ta = time.time(); bpy.ops.render.render(write_still=True); times.append(time.time() - ta)
print(f"RESULT N={N} LIT={LIT} {ENGINE} s={SAMPLES} pct={sc.render.resolution_percentage} build={t1-t0:.1f}s frames=" + ",".join(f"{t:.1f}" for t in times))
