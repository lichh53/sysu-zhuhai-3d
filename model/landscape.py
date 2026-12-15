import math, random, numpy as np, os
from streets import streets, bridge, portals, stops
from math import sin, cos, pi, atan2, hypot, sqrt
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
cache = root / ".work"
cache.mkdir(exist_ok=True)
os.chdir(cache)
random.seed(339)
rng = np.random.default_rng(118)
R = random.uniform
pick = random.choice
S = 5
W = 1320
H = 1320
im = Image.new("RGB", (W * S, H * S), "#8eb560")
draw = ImageDraw.Draw(im)
ms = Image.new("L", (W * 2, H * 2), 0)
block = ImageDraw.Draw(ms)


def smooth(ps, closed=False, n=10):
    p = np.array(ps, float)
    if closed:
        p = np.vstack([p, p[0]])
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.72)]
    return CubicSpline(a, p, bc_type="periodic" if closed else "natural")(
        np.linspace(0, a[-1], len(ps) * n)
    ).tolist()


def pts(ps, s=S):
    return [(round(x * s), round(y * s)) for x, y in ps]


def area(ps, c, ban=0):
    draw.polygon(pts(ps), fill=c)
    if ban:
        block.polygon(pts(ps, 2), fill=ban)


def line(ps, w, c, ban=0):
    draw.line(pts(ps), fill=c, width=max(1, round(w * S)), joint="curve")
    if ban:
        block.line(pts(ps, 2), fill=ban, width=int(w * 2 + 3), joint="curve")


def rot(x, y, t=0):
    return x * cos(t) - y * sin(t), y * cos(t) + x * sin(t)


def pos(x, y, a, b, t=0):
    u, v = rot(a, b, t)
    return x + u, y + v


