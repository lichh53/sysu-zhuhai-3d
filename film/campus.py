import bpy, os, numpy as np, sys, time
from math import *
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = str(root / ".work")
os.chdir(base)
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
full = "full" in args
gpu = "gpu" in args
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
if gpu:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.get_devices_for_type("METAL")
    for d in p.devices:
        d.use = d.type == "METAL"
sc.cycles.device = "GPU" if gpu else "CPU"
sc.cycles.samples = 5 if full else 2
sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 1
sc.cycles.diffuse_bounces = 0
sc.cycles.glossy_bounces = 1
sc.cycles.sample_clamp_direct = 1.75
sc.cycles.sample_clamp_indirect = 1.8
sc.cycles.filter_width = 1.53
sc.render.use_persistent_data = True
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100 if full else 42
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = 960
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.compression = 10
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.415
world = bpy.data.worlds.new("Marine air")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.68, 0.86, 0.97, 1)
world.cycles.sampling_method = "NONE"
sun = bpy.data.lights.new("Late morning", "SUN")
sun.energy = 3.19
sun.angle = 0.014
sun.color = (1, 0.9, 0.74)
ob = bpy.data.objects.new("Sun", sun)
sc.collection.objects.link(ob)
ob.rotation_euler = Vector((-0.27, -0.83, -0.75)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("Tangjia Bay")
ob = bpy.data.objects.new("Campus flyover", cam)
sc.collection.objects.link(ob)
sc.camera = ob
cam.lens = 33
cam.clip_end = 8000
cam.clip_start = 5
import json

shots = json.loads((root / "film/shots.json").read_text())
cam.clip_start = 0.16


def loc(a, b, u):
    x, y, z = [a[i] * (1 - u) + b[i] * u for i in range(3)]
    return Vector((x, -y, z))


def shot(f):
    i = (f - 1) // 120
    title, en, a, b, t, q, lens, d = shots[i]
    u = ((f - 1) % 120) / 119
    u = 0.69 * u + 0.31 * (0.5 - 0.5 * cos(pi * u))
    at = loc(t, q, u)
    eye = loc(a, b, u)
    if i in [2, 5]:
        mid = eye - at
        mid.xy = mid.xy.normalized() * (
            (loc(a, t, 0) - loc(t, q, 0)).xy.length * (1 - u)
            + (loc(b, q, 0) - loc(q, t, 0)).xy.length * u
        )
        eye = mid + at
    return i, eye, at, lens, d


def animate(socket, f, val):
    socket.default_value = val
    socket.keyframe_insert(data_path="default_value", frame=f)


for f in range(1, 961):
    i, eye, at, lens, d = shot(f)
    ob.location = eye
    ob.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
    ob.keyframe_insert(data_path="location", frame=f)
    ob.keyframe_insert(data_path="rotation_euler", frame=f)
    cam.lens = lens
    cam.keyframe_insert(data_path="lens", frame=f)
    if (f - 1) % 120 == 0:
        sc.timeline_markers.new(shots[i][0], frame=f)
# Sky gradient, direct light and reflected skylight
nt = world.node_tree
sky = nt.nodes.new("ShaderNodeTexCoord")
xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(sky.outputs["Generated"], xyz.inputs[0])
neg = nt.nodes.new("ShaderNodeMath")
neg.operation = "MULTIPLY"
neg.inputs[1].default_value = 3.3
nt.links.new(xyz.outputs[2], neg.inputs[0])
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(neg.outputs[0], ramp.inputs[0])
nt.links.new(ramp.outputs[0], nt.nodes["Background"].inputs[0])
for f in [1, 120, 121, 720, 721, 840, 841, 960]:
    i = (f - 1) // 120
    evening = i >= 6
    high = (0.10, 0.41, 0.9, 1) if not evening else (0.42, 0.55, 0.9, 1)
    low = (
        (1.15, 1.09, 0.87, 1)
        if i == 0
        else (0.84, 1.0, 1.1, 1) if not evening else (1.4, 0.83, 0.52, 1)
    )
    if i == 6:
        low = (0.68, 0.82, 0.95, 1)
    for j, col in enumerate([low, high]):
        e = ramp.color_ramp.elements[j]
        e.color = col
        e.keyframe_insert(data_path="color", frame=f)
    sun.color = (1, 0.88, 0.68) if not evening else (1, 0.66, 0.39)
    sun.energy = 3.05 if not evening else 3.48
    for k in ["energy", "color"]:
        sun.keyframe_insert(data_path=k, frame=f)
    o = bpy.data.objects["Sun"]
    vec = (
        (-0.78, -0.56, -0.63)
        if i == 0
        else (-0.63, -0.53, -0.89) if i < 6 else (0.65, -0.47, -0.54)
    )
    o.rotation_euler = Vector(vec).to_track_quat("-Z", "Y").to_euler()
    o.keyframe_insert(data_path="rotation_euler", frame=f)


def material(ground=False):
    m = bpy.data.materials.new("Promenade" if ground else "Sunlight and aerial perspective")
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    tree = m.node_tree
    nodes = tree.nodes
    nodes.clear()

    def node(name, x, y):
        n = nodes.new("ShaderNode" + name)
        n.location = (x, y)
        return n

    def link(src, dst):
        tree.links.new(src, dst)

    def inp(s, k, v):
        if isinstance(v, bpy.types.NodeSocket):
            link(v, s.inputs[k])
        else:
            s.inputs[k].default_value = v

    def mix(mode, a, b, f, x, y):
        n = node("MixRGB", x, y)
        n.blend_type = mode
        for i, v in enumerate([f, a, b]):
            inp(n, i, v)
        return n.outputs[0]

    if ground:
        tex = node("TexImage", -1000, 340)
        tex.image = bpy.data.images.load(os.path.join(base, "plan.png"))
        tex.extension = "EXTEND"
    else:
        tex = node("VertexColor", -1000, 340)
        tex.layer_name = "Palette"
    color = tex.outputs[0]
    depth = node("CameraData", -1000, -120).outputs["View Z Depth"]
    mist = node("MapRange", -720, -220)
    mist.interpolation_type = "SMOOTHERSTEP"
    inp(mist, 0, depth)
    for f in [120 * i + j for i in range(8) for j in (1, 120)]:
        i, eye, at, lens, d = shot(f)
        dist = (eye - at).length
        if i == 6:
            dist = 460
        for j, k in [(1, dist * 0.6), (2, dist + (680 if d < 200 else 885))]:
            animate(mist.inputs[j], f, k)
    fog = mist.outputs[0]
    diff = node("BsdfDiffuse", 0, 310)
    inp(diff, 0, mix("MIX", color, (0, 0, 0, 1), fog, -330, 320))
    ambient = mix("MULTIPLY", color, (0.30, 0.374, 0.51, 1), 1, -450, 30)
    emission = node("Emission", 0, 10)
    inp(emission, 0, mix("MIX", ambient, (0.61, 0.755, 0.86, 1), fog, -220, 0))
    add = node("AddShader", 270, 160)
    inp(add, 0, diff.outputs[0])
    inp(add, 1, emission.outputs[0])
    out = node("OutputMaterial", 510, 160)
    inp(out, 0, add.outputs[0])
    return m


mat = material()
ground = material(True)


def mesh(name, vs, fs, cs=None):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(vs))
    me.vertices.foreach_set("co", np.ascontiguousarray(vs, dtype="f").ravel())
    me.loops.add(fs.size)
    me.loops.foreach_set("vertex_index", np.ascontiguousarray(fs, dtype="i").ravel())
    me.polygons.add(len(fs))
    me.polygons.foreach_set("loop_start", np.arange(len(fs), dtype="i") * 3)
    me.update()
    if cs is not None:
        if cs.ndim == 1:
            cs = np.stack([cs >> 16, (cs >> 8) & 255, cs & 255], axis=1)
        a = me.color_attributes.new(name="Palette", type="BYTE_COLOR", domain="POINT")
        rgba = np.ones((len(vs), 4), dtype="f")
        rgba[:, :3] = cs / 255
        a.data.foreach_set("color_srgb", rgba.ravel())
        me.materials.append(mat)
    else:
        uv = me.uv_layers.new(name="Site Plan")
        uv.data.foreach_set(
            "uv", np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], dtype="f").ravel()
        )
        me.materials.append(ground)
    if name in ["Forest", "Mountains"]:
        me.polygons.foreach_set("use_smooth", np.ones(len(fs), dtype=bool))
    obj = bpy.data.objects.new(name, me)
    sc.collection.objects.link(obj)
    return obj


