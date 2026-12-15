"""Write the web model in glTF 2.0, using instancing for the tree canopies."""

import json, math, struct, gzip
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull
from navigation import export_navigation

root = Path(__file__).resolve().parents[1]
data = root / ".work"
assets = root / "docs/assets"
buf = bytearray()
doc = dict(
    asset={"version": "2.0", "generator": "SYSU Zhuhai 3D"},
    scenes=[{"name": "Tangjia Bay", "nodes": []}],
    scene=0,
    nodes=[],
    meshes=[],
    bufferViews=[],
    accessors=[],
    materials=[],
    textures=[],
    images=[],
    extensionsUsed=["EXT_mesh_gpu_instancing"],
)


def view(raw):
    while len(buf) % 4:
        buf.append(0)
    doc["bufferViews"].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw)))
    buf.extend(raw)
    return len(doc["bufferViews"]) - 1


def accessor(a, dtype="f", bounds=False):
    a = np.ascontiguousarray(a, dtype=dtype)
    info = dict(
        bufferView=view(a.tobytes()),
        componentType={"f": 5126, "H": 5123, "I": 5125, "B": 5121}[dtype],
        count=len(a),
        type="VEC" + str(a.shape[1]) if a.ndim == 2 else "SCALAR",
    )
    if dtype == "B":
        info["normalized"] = True
    if bounds:
        info.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    doc["accessors"].append(info)
    return len(doc["accessors"]) - 1


def material(name, rgb=None, texture=None):
    props = dict(metallicFactor=0, roughnessFactor=0.91)
    if rgb:
        props["baseColorFactor"] = [*((np.array(rgb) / 255) ** 2.2).tolist(), 1.0]
    if texture:
        im = Image.open(texture).convert("RGB")
        im.thumbnail((4096, 4096), Image.Resampling.LANCZOS)
        stream = BytesIO()
        im.save(stream, "JPEG", quality=93, subsampling=0)
        doc["images"].append(dict(bufferView=view(stream.getvalue()), mimeType="image/jpeg"))
        props["baseColorTexture"] = dict(index=len(doc["textures"]))
        doc["textures"].append(dict(source=len(doc["images"]) - 1))
    doc["materials"].append(dict(name=name, pbrMetallicRoughness=props, doubleSided=True))
    return len(doc["materials"]) - 1


def add(name, v, f, mat=0, color=None, uv=None, inst=None):
    v = np.round(v, 3)
    fields = {"POSITION": accessor(v, bounds=True)}
    if color is not None:
        if color.ndim == 1:
            color = np.stack([color >> 16, (color >> 8) & 255, color & 255], axis=1)
        rgba = np.full((len(v), 4), 255, dtype="B")
        rgba[:, :3] = np.round((color / 255) ** 2.2 * 255)
        fields["COLOR_0"] = accessor(rgba, "B")
    if uv is not None:
        fields["TEXCOORD_0"] = accessor(uv)
    elem = accessor(f.ravel(), "H" if len(v) < 65535 else "I")
    doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
    entry = {"name": name, "mesh": len(doc["meshes"])}
    if inst:
        entry["extensions"] = {"EXT_mesh_gpu_instancing": {"attributes": inst}}
    doc["nodes"].append(entry)
    doc["meshes"].append(
        dict(name=name, primitives=[dict(attributes=fields, indices=elem, material=mat)])
    )


material("Daylight")
for name in ["Haiqin", "Teaching", "Bay", "Avenue", "Sails", "Lakes", "Mountains"]:
    obj = np.load(data / (name + ".npz"))
    v, f, c = obj["v"], obj["f"], obj["c"]
    if name == "Mountains":
        # Coarser, regular sampling in the distant hills.
        cols = len(np.unique(v[:, 0]))
        ids = np.arange(len(v)).reshape(-1, cols)[::2, ::2]
        v = v[ids.ravel()]
        c = c[ids.ravel()]
        a = np.arange(ids.size).reshape(ids.shape)[:-1, :-1].ravel()
        k = ids.shape[1]
        f = np.concatenate([np.stack([a, a + k, a + 1], 1), np.stack([a + k, a + k + 1, a + 1], 1)])
    if name == "Avenue":
        ramps = c[f[:, 0]] == 0xDBBF96
        triangles = v[f[ramps]]
        normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        inward = np.flatnonzero(ramps)[normals[:, 2] < 0]
        f[inward] = f[inward, ::-1]
    if name == "Lakes":
        c = np.tile([62, 150, 163], (len(v), 1))
    add(name, v[:, [0, 2, 1]] * [1, 1, -1], f, color=c)
