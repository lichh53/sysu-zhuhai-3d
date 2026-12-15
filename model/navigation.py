"""Build the map junctions and a quarter-unit walking mask from the scene meshes."""

import gzip
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter, distance_transform_edt


def split_intersections(lanes):
    # Split wherever painted centrelines cross, including T junctions
    # ending between two vertices of a longer segment.
    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    def delta(a, b):
        return b[0] - a[0], b[1] - a[1]

    lines = [(a, b) for _, path in lanes for a, b in zip(path, path[1:])]
    points = []
    for width, path in lanes:
        route = []
        for a, b in zip(path, path[1:]):
            ab = delta(a, b)
            events = {0: a}
            for c, d in lines:
                cd, ac = delta(c, d), delta(a, c)
                det = cross(ab, cd)
                if abs(det) < 1e-8:
                    continue
                t, u = cross(ac, cd) / det, cross(ac, ab) / det
                if 1e-7 < t < 1 - 1e-7 and -1e-7 <= u <= 1 + 1e-7:
                    events[round(t, 8)] = [round(a[k] + t * ab[k], 5) for k in (0, 1)]
            route += [events[t] for t in sorted(events)]
        points.append([width, route + [path[-1]]])
    return points


def export_navigation(data, assets, trees):
    info = json.loads((data / "network.json").read_text())
    info["streets"] = split_intersections(info["streets"])
    ox, oy, s = 290, 380, 4
    cols, rows = 776 * s, 580 * s

    def xy(x, y):
        return (x - ox) * s, (y - oy) * s

    def stamp(canvas, group):
        mesh = np.load(data / (group + ".npz"))
        triangles = mesh["v"][mesh["f"]]
        faces = triangles[(triangles[:, :, 2].max(1) > 0.28) & (triangles[:, :, 2].min(1) < 1.46)]
        for face in faces:
            canvas.polygon([xy(float(x), -float(y)) for x, y, _ in face], fill=1)

    # A narrow margin keeps the eye clear of lamp posts, trees and cut slopes.
    solid = Image.new("L", (cols, rows))
    pen = ImageDraw.Draw(solid)
    for group in ("Mountains", "Avenue", "Bay"):
        stamp(pen, group)
    for x, y, z, r, _, stretch in trees:
        v = min(1, max(0, (1.28 - z) / (r * stretch)))
        radius = r * (1 - (1 - v) ** 2) ** 0.5
        if radius > 0.12:
            pen.ellipse([xy(x - radius, y - radius), xy(x + radius, y + radius)], fill=1)
    obstacles = maximum_filter(np.asarray(solid), size=3)
    # Allow exploring the lawns and plazas outside the path network, but
    # stop before the surrounding city, highway or outlying scenery.
    site = Image.new("L", (cols, rows))
    for _, points in info["streets"]:
        ImageDraw.Draw(site).line([xy(*a) for a in points], fill=1, width=2)
    outside = distance_transform_edt(np.asarray(site) == 0) > s * 21
    mask = np.packbits((outside | (obstacles != 0)).ravel(), bitorder="little")
    (assets / "walk.bin").write_bytes(gzip.compress(mask.tobytes(), compresslevel=7, mtime=0))
    info["grid"] = dict(x=ox, y=oy, scale=s, cols=cols, rows=rows)
    (assets / "network.json").write_text(json.dumps(info, ensure_ascii=False, separators=(",", ":")))