for name in ["Haiqin", "Teaching", "Bay", "Avenue", "Sails", "Lakes", "Mountains", "Forest"]:
    with np.load(name + ".npz") as a:
        mesh(name, a["v"], a["f"], a["c"])
mesh(
    "Campus",
    np.array([(0, -1320, 0), (1320, -1320, 0), (1320, 0, 0), (0, 0, 0)]),
    np.array([[0, 1, 2], [0, 2, 3]]),
)
# The lake is a separate reflective surface with moving ripples.
m = bpy.data.materials.new("Ruohai • ripple reflection")
m.use_nodes = True
m.cycles.emission_sampling = "NONE"
nodes = m.node_tree.nodes
nodes.clear()
link = m.node_tree.links.new


def make(n, x=0, y=0):
    a = nodes.new("ShaderNode" + n)
    a.location = (x, y)
    return a


geo = make("NewGeometry", -1200)
vec = make("VectorMath", -990)
vec.operation = "ADD"
link(geo.outputs["Position"], vec.inputs[0])
animate(vec.inputs[1], 1, (0, 0, 0))
animate(vec.inputs[1], 960, (11, 5, 0))
noise = make("TexNoise", -730)
noise.inputs["Scale"].default_value = 2.3
noise.inputs["Detail"].default_value = 2
link(vec.outputs[0], noise.inputs[0])
bump = make("Bump", -480)
bump.inputs["Distance"].default_value = 0.025
bump.inputs["Strength"].default_value = 0.62
link(noise.outputs[0], bump.inputs["Height"])
bs = make("BsdfPrincipled", -220)
bs.inputs["Base Color"].default_value = (0.048, 0.247, 0.252, 1)
bs.inputs["Metallic"].default_value = 0.27
bs.inputs["Roughness"].default_value = 0.085
bs.inputs["Emission Color"].default_value = (0.013, 0.068, 0.083, 1)
bs.inputs["Emission Strength"].default_value = 1.05
link(bump.outputs[0], bs.inputs["Normal"])
out = make("OutputMaterial", 120)
link(bs.outputs[0], out.inputs[0])
bpy.data.objects["Lakes"].data.materials[0] = m