uv = [[0, 1], [1, 1], [1, 0], [0, 0]]
f = np.array([[0, 1, 2], [0, 2, 3]])
# Smaller ground tiles keep the perspective-correct UV interpolation
# stable near eye level in both hardware and software WebGL.
xx, zz = np.meshgrid(np.linspace(0, 1320, 89), np.linspace(0, 1320, 89))
floor = np.column_stack([xx.ravel(), np.zeros(xx.size), zz.ravel()])
first = np.arange(xx.size).reshape(xx.shape)[:-1, :-1].ravel()
tiles = np.concatenate(
    (np.stack((first, first + 89, first + 1), 1), np.stack((first + 1, first + 89, first + 90), 1))
)
add("Shore", floor, tiles, material("Plan", texture=data / "plan.png"), uv=floor[:, [0, 2]] / 1320)
add(
    "Horizon",
    np.array([[0, -0.6, 3450], [4500, -0.6, 3450], [4500, -0.6, -2250], [0, -0.6, -2250]]),
    f,
    material("South China Sea", [32, 135, 162]),
)
t = 0.26
sign = np.array(
    [
        [990 + 0.57 * math.cos(t) - y * math.sin(t), z, 697 + 0.57 * math.sin(t) + y * math.cos(t)]
        for y, z in [(2.91, 5.09), (-2.91, 5.09), (-2.91, 6.18), (2.91, 6.18)]
    ]
)
add("Inscription", sign, f, material("Sign", texture=assets / "sign.png"), uv=uv)
trees = np.load(data / "canopy.npy")
rng = np.random.default_rng(47)
# Keep a denser belt near the walking routes.
x, y, z, r, col, tall = trees.T
keep = (rng.random(len(x)) < 0.46) | ((x > 675) & (x < 1030) & (y > 485) & (y < 945))
x, y, z, r, col, tall = trees[keep].T
phi = (1 + 5**0.5) / 2
v = np.array([[0, s, t * phi] for t in [-1, 1] for s in [-1, 1]])
v = np.concatenate([v, np.roll(v, 1, 1), np.roll(v, 2, 1)]) / math.sqrt(1 + phi**2)
f = ConvexHull(v).simplices.copy()
a, b, c = v[f].transpose(1, 0, 2)
invert = np.sum(a * np.cross(b - a, c - a), 1) < 0
f[invert] = f[invert, ::-1]
for j, hexcolor in enumerate(sorted(set(col.astype(int)))):
    mask = col == hexcolor
    trans = np.stack([x, z + r * tall, y], 1)[mask]
    scales = np.stack([r, r * tall, r], 1)[mask]
    ang = rng.uniform(0, math.pi, len(trans))
    q = np.stack([ang * 0, np.sin(ang), ang * 0, np.cos(ang)], 1)
    inst = dict(
        TRANSLATION=accessor(np.round(trans, 2), bounds=True),
        SCALE=accessor(np.round(scales, 2)),
        ROTATION=accessor(q),
    )
    rgb = [hexcolor >> 16, (hexcolor >> 8) & 255, hexcolor & 255]
    add("Trees%02d" % j, v, f, material("Canopy", rgb), inst=inst)
while len(buf) % 4:
    buf.append(0)
doc["buffers"] = [dict(byteLength=len(buf))]
header = json.dumps(doc, separators=(",", ":")).encode()
header += b" " * (-len(header) % 4)
glb = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(buf), len(header), b"JSON") + header
glb += struct.pack("<I4s", len(buf), b"BIN\0") + buf
(data / "Zhuhai.glb").write_bytes(glb)
(assets / "campus.bin").write_bytes(gzip.compress(glb, compresslevel=7, mtime=0))
export_navigation(data, assets, trees[keep])
# Ground clearance checks are in map units.
boxes = np.round(json.loads((data / "buildings.json").read_text()), 3).tolist()
(assets / "footprints.json").write_text(json.dumps(boxes, separators=(",", ":")))
print(len(doc["nodes"]), "groups,", len(x), "canopies,", len(glb), "bytes")
