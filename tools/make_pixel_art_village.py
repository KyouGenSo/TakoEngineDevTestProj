"""PixelArtVillage シーン（雪の夜の村）のモデル・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_village.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
"""
import bisect
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, blob, cross, dot, noise3, normalize, smoke_alpha, sub, tube, write_particle_texture
from pixel_art_scene import Model, begin_scene, block, direction_to, glow, light, merge, particles, script, surface, write_particles, write_sky

FOLDER = "PixelArtVillage"
MOON = (21, 134, 0)               # 月の光の向き。月は、この反対の空にある
LAKE, LAKE_SIZE = (0.0, 2.0), (9.5, 7.0)
CHURCH = (-7.0, 38.0)
HILL_HEIGHT, HILL_RADIUS = 5.5, 13.0
# 種類、玄関の位置、向き、大きさ。玄関は湖を向く
HOUSES = (("house_a", (-12.6, -2.0), 278, 1.0), ("house_b", (-9.6, 11.4), 318, 1.0), ("house_c", (2.4, 13.6), 4, 1.0), ("house_a", (12.4, 9.0), 56, 0.95), ("house_b", (13.6, -3.4), 98, 0.92))
WELL = (6.2, -8.2)
SNOWMAN = (-4.6, -7.6)


def smooth(a, b, v):
    t = min(max((v - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lake_distance(x, z):
    """湖の岸で 1、真ん中で 0"""
    turn = math.atan2(z - LAKE[1], x - LAKE[0])
    wobble = 0.88 + 0.24 * noise3(math.cos(turn) * 1.4 + 3, math.sin(turn) * 1.4, 1.5)
    return math.hypot((x - LAKE[0]) / LAKE_SIZE[0], (z - LAKE[1]) / LAKE_SIZE[1]) / wobble


def terrain(x, z):
    """雪の地面の高さ。湖の所はくぼみ、教会の丘と、周りの山へ向けて上がる"""
    drift = (noise3(x * 0.22, 0.0, z * 0.22) - 0.5) * 0.7 + (noise3(x * 0.07, 4.0, z * 0.07) - 0.5) * 1.4
    flat = min(math.dist((x, z), (px + 3.0 * math.sin(math.radians(turn)), pz + 3.0 * math.cos(math.radians(turn)))) for _, (px, pz), turn, _ in HOUSES)
    drift *= smooth(4.0, 8.0, flat) * smooth(1.0, 1.6, lake_distance(x, z)) * 0.8 + 0.1
    hill = HILL_HEIGHT * (1.0 - smooth(3.5, HILL_RADIUS, math.dist((x, z), CHURCH)))
    rim = 9.0 * smooth(34.0, 62.0, math.hypot(x, z - 4.0)) * (0.55 + 0.9 * noise3(x * 0.06, 9.0, z * 0.06))
    return 0.12 + drift + max(hill, rim * (1.0 - 0.75 * smooth(14.0, 26.0, z) * (1.0 - smooth(10.0, 30.0, abs(x - CHURCH[0]))))) - 0.75 * (1.0 - smooth(0.88, 1.06, lake_distance(x, z)))


GRID = sorted({v * 1.0 for v in range(-22, 25)} | {float(v) for v in range(-66, 73, 3)})


def ground(x, z):
    """地面のメッシュの上の高さ（三角形の分け方も build_ground と同じ）"""
    i, k = (min(max(bisect.bisect_right(GRID, v) - 1, 0), len(GRID) - 2) for v in (x, z))
    u, v = (x - GRID[i]) / (GRID[i + 1] - GRID[i]), (z - GRID[k]) / (GRID[k + 1] - GRID[k])
    a, b, c, d = (terrain(GRID[i + p], GRID[k + q]) for p, q in ((0, 0), (1, 0), (0, 1), (1, 1)))
    return a + (b - a) * u + (d - b) * v if u > v else a + (c - a) * v + (d - c) * u


def model(name):
    return Model(FOLDER, name)


# ------------------------------ 地面 ------------------------------

def build_ground():
    m = model("ground")
    snow = m["snow"]
    size = len(GRID)
    for z in GRID:
        for x in GRID:
            e = 0.4
            normal = normalize((terrain(x - e, z) - terrain(x + e, z), 2 * e, terrain(x, z - e) - terrain(x, z + e)))
            snow.vertex((x, terrain(x, z), z), normal)
    for k in range(size - 1):
        for i in range(size - 1):
            a, b, c, d = k * size + i, k * size + i + 1, (k + 1) * size + i, (k + 1) * size + i + 1
            snow.triangles += [(a, d, b), (a, c, d)]

    # 踏み固めた道。家と湖の岸、井戸、教会を結ぶ
    def door(index, distance):
        _, (x, z), turn, _ = HOUSES[index]
        f = direction_to(0, turn)
        return (x - f[0] * distance, z - f[2] * distance)
    south = (0.5, -9.0)
    ways = ([door(0, 2.4), (-9.6, -6.4), south], [door(4, 2.0), (10.6, -6.6), (6.4, -6.6), south], [south, (1.4, -16.0), (0.6, -24.0)], [door(1, 2.2), (-11.0, 5.5), door(0, 2.4), (-9.6, -6.4)],
            [door(3, 1.6), (11.4, 3.4), door(4, 2.0), (10.6, -6.6)], [door(1, 2.2), (-4.6, 10.8), door(2, 2.2), (7.8, 10.0), door(3, 1.6)],
            [door(2, 2.2), (-3.4, 12.6), (-4.6, 20.0), (-5.8, 27.0), (CHURCH[0], CHURCH[1] - 5.0)])
    for w, way in enumerate(ways):
        points = []
        for a, b in zip(way, way[1:]):
            steps = max(2, int(math.dist(a, b) / 0.5))
            points += [tuple(p + (q - p) * i / steps for p, q in zip(a, b)) for i in range(steps)]
        points.append(way[-1])
        # 角を丸める
        for _ in range(14):
            points = [points[0], *((((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)) for a, b, c in zip(points, points[1:], points[2:])), points[-1]]
        rows = []
        for i, (x, z) in enumerate(points):
            before, after = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
            dx, dz = after[0] - before[0], after[1] - before[1]
            length = math.hypot(dx, dz) or 1.0
            half = 0.62 + 0.3 * noise3(i * 0.35, w * 5.0, 0.0)
            rows.append([m["path"].vertex((px, ground(px, pz) + 0.035, pz), (0.0, 1.0, 0.0)) for px, pz in ((x - dz / length * half * s, z + dx / length * half * s) for s in (1, 0, -1))])
        for a, b in zip(rows, rows[1:]):
            for s in range(2):
                m["path"].triangles += [(a[s], b[s + 1], a[s + 1]), (a[s], b[s], b[s + 1])]
    # 道の三角形は、向きを上にそろえる
    path = m["path"]
    upward = []
    for t in path.triangles:
        p = [path.positions[i] for i in t]
        upward.append(t if cross(sub(p[1], p[0]), sub(p[2], p[0]))[1] > 0 else (t[0], t[2], t[1]))
    path.triangles = upward
    m.write()

    ice = model("ice")
    x, z = LAKE
    rim = [(x + math.cos(-2 * math.pi * i / 40) * LAKE_SIZE[0] * 1.35, -0.16, z + math.sin(-2 * math.pi * i / 40) * LAKE_SIZE[1] * 1.35) for i in range(40)]
    ice["ice"].flat(*rim)
    # ひび割れと、スケートの跡
    rng = random.Random(5)
    def line(part, points, width):
        for a, b in zip(points, points[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dz) or 1.0
            nx, nz = -dz / length * width / 2, dx / length * width / 2
            corners = [(a[0] + nx, -0.145, a[1] + nz), (b[0] + nx, -0.145, b[1] + nz), (b[0] - nx, -0.145, b[1] - nz), (a[0] - nx, -0.145, a[1] - nz)]
            ice[part].flat(*(corners if cross(sub(corners[1], corners[0]), sub(corners[2], corners[0]))[1] > 0 else reversed(corners)))
    for _ in range(7):
        px, pz, turn = x + rng.uniform(-5, 5), z + rng.uniform(-3.5, 3.5), rng.uniform(0, 2 * math.pi)
        points = [(px, pz)]
        for _ in range(rng.randint(4, 7)):
            turn += rng.uniform(-0.8, 0.8)
            points.append((points[-1][0] + math.cos(turn) * rng.uniform(0.5, 1.2), points[-1][1] + math.sin(turn) * rng.uniform(0.5, 1.2)))
        line("crack", [p for p in points if lake_distance(*p) < 0.85], 0.07)
    for r, cx, cz in ((1.7, -2.4, 1.2), (1.3, 0.8, 3.4), (2.1, 2.7, 0.6)):
        line("trace", [(x + cx + math.cos(a * 0.25) * r, z + cz - 2.0 + math.sin(a * 0.25) * r * 0.7) for a in range(23)], 0.06)
    ice.write()


def build_mountains():
    """村を囲む、遠くの山。雪の面と岩の面を、傾きで分ける"""
    m, rng = model("mountains"), random.Random(9)
    count, rings = 72, ((70, 4.0), (88, 13.0), (108, 25.0), (130, 20.0), (150, 0.0))
    points = []
    for ring, (radius, height) in enumerate(rings):
        row = []
        for i in range(count):
            a = 2 * math.pi * i / count
            peak = noise3(math.cos(a) * 4.2 + 11, ring * 0.35, math.sin(a) * 4.2)
            row.append((math.cos(a) * radius * rng.uniform(0.97, 1.03), height * (0.35 + 1.25 * peak) * rng.uniform(0.86, 1.12) - (3.0 if ring == 0 else 0.0), math.sin(a) * radius * rng.uniform(0.97, 1.03) + 4))
        points.append(row)
    for lower, upper in zip(points, points[1:]):
        for i in range(count):
            k = (i + 1) % count
            for face in ((lower[i], lower[k], upper[k]), (lower[i], upper[k], upper[i])):
                n = normalize(cross(sub(face[1], face[0]), sub(face[2], face[0])))
                face = face if n[1] > 0 else (face[0], face[2], face[1])
                m["snow" if abs(n[1]) > 0.66 or rng.random() < 0.15 else "rock"].flat(*face)
    m.write()


# ------------------------------ 家と教会 ------------------------------

def quad(mesh, a, b, c, d, toward):
    """toward の側を表にした四角形"""
    n = cross(sub(b, a), sub(c, a))
    mesh.flat(*((a, b, c, d) if dot(n, toward) > 0 else (d, c, b, a)))


def gable_roof(m, x0, x1, z0, z1, eave, ridge, over, thick, part, along_x=False, lift=0.0):
    """切妻屋根。棟は Z 向き（along_x なら X 向き）。over は軒の張り出し、lift は上へずらす高さ"""
    if along_x:
        a0, a1, b0, b1 = z0, z1, x0, x1
        point = lambda a, y, b: (b, y, a)
    else:
        a0, a1, b0, b1 = x0, x1, z0, z1
        point = lambda a, y, b: (a, y, b)
    middle, half = (a0 + a1) / 2, (a1 - a0) / 2
    slope = (ridge - eave) / half
    b0, b1 = b0 - over, b1 + over
    low = eave - slope * over + lift
    for side in (-1, 1):
        edge = middle + side * (half + over)
        top = [point(edge, low + thick, b0), point(middle, ridge + lift + thick, b0), point(middle, ridge + lift + thick, b1), point(edge, low + thick, b1)]
        under = [(p[0], p[1] - thick, p[2]) for p in top]
        out = sub(point(side, 0, 0), point(0, 0, 0))
        quad(m[part], *top, (out[0] * slope, 1.0, out[2] * slope))
        quad(m[part], *under, (-out[0] * slope, -1.0, -out[2] * slope))
        quad(m[part], top[0], top[3], under[3], under[0], out)
        for i, direction in ((0, -1), (1, 1)):
            j = (0, 1) if i == 0 else (3, 2)
            quad(m[part], top[j[0]], top[j[1]], under[j[1]], under[j[0]], sub(point(0, 0, direction), point(0, 0, 0)))


def house_window(m, x, y, w, h, z=0.0):
    """正面の壁（-Z 側）の、十字の桟が入った窓。窓台に雪が積もる"""
    block(m["glow"], x - w / 2, x + w / 2, y, y + h, z - 0.03, z + 0.05)
    for a0, a1, b0, b1 in ((x - w / 2 - 0.09, x - w / 2, y - 0.09, y + h + 0.09), (x + w / 2, x + w / 2 + 0.09, y - 0.09, y + h + 0.09), (x - w / 2, x + w / 2, y + h, y + h + 0.09), (x - w / 2, x + w / 2, y - 0.09, y),
                           (x - 0.03, x + 0.03, y, y + h), (x - w / 2, x + w / 2, y + h / 2 - 0.03, y + h / 2 + 0.03)):
        block(m["wood"], a0, a1, b0, b1, z - 0.09, z)
    block(m["snow"], x - w / 2 - 0.14, x + w / 2 + 0.14, y - 0.09, y + 0.04, z - 0.24, z - 0.09)


def back_window(m, x, y, w, h, z):
    """奥の壁（+Z 側）の窓"""
    front = model("back_window")
    house_window(front, 0.0, y, w, h)
    for part, mesh in front.parts.items():
        merge(m[part], mesh, (x, 0.0, z), 180)


def side_window(m, x, z, y, w, h, side):
    """横の壁（side が -1 なら -X 側）の窓"""
    a, b = sorted((x + side * 0.03, x - side * 0.05))
    block(m["glow"], a, b, y, y + h, z - w / 2, z + w / 2)
    a, b = sorted((x, x + side * 0.09))
    for z0, z1, y0, y1 in ((z - w / 2 - 0.09, z - w / 2, y - 0.09, y + h + 0.09), (z + w / 2, z + w / 2 + 0.09, y - 0.09, y + h + 0.09), (z - w / 2, z + w / 2, y + h, y + h + 0.09), (z - w / 2, z + w / 2, y - 0.09, y),
                           (z - 0.03, z + 0.03, y, y + h), (z - w / 2, z + w / 2, y + h / 2 - 0.03, y + h / 2 + 0.03)):
        block(m["wood"], a, b, y0, y1, z0, z1)
    a, b = sorted((x + side * 0.09, x + side * 0.24))
    block(m["snow"], a, b, y - 0.09, y + 0.04, z - w / 2 - 0.14, z + w / 2 + 0.14)


def icicles(m, x0, x1, y, z, seed):
    rng = random.Random(seed)
    x = x0
    while x < x1:
        tube(m["ice"], (x, y, z), (x, y - rng.uniform(0.15, 0.45), z), 0.045, 0.01, 4)
        x += rng.uniform(0.22, 0.6)


def chimney(m, x, z, y0, y1):
    block(m["stone"], x - 0.32, x + 0.32, y0, y1, z - 0.32, z + 0.32)
    block(m["stone"], x - 0.4, x + 0.4, y1 - 0.16, y1, z - 0.4, z + 0.4)
    for sx, sz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        block(m["snow"], x + sx * 0.3 - (0.1 if sx else 0.4), x + sx * 0.3 + (0.1 if sx else 0.4), y1, y1 + 0.12, z + sz * 0.3 - (0.1 if sz else 0.4), z + sz * 0.3 + (0.1 if sz else 0.4))


def front_door(m, x, z=0.0):
    block(m["wood"], x - 0.62, x + 0.62, 0.0, 2.2, z - 0.1, z)
    block(m["door"], x - 0.5, x + 0.5, 0.1, 2.08, z - 0.13, z - 0.1)
    block(m["glow"], x - 0.18, x + 0.18, 1.45, 1.8, z - 0.15, z - 0.13)
    block(m["stone"], x - 0.8, x + 0.8, -0.3, 0.08, z - 0.75, z)
    block(m["snow"], x - 0.8, x - 0.5, 0.08, 0.18, z - 0.75, z - 0.15)


def build_houses():
    # A：木組みの家。棟は奥行きの向き
    m = model("house_a")
    block(m["stone"], -2.6, 2.6, -0.8, 0.35, 0.0, 6.0)
    block(m["wall"], -2.5, 2.5, 0.35, 2.9, 0.06, 5.94)
    m["wall"].flat((2.5, 2.9, 0.06), (-2.5, 2.9, 0.06), (0.0, 5.4, 0.06))
    m["wall"].flat((-2.5, 2.9, 5.94), (2.5, 2.9, 5.94), (0.0, 5.4, 5.94))
    for x in (-2.5, -0.95, 0.78, 2.33):
        block(m["wood"], x, x + 0.17, 0.35, 2.9, -0.02, 0.06)
    for y in (0.35, 2.8):
        block(m["wood"], -2.55, 2.55, y, y + 0.18, -0.04, 0.06)
    block(m["wood"], -0.08, 0.08, 2.98, 5.2, -0.02, 0.06)
    block(m["wood"], -1.6, 1.6, 3.85, 4.0, -0.03, 0.06)
    front_door(m, 0.0)
    house_window(m, -1.65, 1.15, 0.85, 1.0, 0.04)
    house_window(m, 1.68, 1.15, 0.85, 1.0, 0.04)
    house_window(m, -0.55, 3.1, 0.5, 0.62, 0.04)
    house_window(m, 0.55, 3.1, 0.5, 0.62, 0.04)
    for side in (-1, 1):
        for z in (1.7, 4.2):
            side_window(m, side * 2.5, z, 1.15, 0.9, 1.0, side)
        for z in (0.06, 2.9, 5.77):
            a, b = sorted((side * 2.5, side * 2.57))
            block(m["wood"], a, b, 0.35, 2.9, z, z + 0.17)
    gable_roof(m, -2.5, 2.5, 0.0, 6.0, 2.9, 5.4, 0.55, 0.14, "wood")
    gable_roof(m, -2.5, 2.5, 0.0, 6.0, 2.9, 5.4, 0.62, 0.34, "snow", lift=0.14)
    chimney(m, 1.35, 4.3, 3.2, 6.4)
    for x in (-1.4, 1.4):
        back_window(m, x, 1.15, 0.9, 1.0, 5.96)
    # 玄関の小さな屋根
    gable_roof(m, -0.85, 0.85, -1.0, 0.0, 2.35, 2.95, 0.12, 0.2, "snow")
    for x in (-0.85, 0.73):
        block(m["wood"], x, x + 0.12, 0.08, 2.35, -0.95, -0.83)
    m.write()

    # B：丸太小屋。棟は横の向き
    m = model("house_b")
    block(m["stone"], -3.2, 3.2, -0.8, 0.25, 0.0, 4.6)
    block(m["wall"], -3.0, 3.0, 0.25, 2.7, 0.12, 4.48)
    for i in range(9):
        y = 0.4 + i * 0.27
        tube(m["log"], (-3.35, y, 0.12), (3.35, y, 0.12), 0.145, 0.145, 6)
        for side in (-1, 1):
            tube(m["log"], (side * 3.0, y + 0.13, -0.25), (side * 3.0, y + 0.13, 4.85), 0.145, 0.145, 6)
            m["end"].flat(*[(side * 3.0 + math.cos(-2 * math.pi * k / 6) * 0.12, y + 0.13 + math.sin(-2 * math.pi * k / 6) * 0.12, -0.255) for k in range(6)])
    for side in (-1, 1):
        x = side * 3.0
        quad(m["wall"], (x, 2.7, 0.0), (x, 2.7, 4.6), (x, 4.6, 2.3), (x, 4.6, 2.3), (side, 0, 0))
    front_door(m, 0.9, 0.0)
    house_window(m, -1.5, 1.05, 1.5, 0.95, -0.02)
    house_window(m, 2.3, 1.05, 0.7, 0.95, -0.02)
    side_window(m, -3.12, 2.3, 1.05, 0.95, 0.95, -1)
    side_window(m, 3.12, 2.3, 1.05, 0.95, 0.95, 1)
    gable_roof(m, -3.0, 3.0, 0.0, 4.6, 2.7, 4.6, 0.6, 0.14, "wood", along_x=True)
    gable_roof(m, -3.0, 3.0, 0.0, 4.6, 2.7, 4.6, 0.68, 0.36, "snow", along_x=True, lift=0.14)
    back_window(m, 1.2, 1.05, 1.2, 0.95, 4.62)
    icicles(m, -3.4, 3.4, 2.25, -0.62, 3)
    chimney(m, -1.9, 3.2, 2.9, 5.7)
    # 薪の山
    for row in range(3):
        for i in range(6 - row):
            tube(m["log"], (3.35 + 0.0, 0.12 + row * 0.2, 0.6 + i * 0.23 + row * 0.11), (4.1, 0.12 + row * 0.2, 0.6 + i * 0.23 + row * 0.11), 0.11, 0.11, 6)
    block(m["snow"], 3.3, 4.15, 0.62, 0.74, 0.65, 1.85)
    m.write()

    # C：2 階建ての宿屋。正面に張り出した 2 階と看板
    m = model("house_c")
    block(m["stone"], -3.4, 3.4, -0.8, 2.7, 0.0, 6.0)
    block(m["wall"], -3.6, 3.6, 2.7, 5.2, -0.45, 6.2)
    quad(m["wall"], (-3.6, 5.2, -0.45), (3.6, 5.2, -0.45), (0.0, 8.0, -0.45), (0.0, 8.0, -0.45), (0, 0, -1))
    quad(m["wall"], (-3.6, 5.2, 6.2), (3.6, 5.2, 6.2), (0.0, 8.0, 6.2), (0.0, 8.0, 6.2), (0, 0, 1))
    block(m["wood"], -3.65, 3.65, 2.6, 2.82, -0.52, 0.0)
    block(m["wood"], -3.65, 3.65, 5.1, 5.28, -0.52, -0.45)
    for x in (-3.6, -1.85, -0.08, 1.7, 3.43):
        block(m["wood"], x, x + 0.17, 2.8, 5.1, -0.52, -0.45)
        block(m["wood"], x, x + 0.17, 2.2, 2.6, -0.4, 0.0)
    for side in (-1, 1):
        for z in (-0.45, 2.8, 6.03):
            a, b = sorted((side * 3.6, side * 3.67))
            block(m["wood"], a, b, 2.7, 5.2, z, z + 0.17)
        side_window(m, side * 3.4, 1.8, 0.9, 1.0, 1.1, side)
        side_window(m, side * 3.6, 1.2, 3.45, 0.9, 1.0, side)
        side_window(m, side * 3.6, 4.5, 3.45, 0.9, 1.0, side)
    front_door(m, 0.0)
    for x in (-2.1, 2.1):
        house_window(m, x, 0.8, 1.35, 1.2)
    for x in (-2.7, -0.95, 0.88, 2.65):
        house_window(m, x, 3.45, 0.85, 1.05, -0.45)
    house_window(m, 0.0, 5.75, 0.8, 0.95, -0.45)
    for x in (-2.0, 0.0, 2.0):
        back_window(m, x, 3.45, 0.85, 1.05, 6.2)
    back_window(m, 0.0, 0.9, 1.2, 1.1, 6.02)
    gable_roof(m, -3.6, 3.6, -0.45, 6.2, 5.2, 8.0, 0.55, 0.14, "wood")
    gable_roof(m, -3.6, 3.6, -0.45, 6.2, 5.2, 8.0, 0.62, 0.38, "snow", lift=0.14)
    chimney(m, -1.9, 4.2, 6.0, 9.0)
    block(m["wood"], 3.4, 4.6, 2.35, 2.43, -0.24, -0.16)
    block(m["door"], 3.72, 4.52, 1.6, 2.25, -0.25, -0.15)
    block(m["glow"], 3.95, 4.2, 1.72, 2.05, -0.28, -0.12)
    block(m["glow"], 4.2, 4.3, 1.8, 1.97, -0.28, -0.12)
    m.write()


def arch_window(m, x, y, w, h, z):
    """上がとがった細長い窓"""
    m["glow"].flat((x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y + h, z), (x, y + h + w * 0.8, z), (x + w / 2, y + h, z))
    for side in (-1, 1):
        a, b = sorted((x + side * w / 2, x + side * (w / 2 + 0.1)))
        block(m["stone"], a, b, y - 0.1, y + h, z - 0.1, z + 0.02)
    block(m["stone"], x - w / 2 - 0.1, x + w / 2 + 0.1, y - 0.12, y, z - 0.14, z + 0.02)
    block(m["stone"], x - 0.035, x + 0.035, y, y + h + w * 0.6, z - 0.06, z)


def build_church():
    m = model("church")
    block(m["stone"], -3.2, 3.2, -1.5, 0.3, 0.0, 11.0)
    block(m["wall"], -3.0, 3.0, 0.3, 4.6, 0.2, 10.8)
    quad(m["wall"], (-3.0, 4.6, 0.2), (3.0, 4.6, 0.2), (0.0, 7.6, 0.2), (0.0, 7.6, 0.2), (0, 0, -1))
    quad(m["wall"], (-3.0, 4.6, 10.8), (3.0, 4.6, 10.8), (0.0, 7.6, 10.8), (0.0, 7.6, 10.8), (0, 0, 1))
    gable_roof(m, -3.0, 3.0, 0.2, 10.8, 4.6, 7.6, 0.4, 0.14, "roof")
    gable_roof(m, -3.0, 3.0, 0.2, 10.8, 4.6, 7.6, 0.45, 0.32, "snow", lift=0.14)
    for side in (-1, 1):
        for z in (2.2, 4.8, 7.4, 9.8):
            a, b = sorted((side * 3.0, side * 3.5))
            block(m["stone"], a, b, -1.0, 3.6, z - 1.35, z - 0.95)
            block(m["snow"], a, b, 3.6, 3.75, z - 1.38, z - 0.92)
            a, b = sorted((side * 3.0, side * 3.04))
            block(m["glow"], a, b, 1.4, 3.6, z - 0.35, z + 0.35)
            block(m["stone"], *sorted((side * 3.0, side * 3.1)), 1.4, 3.6, z - 0.04, z + 0.04)
            block(m["stone"], *sorted((side * 3.0, side * 3.15)), 1.28, 1.4, z - 0.45, z + 0.45)
    # 鐘楼
    block(m["wall"], -1.5, 1.5, -1.0, 8.6, -2.2, 0.8)
    block(m["stone"], -1.62, 1.62, -1.5, 0.35, -2.32, 0.9)
    for y in (4.4, 8.4):
        block(m["stone"], -1.62, 1.62, y, y + 0.22, -2.32, 0.92)
    for x in (-1.55, 1.25):
        for z in (-2.25, 0.55):
            block(m["stone"], x, x + 0.3, 8.6, 10.6, z, z + 0.3)
    block(m["stone"], -1.62, 1.62, 10.6, 10.85, -2.32, 0.92)
    tube(m["bell"], (0, 9.2, -0.7), (0, 9.75, -0.7), 0.52, 0.3, 10)
    tube(m["bell"], (0, 9.75, -0.7), (0, 10.0, -0.7), 0.3, 0.14, 10)
    block(m["roof"], -0.06, 0.06, 9.95, 10.65, -1.0, -0.4)
    tip = (0.0, 15.6, -0.7)
    corners = [(-1.85, 10.85, -2.55), (1.85, 10.85, -2.55), (1.85, 10.85, 1.15), (-1.85, 10.85, 1.15)]
    middles = [tuple(c * 0.5 + t * 0.5 for c, t in zip(corner, tip)) for corner in corners]
    for i, out in enumerate(((0, 0.3, -1), (1, 0.3, 0), (0, 0.3, 1), (-1, 0.3, 0))):
        k = (i + 1) % 4
        quad(m["roof"], corners[i], corners[k], middles[k], middles[i], out)
        quad(m["snow"], middles[i], middles[k], tip, tip, out)
    block(m["gold"], -0.07, 0.07, 15.4, 17.0, -0.77, -0.63)
    block(m["gold"], -0.42, 0.42, 16.25, 16.4, -0.77, -0.63)
    # 入口と、上の窓
    block(m["stone"], -0.95, 0.95, 0.0, 2.6, -2.42, -2.2)
    block(m["door"], -0.7, 0.7, 0.1, 2.3, -2.47, -2.42)
    block(m["glow"], -0.7, 0.7, 2.38, 2.52, -2.46, -2.42)
    arch_window(m, 0.0, 5.1, 0.8, 1.6, -2.22)
    arch_window(m, -2.25, 1.5, 0.6, 1.6, 0.17)
    arch_window(m, 2.25, 1.5, 0.6, 1.6, 0.17)
    for i in range(3):
        block(m["stone"], -1.4, 1.4, -0.6, 0.02 - i * 0.18, -2.9 - i * 0.35, -2.2)
    m.write()


# ------------------------------ 木と小物 ------------------------------

def fir(m, seed, tiers=4, height=5.2):
    """段ごとに、葉の円すいと、その上に積もった雪を重ねたモミの木"""
    rng = random.Random(seed)
    tube(m["bark"], (0, -0.3, 0), (0, 0.9, 0), 0.2, 0.16, 6)
    step = (height - 0.7) / (tiers + 0.6)
    for i in range(tiers):
        y, r = 0.7 + i * step, 1.55 * (1 - i / (tiers + 0.7)) * rng.uniform(0.93, 1.07)
        top, lean = y + step * 1.55, (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
        tube(m["leaf"], (lean[0], y, lean[1]), (0, top, 0), r, 0.03, 9)
        m["leaf"].flat(*[(lean[0] + r * math.cos(2 * math.pi * k / 9), y, lean[1] + r * math.sin(2 * math.pi * k / 9)) for k in range(9)])
        # 雪は、葉の円すいのまわりを少し太く、裾を短くした円すい
        cut = rng.uniform(0.3, 0.42)
        tube(m["snow"], (lean[0] * (1 - cut), y + (top - y) * cut, lean[1] * (1 - cut)), (0, top + 0.08, 0), r * (1 - cut) + 0.07, 0.03, 9)


def build_trees():
    trees = []
    for i, (tiers, height) in enumerate(((4, 5.4), (3, 3.9), (5, 6.8))):
        m = model(f"fir_{i}")
        fir(m, 40 + i, tiers, height)
        m.write()
        trees.append(m)

    # 村の外側の林は、区画ごとに 1 つのモデルにまとめる
    rng = random.Random(15)
    names = []
    for sector in range(8):
        m, placed = model(f"forest_{sector}"), []
        while len(placed) < 15:
            a, r = (sector + rng.random()) * math.pi / 4, rng.uniform(21, 46)
            x, z = math.cos(a) * r, math.sin(a) * r + 4
            if math.dist((x, z), CHURCH) < 11 or (abs(x) < 4.5 and z < -10) or (-13 < x < 5 and 12 < z < 40) or any(math.dist((x, z), p) < 2.6 for p in placed):
                continue
            placed.append((x, z))
            kind = rng.choice(trees)
            size, turn = rng.uniform(0.85, 1.45), rng.uniform(0, 360)
            for part, mesh in kind.parts.items():
                merge(m[part], mesh, (x, ground(x, z), z), turn, size)
        m.write()
        names.append(m.name)
    return names


def build_props():
    m = model("snowman")
    rng = random.Random(6)
    for y, r in ((0.5, 0.62), (1.32, 0.44), (1.95, 0.31)):
        blob(m["snow"], (0, y, 0), r, rng)
    tube(m["carrot"], (0, 1.95, -0.26), (0.02, 1.92, -0.62), 0.06, 0.012, 6)
    for x in (-0.11, 0.11):
        block(m["coal"], x - 0.035, x + 0.035, 2.02, 2.1, -0.33, -0.25)
    for y in (1.2, 1.42):
        block(m["coal"], -0.04, 0.04, y, y + 0.08, -0.46, -0.36)
    tube(m["coal"], (0, 2.17, 0), (0, 2.21, 0), 0.42, 0.42, 12)
    tube(m["coal"], (0, 2.21, 0), (0, 2.6, 0), 0.26, 0.25, 12)
    tube(m["scarf"], (0, 2.22, 0), (0, 2.3, 0), 0.275, 0.275, 12)
    tube(m["scarf"], (0, 1.62, 0), (0, 1.76, 0), 0.33, 0.3, 10)
    block(m["scarf"], 0.1, 0.27, 1.12, 1.66, -0.42, -0.33)
    for side in (-1, 1):
        tube(m["stick"], (side * 0.36, 1.4, 0), (side * 0.95, 1.78, -0.1), 0.035, 0.025, 4)
        tube(m["stick"], (side * 0.8, 1.68, -0.07), (side * 0.92, 1.6, -0.2), 0.022, 0.02, 4)
    m.write()

    m = model("fence")
    for x in (-1.5, 0.0, 1.5):
        block(m["wood"], x - 0.08, x + 0.08, -0.4, 0.95, -0.08, 0.08)
        block(m["snow"], x - 0.12, x + 0.12, 0.95, 1.08, -0.12, 0.12)
    for y in (0.35, 0.7):
        block(m["wood"], -1.5, 1.5, y, y + 0.11, -0.12, -0.06)
        block(m["snow"], -1.42, -0.08, y + 0.11, y + 0.17, -0.13, -0.05)
        block(m["snow"], 0.08, 1.42, y + 0.11, y + 0.17, -0.13, -0.05)
    m.write()

    m = model("well")
    for i in range(10):
        a, b = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        outer, inner = [[(r * math.cos(t), 0.0, r * math.sin(t)) for t in (a, b)] for r in (0.95, 0.68)]
        up = lambda p, y: (p[0], y, p[2])
        middle = (math.cos((a + b) / 2), 0.0, math.sin((a + b) / 2))
        quad(m["stone"], up(outer[0], -0.4), up(outer[1], -0.4), up(outer[1], 0.8), up(outer[0], 0.8), middle)
        quad(m["stone"], up(inner[0], -0.4), up(inner[1], -0.4), up(inner[1], 0.8), up(inner[0], 0.8), (-middle[0], 0.0, -middle[2]))
        quad(m["snow"], up(outer[0], 0.86), up(outer[1], 0.86), up(inner[1], 0.86), up(inner[0], 0.86), (0, 1, 0))
        quad(m["snow"], up(outer[0], 0.78), up(outer[1], 0.78), up(outer[1], 0.86), up(outer[0], 0.86), middle)
        quad(m["water"], (0, 0.25, 0), up(inner[0], 0.25), up(inner[1], 0.25), (0, 0.25, 0), (0, 1, 0))
    for x in (-0.86, 0.72):
        block(m["wood"], x, x + 0.14, 0.7, 2.3, -0.07, 0.07)
    tube(m["wood"], (-0.8, 1.75, 0), (0.8, 1.75, 0), 0.09, 0.09, 6)
    tube(m["rope"], (0.1, 1.75, 0), (0.1, 1.15, 0), 0.03, 0.03, 4)
    tube(m["wood"], (0.1, 0.86, 0), (0.1, 1.15, 0), 0.13, 0.17, 8)
    gable_roof(m, -0.95, 0.95, -0.65, 0.65, 2.2, 2.75, 0.2, 0.08, "wood", along_x=True)
    gable_roof(m, -0.95, 0.95, -0.65, 0.65, 2.2, 2.75, 0.24, 0.2, "snow", along_x=True, lift=0.08)
    m.write()

    m = model("sled")
    for x in (-0.36, 0.29):
        block(m["iron"], x, x + 0.07, 0.0, 0.07, -0.75, 0.8)
        tube(m["iron"], (x + 0.035, 0.04, -0.74), (x + 0.035, 0.42, -1.02), 0.045, 0.045, 4)
        for z in (-0.5, 0.5):
            block(m["wood"], x, x + 0.07, 0.07, 0.3, z, z + 0.08)
    for x in (-0.4, -0.13, 0.14):
        block(m["paint"], x, x + 0.24, 0.3, 0.36, -0.8, 0.85)
    for x, z, size, part in ((-0.15, 0.3, 0.42, "gift_a"), (0.2, -0.2, 0.34, "gift_b")):
        block(m[part], x - size / 2, x + size / 2, 0.36, 0.36 + size * 0.8, z - size / 2, z + size / 2)
        block(m["ribbon"], x - 0.035, x + 0.035, 0.36, 0.38 + size * 0.8, z - size / 2 - 0.015, z + size / 2 + 0.015)
    m.write()

    post = model("lantern_post")
    tube(post["wood"], (0, -0.4, 0), (0, 2.7, 0), 0.09, 0.07, 6)
    block(post["wood"], -0.05, 0.75, 2.45, 2.54, -0.045, 0.045)
    tube(post["wood"], (0.04, 2.0, 0), (0.45, 2.45, 0), 0.04, 0.04, 4)
    block(post["snow"], -0.1, 0.78, 2.54, 2.62, -0.07, 0.07)
    blob(post["snow"], (0, 2.74, 0), 0.13, random.Random(3))
    blob(post["snow"], (0, 0.0, 0), 0.34, random.Random(4))
    post.write()

    # 支点を原点にして、ぶら下げる
    lamp = model("lantern")
    tube(lamp["iron"], (0, -0.16, 0), (0, 0.0, 0), 0.02, 0.02, 4)
    tube(lamp["iron"], (0, -0.28, 0), (0, -0.14, 0), 0.2, 0.05, 6)
    tube(lamp["glow"], (0, -0.56, 0), (0, -0.28, 0), 0.13, 0.13, 6)
    tube(lamp["iron"], (0, -0.62, 0), (0, -0.56, 0), 0.17, 0.17, 6)
    for i in range(3):
        a = 2 * math.pi * i / 3
        tube(lamp["iron"], (math.cos(a) * 0.15, -0.57, math.sin(a) * 0.15), (math.cos(a) * 0.15, -0.27, math.sin(a) * 0.15), 0.018, 0.018, 4)
    lamp.write()


# ------------------------------ 空とパーティクル ------------------------------

def make_sky():
    """月・星・うすいオーロラの夜空"""
    toward = direction_to(MOON[0], MOON[1])
    moon = tuple(-c for c in toward)
    rng = random.Random(1)
    # 星は、向きを区切ったマスごとに高々 1 つ
    cells = 46
    stars = {}
    for i in range(1500):
        d = normalize((rng.gauss(0, 1), abs(rng.gauss(0, 1)), rng.gauss(0, 1)))
        stars[tuple(math.floor(c * cells) for c in d)] = (d, rng.uniform(0.15, 1.0) ** 2, rng.choice(((1.0, 0.9, 0.75), (0.8, 0.9, 1.0), (1.0, 1.0, 1.0))))

    def color(d):
        x, y, z = d
        height = max(y, 0.0)
        c = [a + (b - a) * height ** 0.55 for a, b in zip((0.05, 0.085, 0.17), (0.004, 0.008, 0.03))]
        # オーロラ：北の空に、うねる帯が 2 本
        if z > 0 and y > 0.08:
            turn = x / z if z > 0.05 else 20.0 * x
            for base, gain, tint in ((0.42, 1.0, (0.03, 0.30, 0.17)), (0.62, 0.55, (0.09, 0.13, 0.30))):
                line = base + 0.10 * math.sin(turn * 2.3 + base * 9) + 0.05 * math.sin(turn * 5.7)
                rise = y - line
                if -0.03 < rise < 0.36:
                    fade = (smooth(-0.03, 0.02, rise) * (1 - rise / 0.36) ** 1.8) * (0.45 + 0.75 * noise3(turn * 7.0, base, 0.0)) * smooth(0.05, 0.4, z)
                    c = [v + gain * fade * t for v, t in zip(c, tint)]
        star = stars.get((math.floor(x * cells), math.floor(y * cells), math.floor(z * cells)))
        if star and dot(d, star[0]) > 1 - 0.0000135:
            c = [v + star[1] * t for v, t in zip(c, star[2])]
        near = dot(d, moon)
        if near > 0.9985:
            shade = 0.72 + 0.28 * smooth(0.35, 0.55, noise3(x * 55, y * 55, z * 55))
            c = [0.95 * shade, 0.93 * shade, 0.82 * shade]
        elif near > 0.93:
            halo = ((near - 0.93) / 0.0685) ** 3
            c = [v + halo * t for v, t in zip(c, (0.10, 0.12, 0.17))]
        return c
    return color


def build_particles():
    write_particle_texture(f"{FOLDER}/flake", 16, 16, lambda x, y: 0.9 if math.hypot(x, y) < 0.8 else 0.0)
    write_particle_texture(f"{FOLDER}/smoke", 64, 64, lambda x, y: smoke_alpha(x, y) * 0.2)
    write_particles("PixelArtVillageSnow", type=1, boxSize=[34.0, 12.0, 40.0], boxRotation=[0, 0, 0], particleCount=6, frequency=0.03, scaleRangeX=[0.035, 0.055], scaleRangeY=[0.035, 0.055],
                    velRangeX=[-0.006, 0.002], velRangeY=[-0.022, -0.012], velRangeZ=[-0.003, 0.003], lifeTimeRange=[6.0, 9.0], texturePath=f"{FOLDER}/flake.png", startColor=[0.8, 0.86, 1.0, 1.0], endColor=[0.8, 0.86, 1.0, 1.0])
    write_particles("PixelArtVillageSmoke", type=0, radius=0.12, particleCount=1, frequency=0.16, scaleRangeX=[0.4, 0.55], scaleRangeY=[0.4, 0.55], velRangeX=[0.002, 0.007], velRangeY=[0.012, 0.018], velRangeZ=[-0.002, 0.002],
                    lifeTimeRange=[3.0, 4.5], useAlphaFade=True, useScaleFade=True, endScaleDefault=[1.8, 1.8, 1.8], texturePath=f"{FOLDER}/smoke.png", startColor=[0.5, 0.53, 0.62, 1.0], endColor=[0.5, 0.53, 0.62, 1.0])


# ------------------------------ 配置 ------------------------------

SNOW, WARM = surface((0.76, 0.81, 0.92), 0.85), (1.0, 0.58, 0.22)


def build_scene(forests):
    views = (("Lake", (3.2, 2.5, -16.0), (0, -11, 0)), ("Inn", (-3.6, 1.5, 1.0), (-6, 21, 0)), ("Overview", (19.0, 14.0, -19.0), (25, -43, 0)))
    scene = begin_scene(views, {"dotResolution": 384, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.05, 0.07, 0.17, 0.55], "highlightStrength": 1.0, "gridStep": 1.0},
                        f"{FOLDER}/sky.dds", 1.6, MOON, (0.55, 0.68, 1.0), 0.95, 60.0)

    def put(name, model_name, paint, x, z, turn=0.0, size=1.0, lift=0.0, parent=None, more=None, cast_shadow=True):
        return scene.actor(name, (x, ground(x, z) + lift, z), (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    wood, stone, iron = surface((0.25, 0.15, 0.1)), surface((0.36, 0.37, 0.43)), surface((0.12, 0.12, 0.15), 0.6)
    still = lambda name, paint, **flags: scene.actor(name.title(), components=Model.written[name].components(paint, **flags))
    still("ground", {"snow": SNOW, "path": surface((0.5, 0.54, 0.66), 0.8)})
    still("ice", {"ice": surface((0.2, 0.34, 0.48), 0.14), "crack": surface((0.62, 0.76, 0.88), 0.5), "trace": surface((0.42, 0.56, 0.7), 0.5)}, cast_shadow=False)
    still("mountains", {"snow": surface((0.42, 0.49, 0.67), 1.0), "rock": surface((0.18, 0.21, 0.31), 1.0)}, cast_shadow=False)

    fir_paint = {"leaf": surface((0.1, 0.23, 0.2)), "snow": SNOW, "bark": surface((0.17, 0.11, 0.08))}
    woods = scene.actor("Forest")
    for i, name in enumerate(forests, 1):
        scene.actor(f"Forest {i}", parent=woods, components=Model.written[name].components(fir_paint))
    trees = scene.actor("Trees")
    for i, (kind, x, z, turn, size) in enumerate(((0, -8.6, -11.5, 10, 1.05), (2, -18.2, 5.6, 60, 1.0), (1, -14.4, 5.0, 120, 1.0), (0, 7.4, 16.6, 200, 0.95), (2, 10.6, 21.0, 30, 1.0), (1, 17.6, 2.8, 80, 1.1),
                                                  (0, 9.8, -12.4, 150, 1.1), (1, -7.4, 21.0, 45, 0.95), (1, 7.6, -13.8, 300, 0.8), (1, -11.0, -9.4, 220, 0.85)), 1):
        put(f"Fir {i}", f"fir_{kind}", fir_paint, x, z, turn, size, parent=trees)

    base = {"wood": wood, "stone": stone, "snow": SNOW, "glow": glow(WARM, 1.7), "ice": surface((0.6, 0.78, 0.95), 0.2), "log": surface((0.36, 0.23, 0.14)), "end": surface((0.55, 0.4, 0.25))}
    walls = ((0.62, 0.52, 0.4), (0.27, 0.17, 0.11), (0.55, 0.48, 0.44), (0.5, 0.36, 0.33), (0.24, 0.16, 0.12))
    doors = ((0.45, 0.12, 0.1), (0.14, 0.3, 0.28), (0.4, 0.2, 0.08), (0.14, 0.22, 0.42), (0.45, 0.14, 0.1))
    chimneys = {"house_a": (1.35, 6.5, 4.3), "house_b": (-1.9, 5.8, 3.2), "house_c": (-1.9, 9.1, 4.2)}
    village = scene.actor("Houses")
    for i, ((kind, (x, z), turn, size), wall, door) in enumerate(zip(HOUSES, walls, doors), 1):
        house = put(f"House {i}", kind, base | {"wall": surface(wall), "door": surface(door)}, x, z, turn, size, parent=village)
        # 窓からもれる明かりは、玄関の前に置く
        scene.actor("Window Light", (0, 1.9, -2.0), parent=house, components={"LightComponent": light("Point", WARM, 3.0, 7.5, 1.5)})
        scene.actor("Smoke", chimneys[kind], parent=house, components={"ParticleSystemComponent": particles("PixelArtVillageSmoke")})

    church = put("Church", "church", {"wall": surface((0.5, 0.5, 0.56)), "stone": stone, "roof": surface((0.2, 0.2, 0.3)), "snow": SNOW, "glow": glow((1.0, 0.66, 0.25), 2.0), "bell": surface((0.7, 0.5, 0.18), 0.35, metallic=0.8),
                                      "gold": surface((0.85, 0.65, 0.25), 0.35, metallic=0.8), "door": surface((0.3, 0.17, 0.1))}, *CHURCH, 0, parent=village)
    scene.actor("Door Light", (0, 2.6, -4.2), parent=church, components={"LightComponent": light("Point", WARM, 5.0, 9.0)})
    scene.actor("Bell Light", (0, 9.3, -1.9), parent=church, components={"LightComponent": light("Point", WARM, 3.0, 4.5)})

    props = scene.actor("Props")
    put("Snowman", "snowman", {"snow": SNOW, "carrot": surface((0.9, 0.4, 0.08)), "coal": iron, "scarf": surface((0.65, 0.08, 0.08)), "stick": wood}, *SNOWMAN, 35, parent=props)
    put("Snowman Small", "snowman", {"snow": SNOW, "carrot": surface((0.9, 0.4, 0.08)), "coal": iron, "scarf": surface((0.1, 0.35, 0.5)), "stick": wood}, SNOWMAN[0] - 1.5, SNOWMAN[1] + 0.5, 10, 0.6, parent=props)
    put("Well", "well", {"stone": stone, "snow": SNOW, "wood": wood, "rope": surface((0.5, 0.4, 0.25)), "water": surface((0.05, 0.1, 0.16), 0.1)}, *WELL, 25, parent=props)
    sled = {"iron": iron, "wood": wood, "paint": surface((0.6, 0.12, 0.1)), "gift_a": surface((0.12, 0.35, 0.22)), "gift_b": surface((0.65, 0.5, 0.15)), "ribbon": surface((0.8, 0.75, 0.7))}
    put("Sled", "sled", sled, 2.9, -7.4, -52, lift=0.03, parent=props)
    fence = {"wood": wood, "snow": SNOW}
    for i, (x, z, turn) in enumerate(((-9.9, -13.0, 12), (-6.9, -13.4, 4), (-3.9, -13.4, -4), (6.0, -13.3, 6), (9.0, -13.4, 0), (12.0, -13.0, -14), (-17.6, 9.0, 80), (-17.0, 12.0, 78), (17.6, -9.5, 60)), 1):
        put(f"Fence {i}", "fence", fence, x, z, turn, parent=props)

    posts = scene.actor("Lantern Posts")
    shadows = (2, 4)
    for i, (x, z, turn) in enumerate(((-1.9, -10.4, 0), (3.9, -9.4, 180), (-9.2, 2.4, 60), (10.0, -5.0, 200), (-5.6, 12.2, 330), (7.2, 11.6, 250), (-3.2, 21.5, 20)), 1):
        post = put(f"Lantern Post {i}", "lantern_post", fence, x, z, turn, parent=posts)
        scene.actor("Lantern", (0.66, 2.45, 0), parent=post, components=Model.written["lantern"].components({"iron": iron, "glow": glow((1.0, 0.62, 0.2), 3.0)}, False) | {
            "LightComponent": light("Point", (1.0, 0.56, 0.2), 3.2, 8.5, 1.5, i in shadows), "Sway": script("Sway", angle=0.14, period=2.8, phase=round(i * 0.23, 2))})

    for i, (x, z) in enumerate(((0.0, -8.0), (0.0, 18.0)), 1):
        scene.actor(f"Snowfall {i}", (x, 6.0, z), components={"ParticleSystemComponent": particles("PixelArtVillageSnow")})
    scene.write("PixelArtVillage")
    return len(scene.actors)


if __name__ == "__main__":
    build_ground()
    build_mountains()
    build_houses()
    build_church()
    forests = build_trees()
    build_props()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", make_sky())
    build_particles()
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene(forests)} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
