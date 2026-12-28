"""PixelArtStation シーン（夕焼けの海辺の駅）のモデル・画像・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_station.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
線路は X の向きで、海は +Z の側。
"""
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, Mesh, add, blob, dot, noise3, tube
from pixel_art_scene import (Canvas, Model, begin_scene, block, cushion, direction_to, glow, image, lathe, leaf, light, path_tube, place, planks, put_model, script,
                             sheet, surface, thin_leaf, write_normal, write_sky)

FOLDER = "PixelArtStation"
DECK = 0.9                                    # ホームの高さ
PLATFORM = (-13.0, 13.0, -1.5, 1.55)          # 左・右・奥（陸の側）・手前（線路の側）
TRACK = 3.1                                   # 線路の真ん中の Z
SEA, SHORE = -4.3, 17.0                       # 海面の高さと、波打ち際の Z
ROAD = (16.2, 19.4)                           # 踏切の道の X
SUN_PITCH, SUN_YAW = 7.5, 27.0                # 太陽の高さと方角
SUN = direction_to(-SUN_PITCH, SUN_YAW)
LAMP = (1.0, 0.72, 0.4)


def model(name, *mapped):
    return Model(FOLDER, name, mapped)


def texture(name):
    return f"{FOLDER}/{name}.png"


def smooth(a, b, v):
    t = min(max((v - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ground(x, z):
    """地面の高さ"""
    if z > 4.6:
        slope = -3.3 * smooth(4.8, 10.5, z) - 1.0 * smooth(10.0, SHORE, z) - 2.0 * smooth(SHORE, 34.0, z)
        on_road = 1.0 - smooth(0.2, 1.4, max(ROAD[0] - x, x - ROAD[1], 0.0))
        return slope + 0.35 * (noise3(x * 0.35, 0.0, z * 0.35) - 0.5) * smooth(4.8, 7.0, z) * (1 - on_road)
    if z < -8.0:
        rise = 15.0 * smooth(-11.0, -46.0, z) + 4.0 * smooth(-10.0, -24.0, z)
        return rise * (0.75 + 0.5 * noise3(x * 0.05, 3.0, z * 0.05)) + 0.5 * (noise3(x * 0.3, 1.0, z * 0.3) - 0.5) * smooth(-8.5, -12.0, z)
    return 0.0


def shore(x):
    """波打ち際の Z"""
    return SHORE + 1.3 * math.sin(x * 0.09) + 0.6 * math.sin(x * 0.23 + 1.0)


# ------------------------------ 画像 ------------------------------

KANA = {
    "し": ("#........", "#........", "#........", "#........", "#........", "#.......#", "#......#.", ".#....#..", "..####..."),
    "お": ("...#.....", "...#..#..", "######.#.", "...#....#", "...####..", "..##...#.", ".#.#....#", ".#.#...#.", "..##.##.."),
    "か": ("...#.....", "...#..#..", "######.#.", "...#..#.#", "..#...#.#", "..#...#..", ".#....#..", ".#...#...", "#...##..."),
    "ぜ": ("......#.#", ".#...#.#.", ".#...#...", "#########", ".#...#...", ".#...#...", ".#..#....", ".#.......", "..#####.."),
}


def build_textures():
    write = lambda canvas, name: canvas.write(f"{FOLDER}/{name}")
    write(planks(96, 128, 8, ((0.45, 0.33, 0.26), (0.41, 0.3, 0.24), (0.49, 0.36, 0.28)), 3, (0.5, 0.8)), "planks")
    write(planks(64, 128, 4, ((0.5, 0.36, 0.26), (0.46, 0.33, 0.24)), 5, (0.62, 0.0)), "wood")

    rng, stone = random.Random(2), Canvas(48, 48, (0.33, 0.29, 0.3))
    for _ in range(330):
        x, y, c = rng.randrange(48), rng.randrange(48), rng.choice(((0.5, 0.44, 0.43), (0.42, 0.37, 0.38), (0.58, 0.5, 0.47), (0.37, 0.32, 0.34)))
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
            stone.dot((x + i) % 48, (y + j) % 48, tuple(v * (1.12 if j == 0 else 0.9) for v in c))
    write(stone, "ballast")

    deck = Canvas(64, 64, (0.56, 0.52, 0.5))
    rng = random.Random(5)
    for _ in range(260):
        deck.dot(rng.randrange(64), rng.randrange(64), rng.choice(((0.5, 0.46, 0.45), (0.62, 0.57, 0.54))))
    for k in (0, 32):
        deck.rect(k, 0, 1, 64, (0.42, 0.38, 0.39))
        deck.rect(0, k, 64, 1, (0.42, 0.38, 0.39))
    write(deck, "deck")

    tile = Canvas(20, 20, (0.8, 0.62, 0.2))
    for x in range(3, 20, 5):
        for y in range(3, 20, 5):
            tile.rect(x, y, 2, 2, (0.95, 0.78, 0.34))
    tile.rect(0, 0, 1, 20, (0.62, 0.46, 0.16))
    tile.rect(0, 0, 20, 1, (0.62, 0.46, 0.16))
    write(tile, "tactile")

    rng, grass = random.Random(9), Canvas(48, 48, (0.3, 0.4, 0.2))
    for _ in range(420):
        x, y, c = rng.randrange(48), rng.randrange(48), rng.choice(((0.24, 0.34, 0.18), (0.38, 0.47, 0.23), (0.45, 0.5, 0.26), (0.27, 0.37, 0.2)))
        for j in range(rng.randint(1, 3)):
            grass.dot(x, (y + j) % 48, c)
    write(grass, "grass")

    sand = Canvas(48, 48, (0.76, 0.63, 0.5))
    for y in range(48):
        for x in range(48):
            wave = math.sin((y + 2.5 * math.sin(x * math.pi / 24)) * math.pi / 6)
            sand.dot(x, y, tuple(c * (1.0 + 0.045 * wave) for c in (0.76, 0.63, 0.5)))
    for _ in range(90):
        sand.dot(rng.randrange(48), rng.randrange(48), rng.choice(((0.86, 0.75, 0.62), (0.62, 0.5, 0.42))))
    write(sand, "sand")

    navy, white = (0.13, 0.25, 0.42), (0.93, 0.9, 0.84)
    sign = Canvas(120, 56, white)
    sign.rect(0, 0, 120, 2, (0.6, 0.57, 0.53))
    sign.rect(0, 54, 120, 2, (0.6, 0.57, 0.53))
    for k, c in enumerate("しおかぜ"):
        sign.stamp(18 + k * 22, 7, KANA[c], (0.12, 0.12, 0.16), 2)
    sign.text(28, 29, "SHIOKAZE", (0.12, 0.12, 0.16), 2)
    sign.rect(0, 42, 120, 6, navy)
    sign.rect(56, 40, 8, 10, (0.85, 0.32, 0.22))
    sign.text(4, 49, "NAGISA", (0.12, 0.12, 0.16))
    sign.text(92, 49, "MISAKI", (0.12, 0.12, 0.16))
    write(sign, "name_sign")

    times = Canvas(48, 64, (0.92, 0.89, 0.8))
    times.rect(0, 0, 48, 9, navy)
    times.text(5, 2, "TIMETABLE", white)
    rng = random.Random(3)
    for k in range(9):
        y = 11 + k * 6
        times.rect(0, y - 1, 48, 1, (0.72, 0.68, 0.6))
        times.text(2, y, f"{6 + k * 2:02d}", (0.75, 0.25, 0.2))
        x = 13
        for _ in range(rng.randint(1, 3)):
            times.text(x, y, f"{rng.randrange(2, 58):02d}", (0.16, 0.17, 0.22))
            x += 12
    write(times, "timetable")

    clock = Canvas(32, 32, white)
    for k in range(12):
        a = math.pi * k / 6
        clock.disc(16 + 12.5 * math.sin(a), 16 - 12.5 * math.cos(a), 1.3 if k % 3 == 0 else 0.8, (0.15, 0.15, 0.2))
    clock.line(16, 16, 16 + 5, 16 + 6, (0.12, 0.12, 0.16))
    clock.line(16, 15, 16 + 5, 16 + 5, (0.12, 0.12, 0.16))
    clock.line(16, 16, 10, 25, (0.12, 0.12, 0.16))
    clock.disc(16, 16, 1.6, (0.8, 0.28, 0.2))
    write(clock, "clock")

    poster = Canvas(36, 50, (0.36, 0.65, 0.72))
    poster.disc(26, 12, 6, (0.98, 0.9, 0.7))
    for x in range(36):
        y = 24 + round(2 * math.sin(x * 0.4))
        poster.rect(x, y, 1, 26, (0.16, 0.4, 0.55))
        poster.rect(x, 38 + round(1.5 * math.sin(x * 0.3 + 1)), 1, 12, (0.93, 0.82, 0.62))
    poster.stamp(6, 14, (".....#....", "....##....", "...###....", "..####....", ".#####....", "......#...", "##########", ".########."), (0.97, 0.95, 0.9))
    poster.text(4, 43, "SUMMER", (0.8, 0.3, 0.25))
    write(poster, "poster")

    # 波。いろいろな向きの波を重ね、端をつなげる
    waves = [(1, 2, 0.35, 0.3), (2, 3, 0.25, 1.1), (-1, 4, 0.22, 2.0), (3, 5, 0.15, 0.7), (-3, 4, 0.14, 2.9), (5, 6, 0.09, 1.7), (-4, 8, 0.07, 0.2), (7, 5, 0.05, 2.3)]
    write_normal(f"{FOLDER}/waves", 96, lambda x, y: 0.03 * sum(a * math.sin(2 * math.pi * (i * x + j * y) + p) for i, j, a, p in waves))


# ------------------------------ 地形 ------------------------------

def build_land():
    m = model("land", "grass", "sand", "ballast", "far_grass")
    # 斜面・砂浜・裏の丘。表が上を向くよう、u を +Z、v を +X にする
    def field(part, x0, x1, z0, z1, step):
        sheet(m[part], lambda u, v: (x0 + (x1 - x0) * v, ground(x0 + (x1 - x0) * v, z0 + (z1 - z0) * u), z0 + (z1 - z0) * u), round((z1 - z0) / step), round((x1 - x0) / step))
    field("grass", -48.0, 60.0, 4.6, 10.6, 1.0)
    field("far_grass", -130.0, -48.0, 4.6, 10.6, 3.0)
    field("far_grass", 60.0, 130.0, 4.6, 10.6, 3.0)
    field("sand", -130.0, 130.0, 10.6, 28.6, 2.0)
    field("grass", -48.0, 60.0, -16.0, -8.0, 1.0)
    field("far_grass", -90.0, 100.0, -56.0, -16.0, 4.0)
    field("far_grass", -90.0, -48.0, -16.0, -8.0, 4.0)
    m["grass"].flat((-90, 0, -5.6), (ROAD[0], 0, -5.6), (ROAD[0], 0, -8.0), (-90, 0, -8.0))
    m["grass"].flat((ROAD[1], 0, -5.6), (100, 0, -5.6), (100, 0, -8.0), (ROAD[1], 0, -8.0))
    m["path"].flat((-90, 0, 1.4), (100, 0, 1.4), (100, 0, -5.6), (-90, 0, -5.6))
    # 線路の砂利の盛り土
    for x0, x1 in ((-120, ROAD[0] - 0.1), (ROAD[1] + 0.1, 120)):
        profile = ((1.3, 0.0), (1.75, 0.2), (TRACK + 1.35, 0.2), (TRACK + 1.8, 0.0))
        for (za, ya), (zb, yb) in zip(profile, profile[1:]):
            m["ballast"].flat((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za))
    # 踏切の道と、浜へ下りる坂
    x0, x1 = ROAD
    m["road"].flat((x0, 0.012, -8.0), (x0, 0.012, 1.3), (x1, 0.012, 1.3), (x1, 0.012, -8.0))
    block(m["road"], x0 - 0.1, x1 + 0.1, 0.0, 0.27, 1.3, TRACK + 1.8)
    sheet(m["road"], lambda u, v: (x0 + (x1 - x0) * v, ground(x0 + 1.6, 4.85 + 7.2 * u) + 0.03, 4.85 + 7.2 * u), 10, 1)
    for x in (x0 + 0.12, x1 - 0.2):
        m["line"].flat((x, 0.016, -8.0), (x, 0.016, 1.0), (x + 0.1, 0.016, 1.0), (x + 0.1, 0.016, -8.0))
    m["line"].flat((x0 + 0.25, 0.017, 0.35), (x0 + 0.25, 0.017, 0.65), (x1 - 0.25, 0.017, 0.65), (x1 - 0.25, 0.017, 0.35))
    m.write()

    m = model("rails")
    rng = random.Random(4)
    for i in range(140):
        x = -45.0 + i * 0.66
        if not ROAD[0] - 0.3 < x < ROAD[1] + 0.3:
            block(m["sleeper"], x - 0.11, x + 0.11, 0.18, 0.27, TRACK - 1.0 + rng.uniform(-0.03, 0.03), TRACK + 1.0)
    for z in (TRACK - 0.535, TRACK + 0.535):
        block(m["rail"], -120, 120, 0.2, 0.36, z - 0.03, z + 0.03)
        block(m["shine"], -120, 120, 0.36, 0.372, z - 0.022, z + 0.022)
    m.write()

    # 海。遠くまで 1 枚で、手前は波打ち際より陸へ入れておく
    m = model("sea", "water")
    m["water"].flat((-600, 0, 8), (-600, 0, 900), (600, 0, 900), (600, 0, 8))
    m.write()
    for name, lift, width in (("foam", 0.03, 0.34), ("foam_far", 0.02, 0.2)):
        m = model(name)
        rng = random.Random(len(name))
        edges = []
        for i in range(301):
            x = -90 + i * 0.6
            z = shore(x) + (0.0 if name == "foam" else 1.6 + 0.5 * math.sin(x * 0.4))
            ragged = 0.2 * (noise3(x * 1.7, 2.0, lift * 90) - 0.5)
            edges.append(((x, 0.0, z + ragged - width * (0.4 + 0.8 * noise3(x * 0.6, 5.0, 0.0))), (x, 0.0, z + ragged + width * 0.5)))
        for k, ((a, b), (c, d)) in enumerate(zip(edges, edges[1:])):
            if name == "foam" or noise3(k * 0.13, 8.0, 0.0) > 0.45:
                m["foam"].flat(a, b, d, c)
        m.write()
    m = model("wet_sand")
    sheet(m["wet"], lambda u, v: ((x := -90 + 180 * v), ground(x, (z := shore(x) - 1.7 - 0.5 * noise3(x * 0.3, 4.0, 1.0) + 3.4 * u)) + 0.025, z), 3, 150)
    m.write()

    # 左の岬と灯台、右の岬、沖の島
    def cape(m, cx, cz, radius_x, radius_z, height, seed, base=SEA):
        def point(u, v):
            a, r = 2 * math.pi * v, 1.0 - u
            bump = 0.72 + 0.5 * noise3(math.cos(a) * 1.8 + seed, 0.0, math.sin(a) * 1.8)
            h = height * (1 - r ** 2.4) * (0.55 + 0.9 * noise3(math.cos(a) * r * 2.6 + seed, 2.0, math.sin(a) * r * 2.6)) - 1.5 * r
            return (cx + math.cos(a) * radius_x * r * bump, base + h, cz + math.sin(a) * radius_z * r * bump)
        ring, points = 34, 7
        grid = [[point(j / points, i / ring) for i in range(ring)] for j in range(points + 1)]
        for j in range(points):
            for i in range(ring):
                k = (i + 1) % ring
                corners = (grid[j][i], grid[j + 1][i], grid[j + 1][k], grid[j][k]) if j < points - 1 else (grid[j][i], grid[j + 1][i], grid[j][k])
                m["rock" if j < (1 if base > SEA else 2) else "grass"].flat(*corners)
    m = model("cape", "grass")
    cape(m, -66, 78, 38, 24, 14, 1.0)
    m.write()
    m = model("far_cape")
    cape(m, 262, 300, 92, 36, 34, 7.0)
    m.write()
    # 線路の両端を隠す丘とトンネル
    m = model("tunnel_hills", "grass")
    for s in (-1, 1):
        cape(m, s * 136, TRACK - 6, 46, 52, 30, 3.0 + s, -0.5)
        a, b = sorted((s * 97.0, s * 104.0))
        block(m["stone"], a, b, 0.0, 6.6, TRACK - 4.2, TRACK - 2.0)
        block(m["stone"], a, b, 0.0, 6.6, TRACK + 2.0, TRACK + 4.2)
        block(m["stone"], a, b, 4.9, 6.6, TRACK - 2.0, TRACK + 2.0)
        block(m["dark"], *sorted((s * 101.0, s * 101.2)), 0.0, 4.9, TRACK - 2.0, TRACK + 2.0)
    m.write()
    # 道の向こうの松
    m, rng = model("pines"), random.Random(23)
    for i in range(24):
        x, z = 24.5 + i * 2.6 + rng.uniform(-0.8, 0.8), rng.choice((-6.6, -2.6, -0.9)) + rng.uniform(-0.6, 0.6)
        h, lean = rng.uniform(3.6, 6.4), rng.uniform(-0.7, 0.4)
        path_tube(m["bark"], [(x, -0.1, z), (x + lean * 0.3, h * 0.5, z), (x + lean, h, z)], 0.16, 6, 0.08)
        for k in range(5):
            y, reach = h * (0.55 + 0.12 * k), 1.5 - 0.2 * k
            a = 2.4 * k + i
            cushion(m["leaf" if k % 2 else "leaf_dark"], (x + lean * 0.8 + math.cos(a) * reach * 0.45, y + 0.3, z + math.sin(a) * reach * 0.45), (reach * 1.7, 0.75, reach * 1.5), 0.85, 7, 4)
    m.write()
    m = model("islands")
    for cx, cz, w, h in ((-95, 520, 90, 24), (-20, 610, 46, 13), (70, 560, 26, 8), (330, 540, 120, 40)):
        count = 14
        tops = [(cx + w * (i / count - 0.5) * 2, SEA + h * math.sin(math.pi * i / count) ** 0.8 * (0.7 + 0.6 * noise3(i * 0.7, cx, 0.0)), cz) for i in range(count + 1)]
        for a, b in zip(tops, tops[1:]):
            m["far"].flat((b[0], SEA - 1, cz), (a[0], SEA - 1, cz), a, b)
    m.write()
    m = model("lighthouse")
    lathe(m["white"], (0, 0, 0), [(2.2, -0.6), (2.2, 0.5), (1.6, 0.5), (1.35, 3.0)], 14)
    lathe(m["red"], (0, 0, 0), [(1.35, 3.0), (1.18, 5.2)], 14)
    lathe(m["white"], (0, 0, 0), [(1.18, 5.2), (1.02, 7.4), (1.5, 7.6), (1.5, 7.8), (0.8, 7.8)], 14)
    lathe(m["glow"], (0, 0, 0), [(0.72, 7.8), (0.72, 9.0)], 10)
    for k in range(6):
        a = math.pi * k / 3
        tube(m["dark"], (math.cos(a) * 0.76, 7.8, math.sin(a) * 0.76), (math.cos(a) * 0.76, 9.0, math.sin(a) * 0.76), 0.05, 0.05, 4)
    lathe(m["red"], (0, 0, 0), [(1.0, 9.0), (0.5, 9.8), (0.0, 10.2)], 10)
    block(m["dark"], -0.35, 0.35, 0.5, 1.7, -1.62, -1.4)
    for y in (3.7, 6.0):
        block(m["dark"], -0.16, 0.16, y, y + 0.5, -1.36, -1.0)
    m.write()

    # 裏の丘の家
    rng = random.Random(15)
    m = model("hill_houses")
    for x, z, turn_degrees in ((-24, -21, 12), (-14, -27, -8), (-3, -22, 4), (8, -29, -14), (27, -20, 10), (36, -27, -6), (-34, -29, 0)):
        house = Model(FOLDER, "house")
        w, h = rng.uniform(4.5, 6.5), rng.uniform(2.6, 3.4)
        block(house["wall"], -w / 2, w / 2, -2.0, h, -2.0, 2.0)
        for a, b in (((-w / 2 - 0.3, h - 0.1, 2.4), (0, h + 1.6, 0)), ((-w / 2 - 0.3, h - 0.1, -2.4), (0, h + 1.6, 0))):
            s = 1 if a[2] > 0 else -1
            corners = [(-w / 2 - 0.3, h - 0.1, a[2]), (w / 2 + 0.3, h - 0.1, a[2]), (w / 2 + 0.3, h + 1.6, 0), (-w / 2 - 0.3, h + 1.6, 0)]
            house["roof"].flat(*(corners if s > 0 else reversed(corners)))
        for s in (-1, 1):
            corners = [(s * w / 2, h - 0.1, -2.0), (s * w / 2, h - 0.1, 2.0), (s * w / 2, h + 1.55, 0)]
            house["wall"].flat(*(corners if s < 0 else reversed(corners)))
        for i in range(3):
            left = -w / 2 + 0.5 + i * (w - 1.8) / 2
            block(house["window" if rng.random() < 0.6 else "dark"], left, left + 0.9, 0.9, 1.9, 2.0, 2.05)
        put_model(m, house, (x, ground(x, z) + 0.3, z), (0, turn_degrees, 0))
    m.write()

    m = model("trees")
    for _ in range(78):
        x, z = rng.uniform(-70, 80), rng.uniform(-52, -15)
        size = rng.uniform(1.3, 2.7)
        if any(abs(x - hx) < 4.6 and -1 < z - hz < 9 for hx, hz in ((-24, -21), (-14, -27), (-3, -22), (8, -29), (27, -20), (36, -27), (-34, -29))):
            continue
        y = ground(x, z)
        tube(m["bark"], (x, y - 0.3, z), (x, y + size, z), 0.18, 0.12, 5)
        blob(m[rng.choice(("leaf", "leaf", "leaf_dark"))], (x, y + size * 1.55, z), size, rng)
    m.write()


# ------------------------------ 駅 ------------------------------

def build_station():
    x0, x1, z0, z1 = PLATFORM
    m = model("platform", "deck", "tactile")
    block(m["deck"], x0, x1, DECK - 0.12, DECK, z0, z1)
    block(m["side"], x0 + 0.08, x1 - 0.08, -0.05, DECK - 0.12, z0 + 0.05, z1 - 0.12)
    m["tactile"].flat((x0 + 0.2, DECK + 0.006, z1 - 0.88), (x0 + 0.2, DECK + 0.006, z1 - 0.58), (x1 - 0.2, DECK + 0.006, z1 - 0.58), (x1 - 0.2, DECK + 0.006, z1 - 0.88))
    m["line"].flat((x0, DECK + 0.006, z1 - 0.16), (x0, DECK + 0.006, z1 - 0.04), (x1, DECK + 0.006, z1 - 0.04), (x1, DECK + 0.006, z1 - 0.16))
    for i in range(19):
        x = x0 + 0.3 + i * 1.42
        block(m["seam"], x, x + 0.03, 0.05, DECK - 0.13, z1 - 0.125, z1 - 0.115)
    # 踏切の側の坂
    m["deck"].flat((x1, DECK, z0), (x1, DECK, z1), (x1 + 2.6, 0.02, z1), (x1 + 2.6, 0.02, z0))
    m["side"].flat((x1, 0, z1), (x1 + 2.6, 0.0, z1), (x1, DECK, z1))
    m.write()

    # ホームの柵（陸の側）
    m = model("platform_fence")
    for i in range(24):
        x = x0 + 0.1 + i * 1.1
        if 2.6 < x < 7.9 or (-6.3 < x < 2.6 and i % 1):
            continue
        block(m["wood"], x, x + 0.09, DECK, DECK + 1.0, z0, z0 + 0.09)
    for a, b in ((x0 + 0.1, 2.7), (7.8, x1 - 0.2)):
        for y in (0.4, 0.82):
            block(m["wood"], a, b, DECK + y, DECK + y + 0.08, z0 + 0.02, z0 + 0.07)
    m.write()

    # 屋根。柱は陸の側に寄せ、海の側へ深く出す
    m = model("shelter", "wood", "roof")
    a, b, back, front = -6.4, 8.4, z0 - 0.35, 0.95
    height = lambda z: DECK + 2.62 + 0.18 * (z - back)
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0, 8.0):
        block(m["post"], x - 0.065, x + 0.065, DECK, height(-1.05) - 0.1, -1.115, -0.985)
        block(m["stone"], x - 0.11, x + 0.11, DECK, DECK + 0.12, -1.16, -0.94)
        beam, brace = Mesh(), Mesh()
        block(beam, x - 0.05, x + 0.05, -0.06, 0.06, back, front)
        place(m["post"], beam, (0, height(0) - 0.16, 0), (-10.2, 0, 0))
        tube(brace, (x, height(-1.05) - 0.95, -1.0), (x, height(-0.2) - 0.2, -0.15), 0.04, 0.04, 4)
        place(m["post"], brace, (0, 0, 0))
    for z in (back + 0.1, -1.05, -0.05, front - 0.1):
        block(m["post"], a, b, height(z) - 0.12, height(z) - 0.03, z - 0.045, z + 0.045)
    under = [(a, height(back), back), (b, height(back), back), (b, height(front), front), (a, height(front), front)]
    m["wood"].flat(*under)
    # 波板の屋根
    ribs = 74
    for i in range(ribs):
        xa, xb = a - 0.1 + (b - a + 0.2) * i / ribs, a - 0.1 + (b - a + 0.2) * (i + 1) / ribs
        ya, yb = 0.06 + 0.035 * (i % 2), 0.06 + 0.035 * ((i + 1) % 2)
        m["roof"].flat((xa, height(back) + ya, back - 0.08), (xa, height(front) + ya, front + 0.08), (xb, height(front) + yb, front + 0.08), (xb, height(back) + yb, back - 0.08))
    block(m["post"], a - 0.1, b + 0.1, height(front) - 0.1, height(front) + 0.06, front + 0.02, front + 0.07)
    block(m["post"], a - 0.1, b + 0.1, height(back) - 0.1, height(back) + 0.06, back - 0.07, back - 0.02)
    m.write()

    # 軒につるした灯り
    m = model("shelter_lamp")
    tube(m["dark"], (0, 0, 0), (0, -0.3, 0), 0.01, 0.01, 4)
    lathe(m["shade"], (0, -0.42, 0), [(0.19, 0.0), (0.17, 0.02), (0.05, 0.1), (0.03, 0.14), (0.0, 0.14)], 12)
    lathe(m["shade"], (0, -0.42, 0), [(0.0, 0.09), (0.05, 0.09), (0.19, 0.0)], 12)
    lathe(m["glow"], (0, -0.42, 0), [(0.0, -0.055), (0.05, -0.02), (0.045, 0.03), (0.0, 0.06)], 8)
    m.write()

    # 駅舎。正面は線路の側（+Z）
    m = model("station_house", "wall")
    x0, x1, zb, zf, top = 2.8, 7.6, -4.9, z0 - 0.02, DECK + 2.75
    block(m["wall"], x0, x1, 0.35, top, zb, zf)
    block(m["stone"], x0 - 0.05, x1 + 0.05, -0.1, 0.35, zb - 0.05, zf - 0.02)
    ridge, eave = top + 1.15, top - 0.05
    middle = (zb + zf) / 2
    for s in (-1, 1):
        edge = middle + s * ((zf - zb) / 2 + 0.45)
        for k in range(9):
            t0, t1 = k / 9, (k + 1) / 9
            ya, yb = eave + (ridge - eave) * t0, eave + (ridge - eave) * t1
            za, zc = edge + (middle - edge) * t0, edge + (middle - edge) * t1
            quad = [(x0 - 0.4, ya + 0.09, za), (x1 + 0.4, ya + 0.09, za), (x1 + 0.4, yb + 0.05, zc), (x0 - 0.4, yb + 0.05, zc)]
            m["tile"].flat(*(quad if s > 0 else reversed(quad)))
            lip = [(x0 - 0.4, ya + 0.02, za), (x1 + 0.4, ya + 0.02, za), (x1 + 0.4, ya + 0.09, za), (x0 - 0.4, ya + 0.09, za)]
            m["tile"].flat(*(lip if s > 0 else reversed(lip)))
        under = [(x0 - 0.4, eave, edge), (x1 + 0.4, eave, edge), (x1 + 0.4, ridge - 0.05, middle), (x0 - 0.4, ridge - 0.05, middle)]
        m["trim"].flat(*(under if s < 0 else reversed(under)))
        side = x0 if s < 0 else x1
        gable = [(side, top - 0.1, zb), (side, top - 0.1, zf), (side, ridge - 0.15, middle)]
        m["wall"].flat(*(gable if s < 0 else reversed(gable)))
    block(m["tile"], x0 - 0.45, x1 + 0.45, ridge, ridge + 0.13, middle - 0.1, middle + 0.1)
    # 入口・窓・切符の窓口
    y = DECK
    block(m["dark"], 4.55, 5.65, y, y + 2.1, zf, zf + 0.012)
    block(m["trim"], 4.45, 4.55, y, y + 2.2, zf, zf + 0.06)
    block(m["trim"], 5.65, 5.75, y, y + 2.2, zf, zf + 0.06)
    block(m["trim"], 4.4, 5.8, y + 2.1, y + 2.22, zf, zf + 0.08)
    block(m["window"], 4.62, 5.58, y + 0.9, y + 1.95, zf + 0.01, zf + 0.02)
    for x in (4.62, 5.09, 5.54):
        block(m["trim"], x, x + 0.05, y + 0.05, y + 2.05, zf + 0.015, zf + 0.04)
    for h in (0.05, 0.85, 1.4, 2.0):
        block(m["trim"], 4.62, 5.58, y + h, y + h + 0.05, zf + 0.015, zf + 0.04)
    for left, right in ((3.1, 4.15), (6.05, 7.3)):
        block(m["window"], left, right, y + 0.95, y + 1.85, zf, zf + 0.012)
        for x in (left - 0.06, (left + right) / 2 - 0.02, right):
            block(m["trim"], x, x + 0.06, y + 0.9, y + 1.9, zf, zf + 0.04)
        for h in (0.88, 1.38, 1.85):
            block(m["trim"], left - 0.06, right + 0.06, y + h, y + h + 0.05, zf, zf + 0.045)
        block(m["trim"], left - 0.1, right + 0.1, y + 0.8, y + 0.88, zf, zf + 0.14)
    for z in (-2.4, -3.9):
        block(m["window"], x0 - 0.012, x0, y + 0.7, y + 1.6, z - 0.4, z + 0.4)
        for k in (-0.44, -0.02, 0.4):
            block(m["trim"], x0 - 0.05, x0, y + 0.65, y + 1.65, z + k, z + k + 0.05)
        for h in (0.62, 1.12, 1.6):
            block(m["trim"], x0 - 0.05, x0, y + h, y + h + 0.05, z - 0.44, z + 0.45)
    m.write()

    # ベンチ。背もたれが陸の側
    m = model("bench", "wood")
    for i in range(4):
        z = -0.02 + i * 0.115
        block(m["wood"], -0.9, 0.9, 0.42, 0.455, z, z + 0.1)
    for i in range(3):
        slat = Mesh()
        block(slat, -0.9, 0.9, 0.0, 0.09, 0.0, 0.03)
        place(m["wood"], slat, (0, 0.52 + i * 0.125, -0.07 - i * 0.022), (-10, 0, 0))
    for x in (-0.72, 0.68):
        block(m["iron"], x, x + 0.045, 0.0, 0.42, 0.33, 0.38)
        block(m["iron"], x, x + 0.045, 0.0, 0.42, -0.03, 0.02)
        block(m["iron"], x, x + 0.045, 0.38, 0.42, -0.03, 0.42)
        tube(m["iron"], (x + 0.022, 0.42, -0.02), (x + 0.022, 0.9, -0.14), 0.022, 0.022, 4)
        path_tube(m["iron"], [(x + 0.022, 0.68, -0.07), (x + 0.022, 0.68, 0.3), (x + 0.022, 0.62, 0.38), (x + 0.022, 0.44, 0.38)], 0.018, 5)
    m.write()

    m = model("name_sign", "board")
    for x in (-0.86, 0.8):
        block(m["post"], x, x + 0.06, 0.0, 1.95, -0.03, 0.03)
    block(m["board"], -0.9, 0.9, 1.05, 1.89, -0.035, 0.035)
    m.write()

    m = model("notice", "timetable", "poster")
    block(m["post"], -0.62, 0.62, 0.0, 0.95, 0.0, 0.03)
    block(m["cork"], -0.58, 0.58, 0.05, 0.9, 0.03, 0.035)
    m["timetable"].flat((-0.52, 0.12, 0.04), (-0.02, 0.12, 0.04), (-0.02, 0.8, 0.04), (-0.52, 0.8, 0.04))
    m["poster"].flat((0.06, 0.16, 0.04), (0.5, 0.16, 0.04), (0.5, 0.78, 0.04), (0.06, 0.78, 0.04))
    m.write()

    m = model("clock", "face")
    tube(m["dark"], (0, 0, 0), (0, -0.16, 0), 0.014, 0.014, 5)
    ring = Mesh()
    lathe(ring, (0, 0, 0), [(0.0, -0.05), (0.2, -0.05), (0.21, 0.0), (0.2, 0.05), (0.18, 0.05)], 20)
    for turned in (0, 180):
        place(m["dark"], ring, (0, -0.36, 0), (90, turned, 0))
        face = Mesh()
        points = [(math.cos(2 * math.pi * i / 20) * 0.18, math.sin(2 * math.pi * i / 20) * 0.18, 0.046) for i in range(20)]
        face.flat(*points)
        place(m["face"], face, (0, -0.36, 0), (0, turned, 0))
    m.write()

    # 丸い郵便ポスト
    m = model("postbox")
    lathe(m["red"], (0, 0, 0), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.14), (0.19, 0.18), (0.19, 1.05), (0.225, 1.08), (0.225, 1.14), (0.17, 1.24), (0.0, 1.3)], 16)
    block(m["dark"], -0.09, 0.09, 0.93, 0.96, 0.17, 0.195)
    block(m["white"], -0.07, 0.07, 0.6, 0.78, 0.17, 0.194)
    m.write()

    m = model("planter")
    block(m["wood"], -0.42, 0.42, 0.0, 0.2, -0.12, 0.12)
    block(m["soil"], -0.39, 0.39, 0.2, 0.205, -0.09, 0.09)
    rng = random.Random(6)
    for i in range(26):
        x, z, h = rng.uniform(-0.37, 0.37), rng.uniform(-0.08, 0.08), rng.uniform(0.09, 0.24)
        a = rng.uniform(0, 6.28)
        leaf(m["leaf"], (x, 0.2, z), (x + math.cos(a) * 0.09, 0.2 + h * 0.7, z + math.sin(a) * 0.09), 0.05, 0.02, 0.2, 2)
        if i % 2:
            tube(m["leaf"], (x, 0.2, z), (x, 0.2 + h, z), 0.004, 0.004, 4)
            for k in range(5):
                b = a + 2 * math.pi * k / 5
                leaf(m[("flower", "flower_b")[i % 4 == 1]], (x, 0.2 + h, z), (x + math.cos(b) * 0.042, 0.215 + h, z + math.sin(b) * 0.042), 0.036, 0.008, 0.1, 2)
            lathe(m["center"], (x, 0.203 + h, z), [(0.012, 0.0), (0.0, 0.012)], 6)
    m.write()

    # ベンチの上に置いた物
    m = model("straw_hat")
    lathe(m["straw"], (0, 0, 0), [(0.2, 0.012), (0.19, 0.004), (0.1, 0.012)][::-1], 18)
    lathe(m["straw"], (0, 0, 0), [(0.2, 0.012), (0.11, 0.02), (0.098, 0.09), (0.07, 0.115), (0.0, 0.12)], 18)
    lathe(m["ribbon"], (0, 0, 0), [(0.113, 0.022), (0.108, 0.05)], 18)
    m.write()
    m = model("tote_bag")
    cushion(m["cloth"], (0, 0.15, 0), (0.32, 0.3, 0.12), 0.35, 14, 8)
    for z in (-0.03, 0.03):
        path_tube(m["cloth"], [(-0.08, 0.27, z), (-0.07, 0.4, z * 1.5), (0.0, 0.45, z * 2), (0.07, 0.4, z * 1.5), (0.08, 0.27, z)], 0.009, 5)
    block(m["print"], -0.06, 0.06, 0.1, 0.2, -0.066, -0.055)
    block(m["print"], -0.06, 0.06, 0.1, 0.2, 0.055, 0.066)
    m.write()
    m = model("soda")
    lathe(m["glass"], (0, 0, 0), [(0.0, 0.0), (0.029, 0.0), (0.03, 0.09), (0.018, 0.125), (0.022, 0.15), (0.016, 0.18), (0.017, 0.2), (0.0, 0.2)], 10)
    lathe(m["label"], (0, 0, 0), [(0.0305, 0.03), (0.0308, 0.075)], 10)
    m.write()
    m = model("paperback")
    block(m["cover"], -0.055, 0.055, 0.0, 0.018, -0.078, 0.078)
    block(m["page"], -0.053, 0.0555, 0.003, 0.015, -0.0785, 0.0785)
    block(m["mark"], 0.02, 0.028, 0.012, 0.0135, -0.11, -0.07)
    m.write()