def rect(x, y, w, d, t=0):
    return [pos(x, y, a * w / 2, b * d / 2, t) for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


def disk(x, y, r, n=48, ry=None):
    return [(x + r * cos(i * 2 * pi / n), y + (ry or r) * sin(i * 2 * pi / n)) for i in range(n)]


def sample(ps, step, off=0):
    a = np.array(ps)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    for u in np.arange(step / 2, l[-1], step):
        i = np.searchsorted(l, u) - 1
        dx, dy = a[i + 1] - a[i]
        t = atan2(dy, dx)
        yield (*pos(*a[i], u - l[i], off, t), t)


coast = PchipInterpolator(
    [0, 380, 530, 590, 630, 665, 700, 745, 796, 850, 920, 980, 1050, 1190, 1320],
    [1430, 1350, 1230, 1186, 1150, 1115, 1090, 1050, 1032, 1022, 1040, 1034, 1005, 987, 954],
)
ys = np.arange(0, H + 1, 2)
shore = list(zip(coast(ys), ys))


def band(ps, w, c):
    area(ps + [(1320, H), (1320, 0)], c, 255)


for offs, c in [
    (-28, "#b4c674"),
    (-21, "#f3d79d"),
    (-5, "#e5c98e"),
    (0, "#fbf2d2"),
    (1, "#85daca"),
]:
    band([(x + offs, y) for x, y in shore], 0, c)
avenue = [
    (1275, 356),
    (1202, 490),
    (1149, 578),
    (1100, 650),
    (1057, 699),
    (1013, 755),
    (986, 811),
    (970, 863),
    (966, 941),
    (950, 1011),
    (936, 1095),
    (924, 1200),
    (892, 1350),
]
bay = smooth(avenue)
roads = []
rows = []
cars = []
paths = []


def road(ps, w=4.8, trees=True, curve=True, free=False):
    ps = smooth(ps) if curve else ps
    roads.append((ps, w, free))
    if trees:
        for s in [-1, 1]:
            rows.extend(sample(ps, 4.25 if free else 4.6, s * (w * 0.5 + 2.52)))
    if free:
        for s in [-1, 1]:
            for x, y, t in sample(ps, 4.8, s * w * 0.25):
                if random.random() < (0.39 if free else 0.095):
                    cars.append((x, y, t))


road(avenue, 13.8, True, True, True)
# The perimeter road and city blocks are scenery, outside the walking graph.
road(
    [
        (615, 1400),
        (628, 1115),
        (669, 960),
        (683, 834),
        (661, 738),
        (609, 681),
        (555, 670),
        (470, 666),
        (429, 648),
        (414, 612),
        (408, 601),
    ],
    7,
)
road(
    [(680, 793), (706, 856), (754, 897), (818, 934), (869, 945), (949, 952), (966, 954)],
    10,
    True,
    True,
    True,
)
for width, center in streets:
    if center != bridge:
        road(center, width, trees=width >= 3.1, curve=False)
road([(771, 895), (771, 908)], 4, False, False)
road([(951, 935), (951, 952)], 4, False, False)
road([(825, 545), (843, 502), (863, 468), (871, 385)], 3.5, True)
road([(1001, 626), (1042, 582), (1105, 517), (1130, 416), (1170, 200)], 4.2, True)
for i in range(9):
    x = 850 + i * 22
    road([(x, 303), (x + 7, 431), (x + 20, 491), (x - 5, 554 + (x - 850) * 0.54)], 2.1, False)
for j in range(7):
    y = 368 + 30 * j
    road([(823, y), (978, y + 10), (1055, y + 34), (1104, y + 53)], 2.6, False)
for j in range(4):
    road([(660, 974 + 40 * j), (777, 954 + j * 43), (952 - j * 5, 991 + j * 43)], 3, False)
plaza = "#e8d6b5"
path = "#ecdcb6"
pave = "#d0c8b1"
# Open lawns and walking paths
area([(756, 646), (824, 662), (816, 693), (822, 707), (770, 694)], "#b0c964", 250)
area([(975, 727), (1027, 739), (990, 796), (969, 865), (953, 857)], "#a5c761", 250)
area([(994, 654), (1013, 615), (1071, 652), (1047, 699), (990, 698)], "#a7c86b", 250)
area([(912, 664), (988, 685), (980, 712), (901, 689)], "#a5c662", 250)
for i in range(5):
    line([(998 + i * 4, 650), (1042 + i * 2, 693 - i * 7)], 1, "#b2cf73")
lakes = []


def lake(ps):
    ps = smooth(ps, True, 14)
    lakes.append(ps)
    line(ps, 7, "#739d54")
    line(ps, 3.9, path, 200)
    line(ps, 1.8, "#b5aa87", 200)
    area(ps, "#379698", 255)
    line(ps, 1.05, "#70b2a2")


lake(
    [
        (836, 677),
        (866, 684),
        (880, 691),
        (877, 716),
        (870, 750),
        (870, 802),
        (873, 831),
        (870, 842),
        (848, 849),
        (823, 871),
        (803, 895),
        (786, 899),
        (780, 883),
        (786, 862),
        (812, 837),
        (839, 813),
        (845, 780),
        (833, 737),
        (829, 700),
    ]
)
lake(
    [
        (729, 645),
        (744, 654),
        (747, 673),
        (743, 686),
        (735, 694),
        (721, 709),
        (707, 720),
        (696, 707),
        (696, 694),
        (706, 672),
        (719, 661),
    ]
)
lake([(395, 534), (406, 520), (427, 539), (423, 561), (417, 589), (396, 590), (390, 560)])
lake([(725, 846), (747, 856), (761, 870), (762, 895), (746, 881)])
for a, b in [bridge]:
    line([a, b], 3.2, "#fff2d7", 200)
# Boulevard network
for ps, w, fr in roads:
    line(ps, w + (2.3 if w >= 4 else 0.8), "#d6cfb8", 200)
for ps, w, fr in roads:
    pavement = "#727d81" if fr else "#989b93" if w >= 4 else "#e5d7b7"
    line(ps, w, pavement, 200)
    if not fr:
        for x, y in ps:
            area(disk(x, y, w / 2, 18), pavement, 200)
    if fr:
        line(ps, 1.45, "#c9bc95")
        line(ps, 1, "#759653")
        for k in [-1, 1]:
            for x, y, t in sample(ps, 3.1, w * k * 0.275):
                line([(x, y), pos(x, y, 1.35, 0, t)], 0.19, "#ece6c8")
    if w > 4 and not fr:
        for x, y, t in sample(ps, 4):
            line([(x, y), pos(x, y, 1.9, 0, t)], 0.18, "#f6dfac")
# Keep a clear centre through the meeting of the axis and the lake loop.
for x, y in [(825, 663), (902, 684), (622, 607), (608, 661)]:
    area(disk(x, y, 5.1), pave, 200)
    area(disk(x, y, 4.4), "#93958c")
    border0 = disk(x, y, 3.65)
    line(border0 + [border0[0]], 0.22, "#f8e6bf")
# The long blocks end at pedestrian crossings, painted below the buildings.
for x, y, t in [
    (789, 653.5, 0.27),
    (835, 665.8, 0.27),
    (709, 631, 0.27),
    (884, 774, 1.64),
    (891, 716, 1.7),
    (668, 619, 0.28),
    (635, 610.6, 0.28),
]:
    for k in range(-3, 4):
        area(rect(*pos(x, y, 0, k * 0.66, t), 2, 0.34, t), "#f7f1db", 200)
# beach promenade
prom = [(x - 24, y) for x, y in shore]
line(prom, 3, "#e2ca95", 200)
for x, y, t in sample(prom, 6.5, 2.7):
    rows.append((x, y, t))
for xx, yy, ww, dd, tt in [
    (955, 675, 80, 11, 0.26),
    (779, 840, 32, 16, -0.54),
    (933, 942, 29, 9, 0.04),
    (933, 790, 65, 69, 0.23),
    (869, 625, 48, 38, 0.35),
    (862, 910, 61, 48, 0.18),
]:
    area(rect(xx, yy, ww, dd, tt), plaza, 210)
for i in [-1, 1]:
    for j in range(5):
        x, y = pos(950, 678, (j - 2) * 13, i * 3, 0.26)
        area(rect(x, y, 11, 3.6, 0.26), "#9abb59")


# track, courts and lawns
def track(x, y, r, l):
    return [(x + r * cos(i * pi / 48), y + l + r * sin(i * pi / 48)) for i in range(49)] + [
        (x + r * cos(i * pi / 48), y - l + r * sin(i * pi / 48)) for i in range(48, 97)
    ]


area(rect(799, 586, 38, 66), "#6d9d64", 230)
area(track(799, 586, 15.4, 13), "#ce654c")
for i in range(8):
    line(track(799, 586, 15.1 - i * 0.46, 13), 0.15, "#f1a281")
area(track(799, 586, 11.55, 13), "#67a250")
for i in range(10):
    area(rect(799, 568 + 4 * i, 19, 4), "#73b155" if i % 2 else "#7fba5e")


def border(p, w=0.26, c="#fcedd4"):
    line(p + [p[0]], w, c)


border(rect(799, 586, 20, 36))
line([(789, 586), (809, 586)], 0.3, "white")
border(disk(799, 586, 3.3))
for k in [-1, 1]:
    border(rect(799, 586 + k * 15, 10, 6))


def court(x, y, t, w=8, d=13):
    area(rect(x, y, w, d, t), "#649b80", 210)
    area(rect(x, y, w * 0.73, d * 0.86, t), "#578f9c")
    border(rect(x, y, w * 0.7, d * 0.84, t), 0.15)
    line([pos(x, y, -w * 0.46, 0, t), pos(x, y, w * 0.46, 0, t)], 0.3, "#ede5cd")


for x, y, m, n, t in [(720, 562, 2, 3, 0), (640, 646, 4, 2, 0.28), (839, 614, 2, 2, 0.37)]:
    for i in range(m):
        for j in range(n):
            court(*pos(x, y, 8 * (i - (m - 1) / 2), 13 * (j - (n - 1) / 2), t), t)
for x, y, w, d in [(681, 648, 13, 20), (672, 680, 12, 17)]:
    area(rect(x, y, w + 5, d + 5, 0.25), plaza, 200)
    area(rect(x, y, w, d, 0.25), "#2ebace")
    for i in range(6):
        line([pos(x, y, i * 2 - 5, b, 0.25) for b in [-d / 2, d / 2]], 0.23, "#b4e7cf")
# geometry in plan coordinates
V = []
F = []
C = []
bans = []
occl = []
footprints = []


def poly(p, c):
    n = len(V)
    V.extend(p)
    F.extend([(n, n + i, n + i + 1) for i in range(1, len(p) - 1)])
    C.extend([c] * len(p))


def box(x, y, z, w, d, h, c, t=0, top=None):
    p = rect(x, y, w, d, t)
    n = len(V)
    V.extend([(a, b, z + k) for k in (0, h) for a, b in p])
    C.extend([c] * 8)
    for i in range(4):
        j = (i + 1) % 4
        F.extend([(n + i, n + j, n + j + 4), (n + i, n + j + 4, n + i + 4)])
    if not top:
        F.extend([(n + 4, n + 5, n + 6), (n + 4, n + 6, n + 7)])
    else:
        poly([(a, b, z + h) for a, b in p], top)


def cylinder(x, y, z, r, h, c, n=36, r2=None, ry=1):
    a = disk(x, y, r, n, r * ry)
    b = disk(x, y, r2 or r, n, (r2 or r) * ry)
    p = [(u, v, z) for u, v in a]
    q = [(u, v, z + h) for u, v in b]
    for i in range(n):
        poly([p[i - 1], p[i], q[i], q[i - 1]], c)
    poly(q, c)


def finish(name):
    a = np.asarray(V, dtype=np.float32)
    a[:, 1] *= -1
    np.savez(name + ".npz", v=a, f=np.array(F, np.int32)[:, ::-1], c=np.array(C, np.uint32))
    print(name, len(V), len(F), flush=True)
    V.clear()
    C.clear()
    F.clear()


brick = 0xB35A42
stone = 0xE9D7B4
white = 0xFFF5DE
roof = 0x367B6B
glass = 0x335568
dark = 0x414B49


def built(x, y, w, d, t):
    p = rect(x, y, w + 2, d + 2, t)
    block.polygon(pts(p, 2), fill=255)
    occl.append(rect(x, y, w + 0.3, d + 0.3, t))
    footprints.append([x, y, w, d, t])


def wing(x, y, w, d, h, t=0, c=brick, rt=roof, rich=True, z=0, flat=False):
    built(x, y, w, d, t)
    area(rect(x, y, w + 2, d + 2, t), "#dbcdb5", 255)
    box(x, y, z, w + 0.3, d + 0.3, 1.65, stone, t)
    box(x, y, z + 1.65, w, d, h - 1.65, c, t)
    box(x, y, z + 1.49, w + 0.43, d + 0.43, 0.18, white, t)
    box(x, y, z + h - 0.48, w + 0.38, d + 0.38, 0.42, stone, t)
    if not flat:
        a = rect(x, y, w + 1, d + 1, t)
        b = rect(x, y, w - 2.85, d - 2.85, t)
        for i in range(4):
            poly(
                [
                    (*a[i - 1], z + h),
                    (*a[i], z + h),
                    (*b[i], z + h + 0.91),
                    (*b[i - 1], z + h + 0.91),
                ],
                rt,
            )
        box(x, y, z + h + 0.8, w - 2.88, d - 2.88, 0.11, 0xDEDACA, t)
        if rich and c == brick:
            for side in [-1, 1]:
                box(
                    *pos(x, y, 0, side * (d * 0.5 + 0.4), t),
                    z + h - 0.1,
                    w + 1,
                    0.22,
                    0.18,
                    0x24584A,
                    t
                )
                box(
                    *pos(x, y, 0, side * (d * 0.5 - 1.42), t),
                    z + h + 0.85,
                    w - 2.6,
                    0.2,
                    0.22,
                    0x49826B,
                    t
                )
                for idx in range(int(w * 2)):
                    a0 = -w * 0.5 + 0.4 + idx * 0.5
                    if abs(a0) > w * 0.5 - 1.4:
                        continue
                    poly(
                        [
                            (*pos(x, y, a0 + j, side * (d * 0.5 + dr), t), z + h + dh)
                            for j, dr, dh in [
                                (0, 0.48, 0.03),
                                (0.073, 0.48, 0.03),
                                (0.073, -1.4, 0.94),
                                (0, -1.4, 0.94),
                            ]
                        ],
                        0x548B78,
                    )
        if rich:
            for i in range(int(w / 6)):
                u, v = pos(x, y, R(-0.36, 0.36) * w, R(-0.15, 0.15) * d, t)
                box(u, v, z + h + 0.92, 1.5, 1, 0.45, 0xB9C0B6, t)
    else:
        box(x, y, z + h, w + 0.45, d + 0.45, 0.32, rt, t)
    for j in range(4):
        l, k = (w, d) if j % 2 == 0 else (d, w)
        a = t + j * pi / 2
        u, v = pos(x, y, 0, -k / 2 - 0.018, a)
        count = max(2, round(l / (1.44 if rich else 2.3)))
        fl = max(1, round((h - 2) / 1.5))
        for f in range(fl):
            zz = z + 1.91 + (h - 2.42) / fl * f

            def pane(s, e, hh, col):
                p = pos(u, v, s, 0, a)
                q = pos(u, v, e, 0, a)
                poly([(*p, zz), (*q, zz), (*q, zz + hh), (*p, zz + hh)], col)

            if not rich:
                pane(-l * 0.46, l * 0.46, 0.76, 0x58767B)
                continue
            for i in range(count):
                b = ((i + 0.5) / count - 0.5) * l
                wid = l / count * 0.267
                pane(b - wid, b + wid, 0.87, pick([0x395567, 0x4A6874, 0x5B7780, 0x7495A0]))
                # Lintels, mullions and warm brick piers
                if x > 740:
                    box(
                        *pos(u, v, b, -0.035, a),
                        zz - 0.065,
                        2 * wid + 0.115,
                        0.18,
                        0.072,
                        0xE5B388,
                        a
                    )
                    box(*pos(u, v, b, -0.021, a), zz, 0.038, 0.054, 0.87, 0xC4C0A8, a)
                    box(*pos(u, v, b, -0.028, a), zz + 0.64, 2 * wid, 0.052, 0.042, 0xADC2C1, a)
        if rich:
            for i in range(1, count, 3):
                b = (i / count - 0.5) * l
                box(*pos(u, v, b, 0.02, a), z + 1.6, 0.17, 0.26, h - 2, 0xDF9370, a)
            for i in range(round(l / 2.35)):
                b = ((i + 0.5) / round(l / 2.35) - 0.5) * l
                p, q = pos(u, v, b - 0.72, -0.16, a), pos(u, v, b + 0.72, -0.16, a)
                poly(
                    [(*p, z + 0.05), (*q, z + 0.05), (*q, z + 0.88)]
                    + [
                        (
                            *pos(u, v, b + 0.72 * cos(k * pi / 6), -0.16, a),
                            z + 0.88 + 0.57 * sin(k * pi / 6),
                        )
                        for k in range(1, 7)
                    ],
                    0x4E4940,
                )


def link(a, b, d, h, *args, **kw):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    wing((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, hypot(dx, dy) + 0.4, d, h, atan2(dy, dx), *args, **kw)


def quad(x, y, w, d, h, t, b=7, split=False, rich=True):
    area(rect(x, y, w + b + 5, d + b + 5, t), plaza, 233)
    area(rect(x, y, w - b - 2, d - b - 2, t), "#a2bf6f", 255)
    for i in (-1, 1):
        wing(*pos(x, y, 0, i * d / 2, t), w + b, b, h, t, rich=rich)
        wing(*pos(x, y, i * w / 2, 0, t), d - b, b, h, t + pi / 2, rich=rich)
    if split:
        wing(x, y, d - b, b, h - 0.85, t + pi / 2, rich=rich)
    for i in (-1, 1):
        u, v = pos(x, y, 0, i * (d + b) / 2, t)
        built(*pos(u, v, 0, i * 1.4, t), 7.2, 3.1, t)
        box(u, v, 0, 6, 2, h - 0.5, brick, t)
        box(u, v, h - 0.55, 6.3, 2.4, 0.45, stone, t)
        for j in range(4):
            box(
                *pos(u, v, 0, i * (1.2 + j * 0.46), t),
                0,
                6.6 + j * 0.23,
                0.64,
                0.72 - j * 0.17,
                stone,
                t
            )
        if rich:
            for k in [-2.3, -1.15, 0, 1.15, 2.3]:
                box(*pos(u, v, k, i, t), 0.75, 0.77, 0.09, h - 2, glass, t)
            for k in [-2.85, -1.7, -0.58, 0.58, 1.7, 2.85]:
                box(*pos(u, v, k, i * 1.09, t), 0.5, 0.20, 0.32, h - 1.2, stone, t)
            box(*pos(u, v, 0, i * 1.25, t), 3.1, 6.16, 1.12, 0.23, white, t)


quad(964, 631, 41, 16, 9, 0.28, 6, True)
quad(951, 666, 52, 19, 11, 0.26, 7.8, True)
quad(934, 723, 53, 21, 12, 0.245, 8, True)
quad(924, 786, 41, 57, 11.8, 0.225, 8)
quad(929, 780, 19, 25, 13.7, 0.225, 5.9)
wing(915, 842, 23, 10, 14, 0.24)
wing(907, 850, 14, 7, 11, 1.81)
wing(927, 849, 12, 8, 10.5, 1.81)
link((853, 872), (868, 858), 8, 7)
link((868, 858), (878, 860), 8, 7)
ring = [(841, 892), (865, 897), (872, 912), (851, 924), (830, 917), (828, 903)]
for i in range(len(ring)):
    link(ring[i - 1], ring[i], 8, 8.7)
link((864, 897), (882, 907), 7, 8.5)
link((882, 907), (878, 921), 8, 8.5)
link((828, 903), (819, 921), 8, 8)
link((928, 875), (922, 913), 9, 11)
link((922, 913), (939, 921), 8, 11)
link((939, 921), (944, 873), 7, 8)


# Concept gate and tree-lined forecourt near Zhongshan Square
def arch(x, y, z, t, r, width, c):
    for k in range(22):
        pts0 = []
        for j, a in [(k, r), (k + 1, r), (k + 1, r + width), (k, r + width)]:
            pts0.append((*pos(x, y, 0, a * cos(j * pi / 22), t), z + a * sin(j * pi / 22)))
        poly(pts0, c)


def gate(x, y, t):
    def piece(px, py, h, w, d, z, c):
        box(*pos(x, y, px, py, t), h, w, d, z, c, t)

    for side in [-1, 1]:
        for span, top in [(3.36, 6.65), (7.14, 5.4)]:
            yy = span * side
            for z, w, h, c in [
                (0, 1.32, 0.37, 0x897E69),
                (0.37, 1.11, 0.64, stone),
                (1, 0.87, top - 1, 0xE0D2B6),
                (top - 0.3, 1.16, 0.31, white),
                (top, 1.32, 0.18, stone),
                (top + 0.18, 0.72, 0.43, white),
            ]:
                piece(0, yy, z, w, w, h, c)
        for j in range(5):
            piece(0, side * (8 + j * 1.7), 0, 0.48, 1.73, 1.18, brick)
        piece(0, side * 11.3, 1.15, 0.92, 8.5, 0.25, roof)
        piece(0, side * 15.5, 0, 1.1, 1.1, 2.3, stone)
    for ym, span, top in [(0, 7.4, 6.37), (-5.28, 4, 5.17), (5.28, 4, 5.17)]:
        piece(0, ym, top - 1.56, 0.66, span, 1.56, 0xB45939)
        piece(0, ym, top - 1.6, 1.1, span, 0.19, white)
        for j in range(5):
            piece(
                0,
                ym,
                top - 0.13 + j * 0.13,
                2.12 - 0.38 * j,
                span + 1.02 - 0.2 * j,
                0.145,
                roof if j else 0x25554A,
            )
        piece(0, ym, top + 0.52, 0.24, span + 0.46, 0.19, 0x346656)
        for j in [-1, 1]:
            piece(0, ym + j * (span * 0.5 + 0.1), top + 0.63, 0.31, 0.21, 0.27, roof)
            piece(0.38, ym + j * (span * 0.5 - 0.22), top - 1.36, 0.2, 0.13, 1.24, stone)
        if not ym:
            piece(0.39, 0, top - 1.34, 0.15, 5.96, 1.22, 0xFFE0A1)
            piece(0.49, 0, top - 1.28, 0.13, 5.81, 1.09, 0x164239)
        else:
            piece(0.38, ym, top - 1.22, 0.23, 2.7, 0.73, stone)
    for side in [-1, 1]:
        for j in range(5):
            piece(1.35, side * (3.86 + j * 0.7), 0, 0.25, 0.27, 0.55, 0x595B50)
            piece(1.35, side * (3.86 + j * 0.7), 0.46, 0.29, 0.31, 0.07, 0xD4AD61)


gate(990, 697, 0.26)
area(rect(990, 697, 30, 21, 0.26), "#dbccb4", 255)
for i in range(-10, 11):
    line([pos(990, 697, i * 1.45, j, 0.26) for j in [-10, 10]], 0.15, "#cdbb9f")
for i in [-1, 1]:
    for j in [2.2, 4.8, 8.4]:
        line([pos(990, 697, k, j * i, 0.26) for k in [-15, 15]], 0.28, "#a99980")
for k in [-1, 1]:
    for j in range(-2, 3):
        if j == -2:
            continue
        x, y = pos(990, 697, j * 5.2, k * 9, 0.26)
        box(x, y, 0, 4, 1.28, 0.38, stone, 0.26)
        box(x, y, 0.39, 3.95, 1.24, 0.42, 0x54823E, 0.26)
        for q in range(12):
            box(
                *pos(x, y, q * 0.32 - 1.83, 0.14 * sin(q), 0.26),
                0.79,
                0.27,
                0.42,
                0.11 + 0.1 * cos(q),
                0xDE7359 if k == 1 else 0xF6B554,
                0.25
            )


# Haiqin, eastern arcade and forecourt on the bay
def gallery(x, y, t):
    for iz in range(11):
        box(
            *pos(x, y, 2.36 + iz * 0.28, 0, t),
            0,
            0.34,
            14 + iz * 0.22,
            1.25 - iz * 0.111,
            0xE1CAA8,
            t
        )
    box(x, y, 0, 4.6, 13.6, 1.26, stone, t)
    for j in range(-2, 3):
        yy = j * 2.52
        box(*pos(x, y, 0.1, yy, t), 1.26, 0.2, 2.39, 3.41, 0x2A413D, t)
        for zz in [2.84, 3.1]:
            box(*pos(x, y, 0.17, yy, t), zz, 0.19, 2.39, 0.065, 0xCCAB7A, t)
        for q in [-1, 0, 1]:
            box(*pos(x, y, 0.2, yy + q * 0.74, t), 1.26, 0.16, 0.06, 3.41, stone, t)
        arch(*pos(x, y, 2.21, yy, t), 3.78, t, 1, 0.24, 0xF2DFB2)
    for j in range(-3, 3):
        yy = (j + 0.5) * 2.52
        for z, w, h, c in [
            (1.25, 0.58, 0.57, stone),
            (1.82, 0.39, 1.92, white),
            (3.74, 0.54, 0.19, stone),
            (4.83, 0.48, 0.36, white),
        ]:
            box(*pos(x, y, 1.99, yy, t), z, w, w, h, c, t)
    for h, w, c in [
        (5, 2.8, stone),
        (5.23, 3.45, roof),
        (5.46, 2.27, 0x397967),
        (5.69, 1.26, 0x377161),
    ]:
        box(*pos(x, y, 1.22, 0, t), h, w, 13.8, 0.25, c, t)


gallery(*pos(924, 786, 24.5, 0, 0.225), 0.225)
finish("Haiqin")


# Teaching complex and the two rotundas shown as planned on the 2024 campus map
def rotunda(x, y, r, h):
    occl.append(disk(x, y, r + 2))
    area(disk(x, y, r + 4), plaza, 255)
    cylinder(x, y, 0, r + 1, 1.2, stone, 64)
    cylinder(x, y, 1, r - 1, h - 1, glass, 64)
    for j in range(6):
        cylinder(x, y, 1 + j * (h - 1) / 6, r - 0.87, 0.105, 0xCCAB7F, 96)
    for j in range(6):
        cylinder(x, y, 0.2 * j, r + 3 - j * 0.36, 0.21, 0xD4C4A8, 96)
    for i in range(48):
        t = i * pi / 24
        box(
            x + (r - 0.5) * cos(t),
            y + (r - 0.5) * sin(t),
            1,
            1.35,
            0.55,
            h - 1,
            stone if i % 2 else white,
            t,
        )
    cylinder(x, y, h - 0.65, r + 0.25, 0.95, white, 64)
    cylinder(x, y, h + 0.3, r, 0.92, 0x536777, 64, r - 0.9)
    cylinder(x, y, h + 1.22, r - 0.9, 0.24, 0x364E61, 64)
    for i in range(96):
        a = 2 * pi * i / 96
        box(
            x + (r * 0.75) * cos(a),
            y + r * 0.75 * sin(a),
            h + 1.47,
            r * 0.452,
            0.078,
            0.07,
            0x778888,
            a,
        )
    for rad in [0.51, 0.24]:
        cylinder(x, y, h + 1.5, r * rad, 0.32, 0xA9BAC1, 48)
        cylinder(x, y, h + 1.82, r * rad - 0.45, 0.08, 0x637D88, 48)


# Continuous upper gallery over three actual openings in the long block.
# Only the solid segments at ground level are exported as colliders.
def axis(y):
    return 761.8 + (y - 584) * 0.0393


def teaching_block(a, b):
    y = (a + b) / 2
    x = axis(y)
    length = (b - a) * 1.00077
    wing(x, y, length, 14, 8.7, 1.531, white, 0x73B1AE, True, flat=True)
    for j in (-1, 1):
        for lev in [2.8, 4.25, 5.75, 7.2]:
            box(x + 7.11 * j, y, lev, 0.36, length, 0.104, 0xBDB9AC, -0.04)
        box(x + 6.19 * j, y, 8.9, 1.35, length, 0.75, white, -0.04)
        for k in np.arange(a + 1.6, b - 0.9, 4.8):
            box(axis(k) + 7 * j, k, 0, 1.2, 0.52, 9, white, -0.04)


start = 565
for y, width in portals:
    teaching_block(start, y - width / 2)
    x = axis(y)
    start = y + width / 2
    box(x, y, 3.9, 14.4, width + 0.55, 4.8, white, -0.04)
    box(x, y, 8.7, 14.65, width + 0.7, 0.34, 0x73B1AE, -0.04)
    for sign in (-1, 1):
        box(x + 6.2 * sign, y, 8.9, 1.35, width + 0.6, 0.75, white, -0.04)
        for z0 in (4.42, 5.84, 7.26):
            box(x + 7.21 * sign, y, z0, 0.1, width - 0.6, 0.86, glass, -0.04)
        for k in np.arange(-width / 2 + 0.25, width / 2, 2.18):
            box(axis(y + k) + 7.28 * sign, y + k, 4.12, 0.14, 0.14, 4.36, stone, -0.04)
        k = y + sign * (width / 2 + 0.88)
        box(axis(k), k, 0, 16.3, 1.36, 10, 0xCE7656, -0.04)
        box(axis(k), k, 10, 16.65, 1.6, 0.37, white, -0.04)
    for k in [-4, 0, 4]:
        box(x + k, y, 3.83, 0.38, width * 0.8, 0.068, 0xFFE0AC, -0.04)
teaching_block(start, 752)
rotunda(760, 543, 19.8, 11.3)  # 206, planned library
rotunda(770, 777, 18.4, 10.6)  # 203, planned museum
# 202, current library with two south-facing wings
link((768, 807), (751, 823), 9, 14, stone, white, False, flat=True)
link((770, 807), (790, 823), 9, 14, stone, white, False, flat=True)
cylinder(715, 744, 0.1, 13, 5.5, stone, 48, 14, 1.16)
cylinder(715, 744, 5.6, 14, 2, white, 48, 10, 1.16)
cylinder(715, 744, 7.65, 9, 1.4, 0xB6CCD0, 48, 6.8, 1.16)
for x, y in [(802, 724), (790, 722), (812, 726)]:
    wing(x, y, 22, 7, 7.5, 1.59, brick, roof, False)
wing(817, 585, 31, 4, 3.5, pi / 2, white, white, False, flat=True)
wing(866, 624, 36, 23, 8, 0.37, stone, white, False, flat=True)
for i in range(-3, 4):
    box(*pos(866, 624, i * 4.5, 0, 0.37), 8.25, 3.95, 21, 1.6 - 0.12 * i * i, 0xC0D7D6, 0.37)
for x, y, w in [(853, 567, 31), (899, 592, 27), (877, 580, 13)]:
    wing(x, y, w, 8, 23 if w > 20 else 7, 0.47, 0xC57557, 0x67837E)
for i in range(7):
    wing(680 + 5 * sin(i * 0.65), 483 + i * 15, 21, 6.5, 10, -0.02, 0xF4CAAC, 0xBB7154, False)
    if i in [1, 3, 4, 5]:
        wing(658, 481 + i * 15, 15, 6.3, 10, -0.04, stone, 0xC9724F, False)
for i in range(7):
    wing(549 - i * 3.4, 435 + i * 15, 20, 6.4, 10, 0.17, 0xFFD1AD, 0xAF6050, False)
for i in range(5):
    x, y = pos(454, 548, 32 * i, 0, 0.28)
    wing(x, y, 19, 7.4, 10, 0.28, brick, roof, False)
for x, y, w, d in [
    (476, 615, 17, 21),
    (521, 630, 35, 21),
    (565, 624, 16, 15),
    (597, 634, 14, 24),
    (493, 584.6, 37, 7),
    (564, 543, 18, 10),
]:
    quad(x, y, w, d, 9, 0.28, 5.5, False, False)
for i in range(3):
    link((358, 574), pos(358, 574, 26, 0, 2 * pi * i / 3 - pi / 2), 11, 12, brick, roof, False)
for x, y in [(393, 478), (402, 456), (395, 431), (582, 313), (570, 292), (555, 284)]:
    wing(x, y, 19, 7, 15, 0.36, stone, 0xC47354, False)
finish("Teaching")
# nearby district
for i in range(17):
    for j in range(13):
        x = 830 + i * 22 + R(-3, 3)
        y = 140 + j * 31 + R(-4, 4)
        if y > 492 + 0.5 * (x - 837) or x > coast(y) - 69:
            continue
        if random.random() < 0.23:
            continue
        h = R(10, 35) if j < 8 else R(5, 15)
        if i in [3, 4, 6, 7] and j in [6, 7, 8]:
            h = R(31, 45)
        box(x, y, 0, 13, 8, h, pick([0xDED1BC, 0xE3DACA, 0xBBB9AE, 0xC9B698]), 0.14, 0xD8D7C7)
        box(x, y, h, 6, 4, 1.3, 0xADACA0, 0.14)
        for k in range(int(h / 3)):
            box(x, y, k * 3 + 1, 13.15, 8.15, 1.2, 0x87969B, 0.14)
for i in range(11):
    for j in range(8):
        x = 709 + i * 21 + R(-2, 2)
        y = 968 + j * 21 + 0.22 * (x - 810)
        if x > 910 or x < 733 or y < 955 or random.random() < 0.28:
            continue
        h = R(6, 19)
        wing(
            x,
            y,
            R(10, 16),
            R(6, 9),
            h,
            0.18,
            pick([0xE8C8A1, 0xEFD1B2, 0xDBAB83]),
            pick([0xAF7257, 0x987861, 0x818D88]),
            False,
        )
for x, y, t in cars:
    if x > coast(y) - 13:
        continue
    box(x, y, 0.12, 1.89, 0.77, 0.54, pick([0xF5F2E3, 0x454F56, 0xFAF6EB, 0xE56B32, 0x5097AA]), t)
    box(x, y, 0.65, 1.09, 0.68, 0.21, glass, t)
finish("Bay")


# topography
def noise(h, w, scale):
    return np.asarray(
        Image.fromarray(
            rng.normal(size=(round(h / scale) + 2, round(w / scale) + 2)).astype("f")
        ).resize((w, h), Image.Resampling.BICUBIC)
    )


size = 2400
offset = 920
mask = Image.new("L", (size, size))
dom = [
    (-900, -900),
    (885, -910),
    (822, 490),
    (808, 492),
    (729, 501),
    (720, 512),
    (697, 453),
    (657, 441),
    (636, 527),
    (621, 558),
    (579, 532),
    (553, 515),
    (575, 419),
    (629, 332),
    (602, 282),
    (545, 257),
    (512, 305),
    (510, 430),
    (488, 523),
    (447, 521),
    (424, 504),
    (421, 413),
    (376, 406),
    (376, 485),
    (359, 523),
    (309, 550),
    (301, 601),
    (376, 616),
    (408, 625),
    (441, 663),
    (479, 674),
    (595, 674),
    (650, 710),
    (667, 774),
    (645, 906),
    (598, 1014),
    (558, 1250),
    (570, 1450),
    (-910, 1450),
]
ImageDraw.Draw(mask).polygon([(x + offset, y + offset) for x, y in dom], fill=255)
dist = gaussian_filter(distance_transform_edt(np.asarray(mask) > 0).astype("f"), 8)
Y, X = np.mgrid[-offset : size - offset, -offset : size - offset].astype("f")
hills = (1 - np.exp(-dist / 99)) * (
    90
    + noise(size, size, 123) * 30
    + noise(size, size, 49) * 10
    + noise(size, size, 16) * 4
    + noise(size, size, 5) * 1.4
)
hills += (
    np.clip((dist - 60) / 180, 0, 1) * 49
    + np.clip(1 - ((X - 748) / 164) ** 2 - ((Y - 341) / 173) ** 2, 0, 1) ** 2 * 38
)
hills *= np.clip(dist / 8, 0, 1)
hills += np.maximum(0, 1 - ((X - 777) / 55) ** 2 - ((Y - 771) / 58) ** 2) ** 2 * 3.6
hills += np.clip((148 - Y) / 120, 0, 1) * (60 + 18 * noise(size, size, 50))
hills -= 0.55
# Cut the paths through the foothills and keep bridge approaches level.
corridor = Image.new("L", (size, size))
for w0, ps in streets:
    ImageDraw.Draw(corridor).line(
        [(int(x + offset), int(y + offset)) for x, y in ps],
        fill=255,
        width=round(w0 + 12),
        joint="curve",
    )
gap = distance_transform_edt(np.asarray(corridor) == 0)
hills = np.minimum(hills, -0.55 + gap**2 * 0.085)


def high(x, y):
    return float(hills[int(y) + offset, int(x) + offset])


def grid(name, xs, ys, z, col):
    xx, yy = np.meshgrid(xs, ys)
    verts = np.stack([xx, -yy, z], axis=-1).reshape(-1, 3).astype("f")
    n = len(xs)
    a = np.arange(xx.size, dtype=np.int32).reshape(xx.shape)[:-1, :-1].ravel()
    fs = np.concatenate(
        [np.stack([a, a + n, a + 1], axis=1), np.stack([a + n, a + n + 1, a + 1], axis=1)]
    )
    np.savez(name + ".npz", v=verts, f=fs, c=col.reshape(-1, 3))


xs = np.r_[np.arange(-900, 180, 7), np.arange(180, 880, 2), np.arange(880, 1320, 7)]
ys = np.r_[np.arange(-900, 160, 7), np.arange(160, 990, 2), np.arange(990, 1450, 7)]
hh = hills[np.ix_(ys + offset, xs + offset)]
m = noise(*hh.shape, 7) * 0.13 + noise(*hh.shape, 2) * 0.073 + noise(*hh.shape, 19) * 0.16
colors = np.clip(
    np.array([57, 121, 75])
    + m[:, :, None] * [76, 90, 28]
    + np.clip(hh[:, :, None] / 135, 0, 1) * [2, 7, 9],
    15,
    252,
).astype(np.uint8)
grid("Mountains", xs, ys, hh, colors)
# trees
from scipy.spatial import ConvexHull

unit = rng.normal(size=(17, 3))
unit /= np.linalg.norm(unit, axis=1, keepdims=True)
unit = np.vstack([unit, np.eye(3), -np.eye(3)])
hull = ConvexHull(unit)
tri = hull.simplices.copy()
tri[
    (
        np.cross(unit[tri[:, 1]] - unit[tri[:, 0]], unit[tri[:, 2]] - unit[tri[:, 0]])
        * unit[tri[:, 0]]
    ).sum(1)
    < 0
] = tri[
    (
        np.cross(unit[tri[:, 1]] - unit[tri[:, 0]], unit[tri[:, 2]] - unit[tri[:, 0]])
        * unit[tri[:, 0]]
    ).sum(1)
    < 0,
    ::-1,
]
forest = []


def tree(x, y, z, r, pal, tall=1):
    forest.append([x, y, z, r, pick(pal), tall])


garden = [0x4A923F, 0x619F42, 0x60913D, 0x478347, 0x399158, 0x348459, 0x87B642, 0x85AA3B, 0x5B9739]
wild = [0x327956, 0x4C8C46, 0x377D46, 0x558E45, 0x418650, 0x2D7649, 0x40884B]
ma = np.asarray(ms)


def free(x, y):
    return 0 < x < W and 0 < y < H and ma[int(2 * y), int(2 * x)] == 0


def palm(x, y, r):
    h = r * 3.1
    cylinder(x, y, 0, 0.14, h, 0x735537, 5, 0.095)
    for j in range(8):
        t = 2 * pi * j / 8 + R(-0.23, 0.23)
        a, b = pos(x, y, r * 0.67, 0, t)
        u, v = pos(x, y, r * 1.33, 0, t)
        c = pick(garden)
        for k in [-1, 1]:
            poly(
                [
                    (x, y, h - 0.18),
                    (*pos(a, b, 0, 0.27 * r * k, t), h + 0.26 * r),
                    (u, v, h + R(-0.55, 0.16) * r),
                    (a, b, h + 0.45 * r),
                ],
                c,
            )


for i in [-1, 1]:
    for j in [-1, 1, 2]:
        palm(*pos(990, 697, j * 5.2, i * 9, 0.26), 1.36)


# Provide clearance even from overhanging branches at eye level.
def on_path(x, y, margin):
    return 0 <= x < 1320 and 0 <= y < 1320 and gap[round(y) + offset, round(x) + offset] < margin


for x, y, t in rows:
    if not free(x, y) or high(x, y) > 0.3 or x > coast(y) - 15:
        continue
    if x > coast(y) - 34 or (905 < x < 988 and 673 < y < 711):
        palm(x, y, R(1.15, 1.86))
    else:
        r = R(1.27, 1.94)
        tree(x, y, 0.85, r, garden, R(0.89, 1.41))
        box(x, y, 0, 0.28, 0.28, r + 1, 0x71553A)
for x, y in rng.uniform([250, 85], [1240, 1290], (70000, 2)):
    if not free(x, y) or x > coast(y) - 37 or high(x, y) > 0.2:
        continue
    if x > 800 and y > 935 and x < 912 and y < 959:
        continue
    if (x > 957 and y > 596) or (x > 875 and 620 < y < 950):
        if random.random() < 0.7:
            continue
    r = R(0.8, 2.5)
    tree(
        x,
        y,
        0.06,
        r,
        garden if random.random() > 0.033 else [0xDA7150, 0xE8A74B, 0xD98778],
        R(0.8, 1.48),
    )
for x, y in rng.uniform([56, 65], [855, 1160], (47500, 2)):
    z = high(x, y)
    if z < 0 or on_path(x, y, 3) or (704 < x < 835 and y > 685):
        continue
    tree(x, y, z - 1.72, R(2.3, 5.8), wild, R(0.76, 1.22))
for x, y in rng.uniform([728, 706], [830, 808], (530, 2)):
    if 0 < high(x, y) < 4 and (x - 770) ** 2 + (y - 777) ** 2 > 22**2 and free(x, y):
        tree(x, y, high(x, y) - 0.3, R(1.2, 2.56), wild)
for x, y in rng.uniform([538, 980], [730, 1230], (3150, 2)):
    if free(x, y) and high(x, y) < 0.2:
        tree(x, y, 0.2, R(1.1, 3.4), wild)
for x, y in rng.uniform([873, 68], [1190, 550], (4800, 2)):
    if free(x, y) and x < coast(y) - 68:
        tree(x, y, 0.2, R(1.1, 3.25), wild)
# Paving, striped bridge deck and shallow, obstruction-free abutments.
for j in range(37):
    x, y = pos(951, 790, j * 0.14, (j - 18) * 1.7, 0.225)
    palm(x, y, 1.14) if j % 3 == 0 and free(x, y) else None
for a, b in [bridge]:
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    t = atan2(dy, dx)
    for j in [-1, 1]:
        box(
            *pos((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0, j * 1.49, t),
            0,
            hypot(dx, dy) - 6,
            0.33,
            0.71,
            0xCBAC7A,
            t
        )
# balustrades, lanterns and long walks
for a, b in [bridge]:
    t = atan2(b[1] - a[1], b[0] - a[0])
    l = hypot(b[0] - a[0], b[1] - a[1])
    box(*pos(*a, l / 2, 0, t), 0.03, l - 5, 3.33, 0.19, 0xBDA681, t)
    for i in np.arange(2.6, l - 2.6, 0.85):
        box(*pos(*a, i, 0, t), 0.22, 0.038, 2.98, 0.008, 0x967957, t)
    for tip, direction in [(a, 1), (b, -1)]:
        poly(
            [
                (*pos(*tip, direction * u, v, t), h0)
                for u, v, h0 in [
                    (0, -1.52, 0.012),
                    (0, 1.52, 0.012),
                    (2.5, 1.52, 0.222),
                    (2.5, -1.52, 0.222),
                ]
            ],
            0xDBBF96,
        )
    for j in [-1, 1]:
        for i in np.arange(3, l - 2.5, 2):
            box(*pos(*a, i, 1.52 * j, t), 0.67, 0.17, 0.17, 0.4, 0xF6DEB8, t)
        box(*pos(*a, l / 2, 1.52 * j, t), 0.93, l - 6, 0.19, 0.12, 0x815640, t)
# Reserve an eye-level corridor around every route, including turns.
from scipy.spatial import cKDTree

spine = np.concatenate(
    [
        np.linspace(a, b, int(hypot(a[0] - b[0], a[1] - b[1]) * 4) + 2)
        for _, ps in streets
        for a, b in zip(ps, ps[1:])
    ]
)
centre = cKDTree(spine)
for ps, width, fast in roads:
    if width < 4:
        continue
    for x, y, t in sample(ps, 11, width / 2 + 0.54):
        if (940 < x < 1010 and 679 < y < 716) or any(
            hypot(x - a, y - b) < 5 for _, vertices in streets for a, b in vertices
        ):
            continue
        if not (350 < x < 1100 and 458 < y < 935):
            continue
        if centre.query([x, y])[0] < 1.6:
            continue
        box(x, y, 0, 0.1, 0.1, 2.66, 0x3F5455)
        box(x, y, 2.66, 0.56, 0.5, 0.15, 0x364344, t)
        box(x, y, 2.49, 0.42, 0.4, 0.17, 0xFFD68E, t)
# Split decorative crowns by the waterfront into small, overlapping clusters.
cluster = random.Random(917)
for x, y, z, r, col, tall in list(forest):
    if r > 2.6 or x < 726 or x > 980 or not 500 < y < 880:
        continue
    for j in range(7):
        a = 2 * pi * j / 7
        u = cluster.uniform(0.55, 0.83) * r
        forest.append(
            [
                x + cos(a) * u,
                y + sin(a) * u,
                z + tall * r * cluster.uniform(0.22, 0.95),
                r * cluster.uniform(0.4, 0.66),
                cluster.choice([col, col, 0x6A9941, 0x618B38]),
                tall * 0.87,
            ]
        )
# Clear the low east gate approach
forest = [v for v in forest if not (996 < v[0] < 1022 and 697 < v[1] < 709)]
clearance = centre.query(np.asarray(forest)[:, :2])[0]
forest = [v for v, d in zip(forest, clearance) if v[2] > 1.6 or d > v[3] * 1.12 + 1.05]
finish("Avenue")
import json

for side in (-1, 1):
    for span in (3.36, 7.14):
        footprints.append([*pos(990, 697, 0, span * side, 0.26), 1.32, 1.32, 0.26])
    for j in range(-1, 3):
        footprints.append([*pos(990, 697, j * 5.2, 9 * side, 0.26), 4, 1.28, 0.26])
footprints.append([*pos(924, 786, 26, 0, 0.225), 7.6, 16, 0.225])
footprints.extend([[681, 648, 13, 20, 0.25], [672, 680, 12, 17, 0.25]])
Path("buildings.json").write_text(json.dumps(footprints))
network = dict(
    streets=streets,
    stops=stops,
    bridge=bridge,
    lakes=[np.round(loop, 3).tolist() for loop in lakes],
    ellipses=[[760, 543, 22.8, 22.8], [770, 777, 21.4, 21.4], [715, 744, 14, 16.24]],
)
Path("network.json").write_text(json.dumps(network, ensure_ascii=False, separators=(",", ":")))

forest = np.array(forest)
np.save("canopy.npy", forest)
print("Trees", forest.shape, flush=True)
n = len(forest)
ang = rng.uniform(0, 6.28, (n, 1))
u, v, w = unit.T
r = forest[:, 3, None] * rng.uniform(0.84, 1.16, (n, len(unit)))
loc = np.stack(
    [
        r * (u * np.cos(ang) - v * np.sin(ang)),
        -r * (u * np.sin(ang) + v * np.cos(ang)),
        r * (1 + w) * forest[:, 5, None],
    ],
    axis=-1,
)
loc += forest[:, None, :3] * [1, -1, 1]
cl = forest[:, 4].astype("uint32")
rgb = np.stack([cl >> 16, (cl >> 8) & 255, cl & 255], axis=-1)
cc = np.clip(
    rgb[:, None, :]
    * (0.94 + w[None, :, None] * 0.16 + rng.uniform(-0.055, 0.055, (n, len(unit), 1))),
    0,
    255,
).astype(np.uint8)
np.savez(
    "Forest.npz",
    v=loc.reshape(-1, 3).astype("f"),
    f=(tri[:, ::-1] + np.arange(n)[:, None, None] * len(unit)).reshape(-1, 3).astype("i"),
    c=cc.reshape(-1, 3),
)
# offshore yachts and wake
for x, y, t, r in [
    (1073, 805, -0.97, 0.84),
    (1107, 848, -0.72, 1),
    (1134, 880, -0.81, 0.72),
    (1119, 927, -1, 0.82),
    (1181, 783, 1.98, 0.9),
    (1061, 1033, -1.31, 1),
    (1199, 967, -0.73, 1.13),
]:
    p = [pos(x, y, a * r, b * r, t) for a, b in [(-3, -1), (0, -1), (4, 0), (0, 1), (-3, 1)]]
    poly([(*q, 1.12) for q in p], white)
    for i in range(5):
        poly([(*p[i - 1], 0.16), (*p[i], 0.16), (*p[i], 1.12), (*p[i - 1], 1.12)], 0x28556A)
    box(x, y, 1, 0.13, 0.13, 9 * r, dark)
    poly([(x, y, 1.44), (x, y, 1 + 9 * r), (*pos(x, y, -3 * r, 1.3 * r, t), 1.44)], 0xFFF9E8)
    poly(
        [(*pos(x, y, 3.6 * r, 0, t), 1.45), (x, y, 1 + 7.9 * r), (*pos(x, y, 0.48, 0, t), 1.45)],
        0xFFBC62,
    )
    for j in [-1, 1]:
        line([pos(x, y, -2, j, t), pos(x, y, -11, 3.1 * j, t)], 0.36, "#c5eee3")
finish("Sails")
# The walk and the water surface use exactly the same four shorelines.
for ps in lakes:
    from scipy.spatial import Delaunay

    p = np.array(ps[:-1])
    tri = Delaunay(p).simplices
    for f in tri:
        u, v = p[f].mean(axis=0)
        inside = False
        for (x, y), (a, b) in zip(p, np.roll(p, 1, axis=0)):
            if (y > v) != (b > v) and u < (a - x) * (v - y) / (b - y) + x:
                inside = not inside
        if inside:
            poly([(x, y, 0.043) for x, y in p[f]], 0x469D9A)
finish("Lakes")
# atmospheric water color, surf and surface texture
for j in range(0, H, 120):
    y0 = j * S
    sy = min(120, H - j) * S
    sx = 320 * S
    y = np.arange(y0, y0 + sy)[:, None] / S
    x = np.arange(1000 * S, 1320 * S)[None, :] / S
    dist = x - coast(y)
    k = np.clip(dist / 155, 0, 1)[:, :, None] ** 0.62
    water = np.array([92, 206, 193]) * (1 - k) + np.array([24, 129, 161]) * k
    water += (noise(sy, sx, 92) * 3 + noise(sy, sx, 22) * 2 + noise(sy, sx, 6) * 2)[:, :, None]
    for a in [1.8, 6.2, 13.7, 24.2]:
        val = np.abs(
            dist
            - a
            - 0.95 * np.sin(y * 0.23 + a)
            - 0.51 * np.sin(y * 0.47 + a)
            - 0.4 * np.sin(y * 1.2)
            - rng.uniform(-0.48, 0.48, (sy, sx))
        )
        water += ((val < 0.7) * (1.1 + np.sin(y * 0.3 + a)) * (88 / (1 + 0.12 * a)))[:, :, None]
    ar = np.asarray(im.crop((5000, y0, 6600, y0 + sy)))
    im.paste(
        Image.fromarray(np.where((dist > 0)[:, :, None], water, ar).clip(0, 255).astype("uint8")),
        (5000, y0),
    )
draw = ImageDraw.Draw(im)
for i in range(13500):
    y = R(400, 1200)
    x = R(coast(y) + 4, 1320)
    line(
        [(x, y), (x + R(0.25, 2.15), y + R(-0.58, 0.1))],
        R(0.14, 0.38),
        pick(["#89cfc9", "#53b6bf", "#3f9db3", "#69c1c8", "#f2fbec" if i % 10 == 0 else "#62b7bd"]),
    )
for i in range(1450):
    x, y = R(679, 887), R(644, 905)
    if im.getpixel((int(x * S), int(y * S))) == (55, 150, 152):
        line([(x, y), (x + R(0.25, 1.65), y - 0.23)], 0.21, pick(["#79bebb", "#59a2ac", "#67b4b3"]))
ao = Image.new("L", im.size)
d = ImageDraw.Draw(ao)
for ps in occl:
    d.polygon(pts(ps), fill=188)
for x, y, z, r, _, __ in forest:
    if z > 1:
        continue
    d.ellipse(
        (round((x - r) * S), round((y - r) * S), round((x + r) * S), round((y + r) * S)), fill=88
    )
ao = ao.filter(ImageFilter.GaussianBlur(1.45 * S))
for i in range(0, H, 60):
    a = (0, i * S, W * S, min(i + 60, H) * S)
    tex = np.array(im.crop(a), dtype="f")
    tex *= 1 - np.asarray(ao.crop(a))[:, :, None] / 380
    tex += (
        noise(*tex.shape[:2], 16) * 3
        + noise(*tex.shape[:2], 3) * 3
        + rng.normal(size=tex.shape[:2]) * 2.2
    )[:, :, None]
    im.paste(Image.fromarray(tex.clip(0, 255).astype("uint8")), a)
im.save("plan.png", compress_level=1)
im.resize((1200, 1200)).save("tiny.jpg")