def plaque():
    t = 0.26
    vs = [
        (990 + 0.57 * cos(t) - y * sin(t), -(697 + 0.57 * sin(t) + y * cos(t)), z)
        for y, z in [(2.91, 5.09), (-2.91, 5.09), (-2.91, 6.18), (2.91, 6.18)]
    ]
    obj = mesh("中山大学", np.array(vs), np.array([[0, 1, 2], [0, 2, 3]]))
    ma = ground.copy()
    ma.name = "University inscription"
    ma.node_tree.nodes.get("Image Texture").image = bpy.data.images.load(
        str(root / "docs/assets/sign.png")
    )
    obj.data.materials[0] = ma


plaque()
# Extend the eastern sea to the horizon
obj = mesh(
    "Ocean",
    np.array(
        [(1320, -3200, -0.25), (5300, -3200, -0.25), (5300, 2700, -0.25), (1320, 2700, -0.25)]
    ),
    np.array([[0, 1, 2], [0, 2, 3]]),
    np.tile([29, 129, 164], (4, 1)),
)
# A subtle swell makes the little ships bob at anchor
boat = bpy.data.objects["Sails"]
for f in range(1, 962, 6):
    boat.location.z = 0.13 * sin(0.092 * f)
    boat.location.x = 0.016 * f
    boat.location.y = 0.007 * f
    boat.keyframe_insert(data_path="location", frame=f)

sc.frame_set(1)
sc.render.filepath = "//Frames/Zhuhai_"
if "save" in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("Zhuhai-40s.blend"), compress=True)
os.makedirs("frames", exist_ok=True)
for f in (
    range(1, 961)
    if "all" in args
    else ([int(a) for a in args if a.isdigit()] or [i * 120 + 60 for i in range(8)])
):
    sc.frame_set(f)
    if full:
        sc.cycles.samples = 7 if 361 <= f <= 480 else 5
    sc.render.filepath = os.path.abspath(
        ("frames/" if "all" in args else "preview") + f"{f:04d}.png"
    )
    if "all" in args and os.path.exists(sc.render.filepath):
        continue
    ts = time.time()
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, round(time.time() - ts, 3), flush=True)