# ------------------------------ 電車と踏切 ------------------------------

def build_train():
    """1 両の気動車。真ん中が原点で、長さは X"""
    m = model("train")
    half, side, floor, top = 6.6, 1.32, 0.95, 3.45
    block(m["cream"], -half, half, floor + 0.75, top, -side, side)
    block(m["red"], -half - 0.01, half + 0.01, floor, floor + 0.75, -side - 0.01, side + 0.01)
    block(m["red"], -half - 0.01, half + 0.01, top - 0.32, top - 0.2, -side - 0.012, side + 0.012)
    block(m["roof"], -half + 0.1, half - 0.1, top, top + 0.12, -side + 0.12, side - 0.12)
    block(m["roof"], -half + 0.4, half - 0.4, top + 0.12, top + 0.2, -side + 0.35, side - 0.35)
    for x in (-3.4, 0.4, 3.6):
        block(m["gray"], x - 0.6, x + 0.6, top + 0.2, top + 0.42, -0.5, 0.5)
    for s in (-1, 1):
        z = s * side
        face = lambda part, a, b, c, d, out=0.02: block(m[part], a, b, c, d, *sorted((z, z + s * out)))
        for x in (-5.3, 4.3):
            face("gray", x, x + 1.0, floor + 0.05, top - 0.42, 0.018)
            for k in (0.1, 0.55):
                face("window", x + k, x + k + 0.35, floor + 0.95, top - 0.65, 0.025)
        for i in range(7):
            x = -4.05 + i * 1.17
            face("trim", x - 0.05, x + 1.05, floor + 0.9, top - 0.5, 0.022)
            face("window", x + 0.03, x + 0.97, floor + 0.97, top - 0.57, 0.03)
            face("trim", x + 0.03, x + 0.97, top - 0.9, top - 0.86, 0.035)
        # 前と後ろの顔
        end = s * half
        nose = lambda part, a, b, c, d, out: block(m[part], *sorted((end, end + s * out)), c, d, a, b)
        nose("trim", -1.12, 1.12, floor + 0.88, top - 0.42, 0.03)
        for a, b in ((-1.04, -0.42), (-0.34, 0.34), (0.42, 1.04)):
            nose("glass", a, b, floor + 0.95, top - 0.5, 0.045)
        nose("dark", -0.42, 0.42, top - 0.3, top - 0.08, 0.05)
        nose("sign", -0.36, 0.36, top - 0.27, top - 0.11, 0.06)
        for z in (-0.88, 0.88):
            nose("lamp" if s > 0 else "tail", z - 0.13, z + 0.13, floor + 0.36, floor + 0.6, 0.05)
        nose("gray", -0.25, 0.25, floor - 0.12, floor + 0.12, 0.28)
        nose("dark", -1.2, 1.2, floor - 0.42, floor - 0.02, 0.02)
    block(m["dark"], -half + 0.3, half - 0.3, floor - 0.2, floor, -1.1, 1.1)
    for x, w in ((-1.6, 1.4), (0.4, 1.0), (1.9, 0.8)):
        block(m["dark"], x - w / 2, x + w / 2, floor - 0.55, floor - 0.2, -1.0, 1.0)
    for x in (-4.6, 4.6):
        block(m["dark"], x - 1.2, x + 1.2, floor - 0.5, floor - 0.22, -0.8, 0.8)
        for dx in (-0.8, 0.8):
            wheel = Mesh()
            lathe(wheel, (0, 0, 0), [(0.0, -0.06), (0.36, -0.06), (0.36, 0.06), (0.0, 0.06)], 14)
            for z in (-0.56, 0.56):
                place(m["gray"], wheel, (x + dx, 0.73, z), (90, 0, 0))
    m.write()

    m = model("crossing")
    for k in range(9):
        lathe(m["yellow" if k % 2 else "black"], (0, 0, 0), [(0.055, k * 0.24), (0.055, (k + 1) * 0.24)], 8)
    lathe(m["gray"], (0, 0, 0), [(0.055, 2.16), (0.05, 2.95), (0.0, 2.98)], 8)
    block(m["stone"], -0.2, 0.2, -0.1, 0.1, -0.2, 0.2)
    for s in (-1, 1):
        for k in range(6):
            piece = Mesh()
            block(piece, -0.55 + k * 1.1 / 6, -0.55 + (k + 1) * 1.1 / 6, -0.065, 0.065, -0.012, 0.012)
            place(m["yellow" if k % 2 else "black"], piece, (0, 2.72, -0.07 - 0.012 * s), (0, 0, s * 38))
    block(m["black"], -0.42, 0.42, 1.98, 2.06, -0.06, 0.02)
    for x in (-0.3, 0.3):
        hood = Mesh()
        lathe(hood, (0, 0, 0), [(0.0, -0.02), (0.13, -0.02), (0.14, 0.05), (0.105, 0.03), (0.0, 0.03)], 14)
        place(m["black"], hood, (x, 2.02, -0.07), (-90, 0, 0))
    block(m["yellow"], -0.17, 0.17, 1.3, 1.62, -0.09, -0.05)
    block(m["black"], -0.12, 0.12, 1.4, 1.52, -0.095, -0.09)
    m.write()
    m = model("crossing_lamp")
    bulb = Mesh()
    lathe(bulb, (0, 0, 0), [(0.1, 0.0), (0.08, 0.03), (0.0, 0.04)], 12)
    place(m["glow"], bulb, (0, 0, 0), (-90, 0, 0))
    m.write()


# ------------------------------ 外の物 ------------------------------

def build_outside():
    m = model("bicycle")
    for x in (-0.52, 0.52):
        rim = [(x + math.cos(a) * 0.32, 0.34 + math.sin(a) * 0.32, 0.0) for a in (2 * math.pi * i / 22 for i in range(23))]
        path_tube(m["tire"], rim, 0.019, 5)
        for i in range(10):
            a = math.pi * i / 5
            tube(m["metal"], (x, 0.34, 0), (x + math.cos(a) * 0.31, 0.34 + math.sin(a) * 0.31, 0), 0.004, 0.004, 3)
        arc = [(x + math.cos(a) * 0.365, 0.34 + math.sin(a) * 0.365, 0.0) for a in (math.radians(20 + 14 * i) for i in range(11))]
        path_tube(m["frame"], arc, 0.02, 4)
    for a, b in (((-0.52, 0.34), (-0.1, 0.3)), ((-0.52, 0.34), (-0.2, 0.72)), ((-0.1, 0.3), (-0.24, 0.82)), ((-0.1, 0.3), (0.3, 0.66)), ((-0.16, 0.5), (0.31, 0.72)), ((0.52, 0.34), (0.27, 0.95))):
        tube(m["frame"], (*a, 0), (*b, 0), 0.019, 0.019, 6)
    path_tube(m["metal"], [(0.16, 0.99, -0.27), (0.24, 1.01, -0.2), (0.27, 0.96, 0.0), (0.24, 1.01, 0.2), (0.16, 0.99, 0.27)], 0.012, 5)
    for z in (-0.27, 0.27):
        tube(m["tire"], (0.16, 0.99, z), (0.04, 0.97, z * 1.03), 0.018, 0.018, 6)
    cushion(m["seat"], (-0.25, 0.87, 0), (0.25, 0.08, 0.17), 0.7, 12, 6)
    lathe(m["metal"], (-0.1, 0.3, 0), [(0.0, -0.02), (0.02, 0.0), (0.0, 0.02)], 6)
    gear = Mesh()
    lathe(gear, (0, 0, 0), [(0.0, 0.0), (0.09, 0.0), (0.09, 0.01), (0.0, 0.012)], 12)
    place(m["metal"], gear, (-0.1, 0.3, 0.03), (90, 0, 0))
    tube(m["metal"], (-0.1, 0.3, 0.06), (0.0, 0.17, 0.06), 0.009, 0.009, 4)
    block(m["tire"], -0.03, 0.05, 0.155, 0.175, 0.05, 0.14)
    # かごと花束
    for y in (0.72, 0.8, 0.88, 0.96):
        w = 0.13 + (y - 0.72) * 0.12
        path_tube(m["basket"], [(0.36, y, -w), (0.36 + w * 1.7, y, -w), (0.36 + w * 1.7, y, w), (0.36, y, w), (0.36, y, -w)], 0.007, 4)
    for k in range(7):
        z = -0.13 + k * 0.043
        tube(m["basket"], (0.585, 0.72, z), (0.63, 0.96, z * 1.22), 0.005, 0.005, 3)
    for z in (-1, 1):
        for k in range(5):
            tube(m["basket"], (0.38 + k * 0.045, 0.72, z * 0.13), (0.38 + k * 0.055, 0.96, z * 0.16), 0.005, 0.005, 3)
    block(m["basket"], 0.36, 0.59, 0.715, 0.725, -0.13, 0.13)
    rng = random.Random(3)
    for i in range(9):
        a, r = 2.4 * i, 0.035 * (i % 3)
        x, y, z = 0.47 + math.cos(a) * r * 1.6, 1.0 + rng.uniform(0, 0.1), math.sin(a) * r * 1.8
        tube(m["leaf"], (0.47, 0.74, 0), (x, y, z), 0.006, 0.004, 4)
        cushion(m[("flower", "flower_b", "flower")[i % 3]], (x, y, z), (0.075, 0.05, 0.075), 0.9, 8, 5)
    tube(m["metal"], (-0.42, 0.3, 0.03), (-0.5, 0.01, 0.17), 0.009, 0.009, 4)
    m.write()

    # ひまわり。少しずつ違う 3 本
    for n, (height, tilt) in enumerate(((1.65, 24), (1.35, 34), (1.95, 16))):
        m, rng = model(f"sunflower_{n}"), random.Random(40 + n)
        path_tube(m["stem"], [(0, 0, 0), (0.03, height * 0.5, 0.01), (0.0, height, 0.05)], 0.022, 6, 0.016)
        for k in range(7):
            a, y = 2.4 * k + n, height * (0.18 + 0.1 * k)
            leaf(m["leaf"], (0.015, y, 0.01), (math.cos(a) * 0.32, y + 0.1, math.sin(a) * 0.32), 0.2, 0.14, 0.15, 3)
        head, petals = Mesh(), Mesh()
        lathe(head, (0, 0, 0), [(0.0, -0.03), (0.07, -0.02), (0.115, 0.01), (0.1, 0.035), (0.0, 0.025)], 14)
        for ring, count, length in ((0, 15, 0.16), (1, 13, 0.13)):
            for k in range(count):
                a = 2 * math.pi * (k + ring * 0.5) / count
                thin_leaf(petals, (math.cos(a) * 0.09, 0.01 + ring * 0.012, math.sin(a) * 0.09), (math.cos(a) * (0.09 + length), 0.03 + ring * 0.03, math.sin(a) * (0.09 + length)), 0.066, 0.02)
        place(m["seed"], head, (0, height, 0.07), (90 - tilt, 0, 0))
        place(m["petal"], petals, (0, height, 0.07), (90 - tilt, 0, 0))
        m.write()

    # 草むら。穂のある物と、葉だけの物
    for n in range(2):
        m, rng = model(f"grass_{n}"), random.Random(60 + n)
        for k in range(26):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, 0.28)
            x, z, h = math.cos(a) * r, math.sin(a) * r, rng.uniform(0.3, 0.75)
            leaf(m["blade" if k % 3 else "blade_light"], (x, 0, z), (x + math.cos(a) * h * 0.35, h, z + math.sin(a) * h * 0.35), 0.035, 0.06, 0.2, 2)
        if n == 0:
            for k in range(8):
                a, r, h = rng.uniform(0, 6.28), rng.uniform(0, 0.2), rng.uniform(0.85, 1.25)
                base, tip = (math.cos(a) * r, 0, math.sin(a) * r), (math.cos(a) * (r + 0.16), h, math.sin(a) * (r + 0.16))
                tube(m["blade_light"], base, tip, 0.006, 0.004, 4)
                for j in range(9):
                    b, y = 2.4 * j, 0.24 * j / 9
                    thin_leaf(m["plume"], add(tip, (0, y - 0.06, 0)), add(tip, (math.cos(b) * 0.05 + math.cos(a) * 0.05, y + 0.07, math.sin(b) * 0.05 + math.sin(a) * 0.05)), 0.024, 0.02)
        m.write()

    # 斜面の草。1 つのモデルにまとめる
    m, rng = model("slope_grass"), random.Random(71)
    for _ in range(520):
        x, z = rng.uniform(-22, 30), rng.choice((rng.uniform(5.0, 10.4), rng.uniform(5.0, 7.5), rng.uniform(-13.0, -8.2)))
        if ROAD[0] - 0.4 < x < ROAD[1] + 0.4:
            continue
        y = ground(x, z)
        for k in range(4):
            a, h = rng.uniform(0, 6.28), rng.uniform(0.18, 0.45)
            thin_leaf(m["blade" if k else "blade_light"], (x + 0.05 * k, y - 0.02, z), (x + 0.05 * k + math.cos(a) * h * 0.5, y + h, z + math.sin(a) * h * 0.5), 0.05, 0.05)
    m.write()

    m = model("guard_fence")
    for i in range(48):
        x = -34.0 + i * 1.5
        if ROAD[0] - 0.7 < x < ROAD[1] + 0.7:
            continue
        block(m["post"], x - 0.05, x + 0.05, -0.2, 0.92, 4.95, 5.05)
        if not ROAD[0] - 0.7 < x + 1.5 < ROAD[1] + 0.7:
            for y in (0.42, 0.78):
                block(m["post"], x, x + 1.5, y, y + 0.07, 4.97, 5.03)
    m.write()

    # 電柱。電線はまとめて 1 つ
    m = model("utility_pole")
    lathe(m["pole"], (0, 0, 0), [(0.14, 0.0), (0.1, 7.6), (0.0, 7.62)], 8)
    for y, w in ((7.1, 0.85), (6.5, 0.7)):
        block(m["dark"], -0.05, 0.05, y, y + 0.09, -w, w)
        for z in (-w + 0.08, w - 0.08):
            lathe(m["insulator"], (0, y + 0.09, z), [(0.035, 0.0), (0.045, 0.05), (0.02, 0.13), (0.0, 0.13)], 6)
    lathe(m["dark"], (0.24, 5.4, 0), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.6), (0.0, 0.66)], 10)
    m.write()
    m = model("wires")
    xs = [-58, -36, -14.5, 12.0, 36, 60]
    for a, b in zip(xs, xs[1:]):
        for y, z, sag in ((7.32, -0.77, 0.7), (7.32, 0.77, 0.75), (6.72, -0.62, 0.6), (6.72, 0.62, 0.65)):
            path_tube(m["wire"], [(a + (b - a) * i / 10, y - sag * math.sin(math.pi * i / 10), -5.2 + z) for i in range(11)], 0.017, 3)
    m.write()

    m = model("gull")
    cushion(m["white"], (0, 0, 0), (0.42, 0.13, 0.13), 0.95, 10, 6)
    cushion(m["white"], (0.22, 0.03, 0), (0.12, 0.1, 0.09), 1.0, 8, 5)
    tube(m["beak"], (0.27, 0.025, 0), (0.34, 0.01, 0), 0.016, 0.005, 4)
    m["gray"].flat((-0.18, 0.0, 0.05), (-0.36, 0.01, 0.07), (-0.36, 0.01, -0.07), (-0.18, 0.0, -0.05))
    m.write()
    m = model("gull_wing")
    for a, b, part in (((0.0, 0.0), (0.42, 0.12), "gray"), ((0.42, 0.12), (0.8, 0.05), "gray"), ((0.8, 0.05), (0.92, 0.02), "tip")):
        w0, w1 = 0.13 * (1 - a[0] * 0.6), 0.13 * (1 - b[0] * 0.85)
        quad = [(w0, a[1], a[0]), (w1 - b[0] * 0.12, b[1], b[0]), (-w1 - b[0] * 0.12, b[1], b[0]), (-w0, a[1], a[0])]
        m[part].flat(*quad)
        m["white" if part == "gray" else "tip"].flat(*(add(p, (0, -0.006, 0)) for p in reversed(quad)))
    m.write()
    # 柵にとまるカモメ
    m = model("gull_sitting")
    cushion(m["white"], (0, 0.14, 0), (0.32, 0.16, 0.15), 0.9, 12, 7)
    cushion(m["gray"], (-0.04, 0.17, 0), (0.29, 0.12, 0.165), 0.9, 12, 6)
    cushion(m["white"], (0.13, 0.26, 0), (0.12, 0.11, 0.1), 0.95, 10, 6)
    tube(m["beak"], (0.18, 0.255, 0), (0.25, 0.24, 0), 0.015, 0.005, 4)
    for z in (-0.045, 0.045):
        block(m["dark"], 0.155, 0.17, 0.268, 0.283, *sorted((z * 0.95, z * 1.12)))
        tube(m["beak"], (0.0, 0.0, z * 0.7), (0.0, 0.08, z * 0.7), 0.007, 0.007, 4)
    m.write()

    m = model("sail_boat")
    cushion(m["hull"], (0, 0.1, 0), (5.2, 1.2, 1.6), 0.7, 14, 6)
    tube(m["mast"], (0.2, 0.3, 0), (0.2, 7.4, 0), 0.08, 0.05, 5)
    for sail in (((0.05, 1.0, 0), (-2.5, 1.1, 0), (0.05, 7.2, 0)), ((2.4, 0.9, 0), (0.35, 1.0, 0), (0.35, 6.4, 0))):
        m["sail"].flat(*sail)
        m["sail"].flat(*reversed(sail))
    m.write()

    # 入道雲。上の塊ほど明るい
    for n in range(3):
        m, rng = model(f"cloud_{n}"), random.Random(90 + n)
        for k in range(46):
            y = 9.0 * rng.random() ** 1.6
            width = (13.0 - y * 1.05) * (0.8 + 0.2 * n)
            x, size = rng.uniform(-1, 1) * width, rng.uniform(2.2, 4.4) * (1 - y * 0.045)
            part = "low" if y < 1.6 else "middle" if y < 5.0 else "top"
            cushion(m[part], (x, y - 0.2 * abs(x) * 0.3 + size * 0.3, rng.uniform(-2, 2) - y * 0.12), (size * 1.35, size, size), 0.95, 8, 5)
        m.write()

    m = model("vending_machine")
    block(m["body"], -0.5, 0.5, 0.06, 1.85, -0.32, 0.36)
    block(m["dark"], -0.46, 0.46, 0.0, 0.06, -0.28, 0.32)
    block(m["panel"], -0.45, 0.45, 0.88, 1.68, -0.325, -0.32)
    block(m["body"], -0.5, 0.5, 1.68, 1.85, -0.37, -0.32)
    block(m["sign"], -0.42, 0.42, 1.71, 1.82, -0.376, -0.37)
    for s in (-1, 1):
        block(m["body"], *sorted((s * 0.45, s * 0.5)), 0.8, 1.68, -0.37, -0.32)
    rng = random.Random(8)
    for row in range(3):
        y = 0.92 + row * 0.26
        block(m["dark"], -0.45, 0.45, y - 0.035, y, -0.36, -0.325)
        for k in range(8):
            x, part = -0.39 + k * 0.111, rng.choice(("can_red", "can_blue", "can_green", "can_white", "can_yellow"))
            tall = 0.17 if row else 0.13
            lathe(m[part], (x, y, -0.345), [(0.03, 0.0), (0.03, tall * 0.7), (0.014, tall * 0.88), (0.014, tall), (0.0, tall)], 7)
            block(m["button"], x - 0.02, x + 0.02, y - 0.028, y - 0.01, -0.364, -0.36)
    block(m["dark"], -0.38, 0.2, 0.2, 0.42, -0.326, -0.32)
    block(m["dark"], 0.28, 0.42, 0.45, 0.78, -0.33, -0.32)
    block(m["button"], 0.31, 0.39, 0.66, 0.72, -0.335, -0.33)
    m.write()

    # 海を見る猫。正面は -Z
    m = model("cat")
    cushion(m["white"], (0, 0.13, 0.03), (0.17, 0.27, 0.21), 0.85, 14, 9)
    cushion(m["patch"], (0.012, 0.17, 0.06), (0.165, 0.19, 0.18), 0.85, 12, 7)
    cushion(m["white"], (0, 0.305, -0.045), (0.125, 0.11, 0.115), 0.95, 12, 8)
    cushion(m["patch"], (0.022, 0.33, -0.03), (0.09, 0.075, 0.1), 0.95, 10, 6)
    cushion(m["white"], (0, 0.285, -0.1), (0.055, 0.04, 0.04), 0.95, 8, 5)
    for s in (-1, 1):
        ear = Mesh()
        lathe(ear, (0, 0, 0), [(0.028, 0.0), (0.0, 0.055)], 4, False)
        place(m["patch" if s > 0 else "white"], ear, (s * 0.038, 0.34, -0.035), (0, 45, s * -14))
        tube(m["white"], (s * 0.035, 0.0, -0.085), (s * 0.03, 0.17, -0.055), 0.021, 0.026, 7)
        cushion(m["white"], (s * 0.035, 0.012, -0.1), (0.045, 0.026, 0.06), 0.9, 8, 4)
        block(m["dark"], *sorted((s * 0.021, s * 0.034)), 0.305, 0.318, -0.107, -0.1)
    m.write()
    m = model("cat_tail")
    path_tube(m["patch"], [(0, 0, 0), (0.05, 0.004, 0.06), (0.13, 0.008, 0.08), (0.2, 0.02, 0.04), (0.23, 0.05, 0.0)], 0.017, 7, 0.013)
    m.write()


# ------------------------------ 空 ------------------------------

def linear(color):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in color)


STOPS = [(y, linear(c)) for y, c in ((-0.05, (0.98, 0.66, 0.42)), (0.03, (1.0, 0.68, 0.42)), (0.12, (0.97, 0.52, 0.42)), (0.24, (0.78, 0.42, 0.52)), (0.42, (0.47, 0.35, 0.58)), (0.7, (0.24, 0.26, 0.5)), (1.0, (0.15, 0.18, 0.4)))]


def sky_color(d):
    """日没の直前の空。横に伸びた雲が、下から照らされる"""
    x, y, z = d
    height = max(y, -0.05)
    for (y0, a), (y1, b) in zip(STOPS, STOPS[1:]):
        if height <= y1:
            t = (height - y0) / (y1 - y0)
            color = [p + (q - p) * t for p, q in zip(a, b)]
            break
    near = max(dot(d, SUN), 0.0)
    toward = 0.5 + 0.5 * (x * SUN[0] + z * SUN[2]) / max(math.hypot(x, z), 1e-6)
    color = [c * (0.55 + 0.5 * toward) for c in color]
    if y > 0.015:
        k = 1.0 / (y + 0.13)
        stretch = noise3(x * k * 0.55 + 4, 1.0, z * k * 1.6) * 0.62 + noise3(x * k * 1.5, 5.0, z * k * 4.2) * 0.28 + noise3(x * k * 4.0, 9.0, z * k * 9.0) * 0.1
        cover = smooth(0.5, 0.68, stretch) * smooth(0.015, 0.08, y) * (1.0 - 0.5 * smooth(0.5, 0.9, y))
        lit = linear((1.0, 0.62, 0.45)) if toward > 0.5 else linear((0.85, 0.5, 0.52))
        shade = linear((0.5, 0.33, 0.5))
        edge = smooth(0.5, 0.57, stretch) - smooth(0.6, 0.75, stretch)
        cloud = [s + (l * (0.6 + 0.7 * toward) - s) * edge for s, l in zip(shade, lit)]
        color = [c + (v - c) * cover * 0.85 for c, v in zip(color, cloud)]
    color = [c + g * near ** 10 * 0.3 + g * near ** 90 * 0.4 for c, g in zip(color, (1.0, 0.5, 0.2))]
    if near > math.cos(math.radians(2.3)):
        color = (1.0, 0.95, 0.72)
    return color


# ------------------------------ 配置 ------------------------------

VIEWS = (("Platform", (-8.2, DECK + 1.6, 0.3), (2, 58, 0)), ("Crossing", (16.1, 1.7, -7.0), (2, 11, 0)), ("Bench", (-3.35, DECK + 1.22, 0.42), (13, 90, 0)))


def build_scene():
    scene = begin_scene(VIEWS, {"dotResolution": 512, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.2, 0.09, 0.2, 0.5], "highlightStrength": 1.0, "gridStep": 0.5},
                        f"{FOLDER}/sky.dds", 1.15, (SUN_PITCH, SUN_YAW + 180, 0), (1.0, 0.58, 0.32), 3.1, 60.0, sun="Sun", effects="PixelArtChill", far=1200.0, moveSpeed=2.5, strafeSpeed=0.25)

    def put(name, model_name, paint, position=(0, 0, 0), turn=0.0, parent=None, more=None, cast_shadow=True, rotate=None, size=1.0):
        return scene.actor(name, position, rotate or (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    wood = image(texture("wood"), (0.4, 0.8), roughness=0.8, sideways=True)
    post, dark, metal, stone = surface((0.3, 0.2, 0.17), 0.8), surface((0.12, 0.1, 0.13), 0.6), surface((0.5, 0.48, 0.5), 0.35, metallic=0.5), surface((0.5, 0.46, 0.46))
    white, red, yellow = surface((0.86, 0.82, 0.77), 0.6), surface((0.68, 0.17, 0.13), 0.45), surface((0.85, 0.62, 0.14), 0.5)
    leaf_paint = surface((0.28, 0.42, 0.18), 0.8)

    land = scene.actor("Land")
    grass = image(texture("grass"), (1.4, 1.4))
    put("Ground", "land", {"grass": grass, "far_grass": image(texture("grass"), (5.0, 5.0)), "sand": image(texture("sand"), (2.4, 2.4), roughness=0.9), "ballast": image(texture("ballast"), (1.2, 1.2)), "path": surface((0.5, 0.42, 0.36)),
                           "road": surface((0.32, 0.29, 0.32), 0.8), "line": surface((0.8, 0.76, 0.7))}, parent=land)
    put("Rails", "rails", {"sleeper": surface((0.3, 0.21, 0.18)), "rail": surface((0.33, 0.2, 0.16), 0.6), "shine": surface((0.8, 0.75, 0.72), 0.2, metallic=0.9)}, parent=land)
    water = image(texture("waves"), (7.0, 7.0), color=(0.1, 0.16, 0.24), roughness=0.16, normalScale=0.7)
    water["textures"] = {"gNormalTexture": texture("waves")}
    put("Sea", "sea", {"water": water}, (0, SEA, 0), parent=land, cast_shadow=False, more={"UvScroll": script("UvScroll", tiling=[1 / 7.0, 1 / 7.0], speed=[0.012, -0.03])})
    foam = surface((0.95, 0.85, 0.8), 0.7, emissiveColor=[0.9, 0.6, 0.5], emissiveIntensity=0.25)
    put("Foam", "foam", {"foam": foam}, (0, SEA + 0.06, 0), parent=land, cast_shadow=False, more={"Bob": script("Bob", move=[0.0, 0.0, 0.55], period=6.5)})
    put("Foam Far", "foam_far", {"foam": foam}, (0, SEA + 0.05, 0), parent=land, cast_shadow=False, more={"Bob": script("Bob", move=[0.3, 0.0, 0.8], period=6.5, phase=0.3)})
    put("Wet Sand", "wet_sand", {"wet": surface((0.42, 0.31, 0.27), 0.18)}, parent=land, cast_shadow=False)
    haze = lambda color, gain: surface(color, 1.0, emissiveColor=[0.8, 0.42, 0.4], emissiveIntensity=gain)
    put("Capes", "cape", {"grass": image(texture("grass"), (6.0, 6.0), color=(0.8, 0.75, 0.8)), "rock": haze((0.34, 0.27, 0.3), 0.05)}, parent=land, cast_shadow=False)
    put("Far Cape", "far_cape", {"grass": haze((0.3, 0.2, 0.28), 0.2), "rock": haze((0.34, 0.22, 0.28), 0.24)}, parent=land, cast_shadow=False)
    put("Tunnel Hills", "tunnel_hills", {"grass": image(texture("grass"), (4.0, 4.0)), "rock": surface((0.4, 0.36, 0.3)), "stone": surface((0.5, 0.44, 0.44)), "dark": surface((0.05, 0.04, 0.07))}, parent=land, cast_shadow=False)
    put("Pines", "pines", {"bark": post, "leaf": surface((0.26, 0.36, 0.2)), "leaf_dark": surface((0.17, 0.27, 0.19))}, parent=land)
    put("Islands", "islands", {"far": {"color": [0, 0, 0, 1], "enableLighting": 0, "emissiveColor": [0.55, 0.36, 0.5], "emissiveIntensity": 0.85, "roughness": 1.0}}, parent=land, cast_shadow=False)
    lighthouse = put("Lighthouse", "lighthouse", {"white": white, "red": red, "glow": glow((1.0, 0.85, 0.5), 3.0), "dark": dark}, (-52, SEA + 11.4, 72), 150, parent=land, cast_shadow=False)
    put("Hill Houses", "hill_houses", {"wall": surface((0.72, 0.62, 0.54)), "roof": surface((0.42, 0.24, 0.24), 0.8), "window": glow((1.0, 0.7, 0.35), 1.2), "dark": dark}, parent=land)
    put("Hill Trees", "trees", {"bark": post, "leaf": surface((0.27, 0.38, 0.2)), "leaf_dark": surface((0.2, 0.3, 0.2))}, parent=land)

    station = scene.actor("Station")
    put("Platform", "platform", {"deck": image(texture("deck"), (1.6, 1.6), roughness=0.75), "tactile": image(texture("tactile"), (0.3, 0.3), roughness=0.7), "line": white, "side": stone, "seam": surface((0.36, 0.32, 0.33))}, parent=station)
    put("Platform Fence", "platform_fence", {"wood": surface((0.72, 0.66, 0.6))}, parent=station)
    put("Shelter", "shelter", {"wood": image(texture("planks"), (1.1, 1.5)), "roof": surface((0.42, 0.28, 0.27), 0.6), "post": post, "stone": stone}, parent=station)
    put("Station House", "station_house", {"wall": image(texture("planks"), (1.2, 1.6), color=(0.95, 0.88, 0.8)), "stone": stone, "tile": surface((0.27, 0.3, 0.38), 0.55), "trim": surface((0.86, 0.8, 0.7), 0.7), "window": surface((0.3, 0.2, 0.16), 0.3, emissiveColor=[1.0, 0.55, 0.22], emissiveIntensity=0.36), "dark": surface((0.36, 0.23, 0.17))}, parent=station)
    shade = surface((0.2, 0.36, 0.34), 0.4)
    for i, x in enumerate((-4.5, -1.5, 1.5, 7.0), 1):
        lamp = put(f"Lamp {i}", "shelter_lamp", {"dark": dark, "shade": shade, "glow": glow((1.0, 0.7, 0.36), 2.6)}, (x, DECK + 2.75, -0.05), parent=station, cast_shadow=False, more={"Sway": script("Sway", angle=0.05, period=3.4, phase=0.21 * i)})
        scene.actor("Light", (0, -0.6, 0), parent=lamp, components={"LightComponent": light("Point", LAMP, 1.1, 3.6, 1.4)})
    bench = {"wood": wood, "iron": surface((0.2, 0.26, 0.26), 0.45)}
    first = put("Bench 1", "bench", bench, (-1.7, DECK, -0.92), parent=station)
    put("Bench 2", "bench", bench, (1.25, DECK, -0.92), parent=station)
    put("Straw Hat", "straw_hat", {"straw": surface((0.85, 0.68, 0.4)), "ribbon": surface((0.66, 0.2, 0.18))}, (-0.42, 0.457, 0.2), 0, first)
    put("Tote Bag", "tote_bag", {"cloth": surface((0.82, 0.74, 0.62)), "print": surface((0.24, 0.42, 0.5))}, (0.02, 0.455, 0.12), 12, first)
    put("Soda", "soda", {"glass": surface((0.4, 0.68, 0.7), 0.12), "label": white}, (0.38, 0.455, 0.3), 0, first)
    put("Paperback", "paperback", {"cover": surface((0.25, 0.4, 0.42)), "page": surface((0.9, 0.84, 0.72)), "mark": red}, (0.62, 0.455, 0.2), 28, first)
    put("Name Sign", "name_sign", {"post": post, "board": image(texture("name_sign"), (1.8, 0.84), (0, 1.47))}, (-4.6, DECK, -0.98), 0, station)
    put("Name Sign 2", "name_sign", {"post": post, "board": image(texture("name_sign"), (1.8, 0.84), (0, 1.47))}, (10.4, DECK, -0.98), 0, station)
    # 画像は面の右が +u。+Z を向く面では、右は -X になる
    put("Notice Board", "notice", {"post": post, "cork": surface((0.6, 0.45, 0.3)), "timetable": image(texture("timetable"), (0.5, 0.68), (0.27, 0.46)), "poster": image(texture("poster"), (0.44, 0.62), (-0.28, 0.47))}, (6.7, DECK + 0.95, -1.36), 0, station)
    put("Clock", "clock", {"dark": dark, "face": image(texture("clock"), (0.38, 0.38), (0, -0.36))}, (2.6, DECK + 2.83, -0.1), 90, station, cast_shadow=False)
    put("Postbox", "postbox", {"red": red, "dark": dark, "white": white}, (4.05, DECK, -1.12), 0, station)
    flowers = {"wood": post, "soil": surface((0.2, 0.14, 0.12)), "leaf": leaf_paint, "flower": surface((0.86, 0.36, 0.42)), "flower_b": surface((0.93, 0.8, 0.72)), "center": yellow}
    for i, x in enumerate((-7.6, 3.2, 8.9), 1):
        put(f"Planter {i}", "planter", flowers | ({"flower": surface((0.45, 0.38, 0.72))} if i == 2 else {}), (x, DECK, -1.17), 0, station)

    # 電車は、画面の外から外まで走って、しばらく来ない
    crossing = scene.actor("Crossing")
    alarm = scene.actor("Alarm", parent=crossing)
    paint = {"yellow": yellow, "black": surface((0.09, 0.08, 0.1), 0.5), "gray": surface((0.55, 0.52, 0.52), 0.5), "stone": stone}
    for i, (x, z, turn) in enumerate(((ROAD[0] - 0.45, 0.6, 0), (ROAD[1] + 0.45, 5.2, 180)), 1):
        put(f"Signal {i}", "crossing", paint, (x, 0, z), turn, crossing)
        lamps = scene.actor(f"Lamps {i}", (x, 2.02, z), (0, turn, 0), parent=alarm)
        for k, dx in enumerate((-0.3, 0.3)):
            holder = scene.actor(f"Lamp {'LR'[k]}", (dx, 0, -0.1), parent=lamps, components={"Flicker": script("Flicker", interval=1.0, blinks=1, blinkSeconds=1.0, phase=0.5 * k)})
            put("Red", "crossing_lamp", {"glow": glow((1.0, 0.1, 0.05), 4.0)}, parent=holder, cast_shadow=False, more={"LightComponent": light("Point", (1.0, 0.15, 0.08), 1.6, 3.5)})
    train = put("Train", "train", {"cream": surface((0.86, 0.76, 0.6), 0.45), "red": surface((0.7, 0.2, 0.13), 0.4), "roof": surface((0.42, 0.4, 0.44), 0.7), "gray": surface((0.56, 0.53, 0.53), 0.5), "trim": surface((0.62, 0.58, 0.54), 0.4), "window": glow((1.0, 0.76, 0.44), 1.15),
                                   "glass": surface((0.14, 0.15, 0.22), 0.1), "dark": dark, "sign": glow((1.0, 0.85, 0.6), 1.2), "lamp": glow((1.0, 0.9, 0.65), 4.0), "tail": glow((1.0, 0.12, 0.06), 2.5)},
                (-105, 0, TRACK), more={"Shuttle": script("Shuttle", distance=[210.0, 0.0, 0.0], travel=17.0, wait=23.0, phase=0.925, signal={"actor": alarm})})
    scene.actor("Inside Light", (0, 2.4, -1.9), parent=train, components={"LightComponent": light("Point", LAMP, 2.0, 5.0)})

    outside = scene.actor("Outside")
    put("Guard Fence", "guard_fence", {"post": surface((0.74, 0.68, 0.62))}, parent=outside)
    put("Wires", "wires", {"wire": surface((0.08, 0.06, 0.09))}, parent=outside, cast_shadow=False)
    for i, x in enumerate((-58, -36, -14.5, 12.0, 36, 60), 1):
        put(f"Utility Pole {i}", "utility_pole", {"pole": surface((0.4, 0.32, 0.3)), "dark": dark, "insulator": white}, (x, 0, -5.2), 0, outside)
    put("Bicycle", "bicycle", {"tire": surface((0.13, 0.12, 0.14)), "metal": metal, "frame": surface((0.2, 0.46, 0.46), 0.35), "seat": surface((0.36, 0.22, 0.15), 0.6), "basket": surface((0.6, 0.42, 0.26)), "leaf": leaf_paint, "flower": surface((0.92, 0.7, 0.25)), "flower_b": surface((0.9, 0.86, 0.8))},
        (15.35, 0.0, -2.6), 0, outside, rotate=(0, -72, 0))
    sunflower = {"stem": surface((0.33, 0.44, 0.18)), "leaf": surface((0.27, 0.42, 0.17)), "seed": surface((0.26, 0.15, 0.1)), "petal": surface((0.97, 0.7, 0.13), 0.7)}
    rng = random.Random(33)
    flowers = scene.actor("Sunflowers", parent=outside)
    spots = [(20.4 + 0.62 * (i % 4) + rng.uniform(-0.18, 0.18), -4.6 + 0.72 * (i // 4) + rng.uniform(-0.18, 0.18)) for i in range(16)] + [(-8.6, -2.1), (-9.4, -2.3), (-10.4, -2.0), (-11.1, -2.4), (9.6, -2.2), (10.5, -2.4), (11.4, -2.1)]
    for i, (x, z) in enumerate(spots, 1):
        put(f"Sunflower {i}", f"sunflower_{i % 3}", sunflower, (x, 0, z), rng.uniform(-25, 40), flowers, {"Sway": script("Sway", angle=0.035, period=3.6, phase=round(x * 0.07 % 1, 2))} if i <= 8 else None, size=rng.uniform(0.85, 1.12))
    blades = {"blade": surface((0.32, 0.42, 0.2)), "blade_light": surface((0.5, 0.52, 0.27)), "plume": surface((0.88, 0.72, 0.56))}
    put("Slope Grass", "slope_grass", blades, parent=outside, cast_shadow=False)
    tufts = scene.actor("Grass Tufts", parent=outside)
    for i, (x, z) in enumerate(((-7.2, 5.4), (-4.1, 5.5), (-0.6, 5.35), (2.9, 5.5), (6.6, 5.4), (9.8, 5.5), (13.4, 5.4), (15.5, 5.6), (20.2, 5.7), (21.6, 5.4), (12.6, -2.6), (11.8, -4.3), (13.2, -4.5), (20.1, 0.2), (15.8, 0.15)), 1):
        put(f"Tuft {i}", f"grass_{i % 2}", blades, (x, ground(x, z) - 0.03, z), i * 77, tufts, {"Sway": script("Sway", angle=0.06, period=2.7, phase=round(x * 0.09 % 1, 2))}, size=1.15)

    gull = {"white": surface((0.92, 0.86, 0.82)), "gray": surface((0.5, 0.48, 0.55)), "beak": surface((0.92, 0.6, 0.18)), "tip": dark, "dark": dark}
    put("Gull On Fence", "gull_sitting", gull, (17.0 - 2.5, 0.85, 5.0), -25, outside)
    for i, (x, y, z, radius, speed) in enumerate(((9.0, 7.0, 21.0, 5.0, 0.42), (15.0, 9.5, 30.0, 7.0, -0.33), (-4.0, 8.5, 34.0, 8.0, 0.28)), 1):
        circle = scene.actor(f"Gull Circle {i}", (x, y, z), parent=outside, components={"Spinner": script("Spinner", speed=speed)})
        for k in range(2):
            a = math.pi * k + i
            bird = put(f"Gull {k + 1}", "gull", gull, (math.cos(a) * radius, 0.8 * k, math.sin(a) * radius), -math.degrees(a) + (-90 if speed > 0 else 90) + 180, circle, cast_shadow=False, size=1.5, more={"Bob": script("Bob", move=[0.0, 0.35, 0.0], period=5.0, phase=0.4 * k)})
            for side in (1, -1):
                wing = scene.actor(f"Wing {'LR'[side < 0]}", (0, 0.03, 0.04 * side), (0, 0 if side > 0 else 180, 0), parent=bird)
                put("Feathers", "gull_wing", gull, parent=wing, cast_shadow=False, more={"Bob": script("Bob", turn=[0.42, 0.0, 0.0], period=0.9, phase=0.3 * k + 0.17 * i)})
    put("Sail Boat", "sail_boat", {"hull": white, "mast": post, "sail": surface((0.96, 0.84, 0.72), emissiveColor=[0.9, 0.5, 0.35], emissiveIntensity=0.25)}, (88, SEA + 0.2, 120), 20, outside, cast_shadow=False, more={"Bob": script("Bob", move=[0.0, 0.12, 0.0], turn=[0.0, 0.0, 0.03], period=5.5)})
    puff = lambda color, gain: surface(color, 1.0, emissiveColor=list(color), emissiveIntensity=gain)
    cloud = {"low": puff((0.62, 0.4, 0.52), 0.42), "middle": puff((0.86, 0.5, 0.5), 0.5), "top": puff((1.0, 0.66, 0.52), 0.6)}
    for i, (x, y, z, size, wait) in enumerate(((-330, 14, 640, 9.0, 0.0), (120, 10, 760, 7.0, 0.35), (520, 18, 420, 9.5, 0.6), (-420, 40, 330, 5.0, 0.8)), 1):
        put(f"Cloud {i}", f"cloud_{i % 3}", cloud, (x, y, z), 0, outside, cast_shadow=False, size=size, more={"Bob": script("Bob", move=[45.0, 0.0, 0.0], period=600.0, phase=wait)})
    cans = {f"can_{n}": surface(c, 0.4, emissiveColor=list(c), emissiveIntensity=0.5) for n, c in (("red", (0.8, 0.18, 0.15)), ("blue", (0.16, 0.36, 0.72)), ("green", (0.24, 0.56, 0.3)), ("white", (0.85, 0.85, 0.82)), ("yellow", (0.9, 0.66, 0.16)))}
    vending = put("Vending Machine", "vending_machine", cans | {"body": surface((0.72, 0.2, 0.17), 0.4), "dark": dark, "panel": glow((0.85, 0.95, 1.0), 1.5), "sign": glow((1.0, 0.95, 0.85), 1.6), "button": glow((0.4, 0.9, 1.0), 1.2)}, (14.05, 0, -2.0), 8, outside)
    scene.actor("Light", (0, 1.25, -0.85), parent=vending, components={"LightComponent": light("Point", (0.8, 0.92, 1.0), 1.3, 3.2)})
    fur = {"white": surface((0.9, 0.85, 0.78)), "patch": surface((0.8, 0.43, 0.17)), "dark": dark}
    cat = put("Cat", "cat", fur, (-4.15, DECK, 0.52), 196, outside)
    put("Tail", "cat_tail", fur, (0, 0.02, 0.12), parent=cat, more={"Sway": script("Sway", angle=0.1, period=2.8)})
    scene.write("PixelArtStation")
    return len(scene.actors)


if __name__ == "__main__":
    build_textures()
    build_land()
    build_station()
    build_train()
    build_outside()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", sky_color)
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
