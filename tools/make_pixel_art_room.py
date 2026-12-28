"""PixelArtRoom シーン（雨の夜の部屋）のモデル・画像・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_room.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
"""
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, Mesh, add, noise3, smoke_alpha, tube, write_json, write_particle_texture
from pixel_art_scene import (Canvas, Model, begin_scene, blade_plant, block, broad_plant, cushion, glow, image, lathe, light, particles, path_tube, place, planks, pot,
                             script, sheet, surface, vine, write_particles, write_sky)

FOLDER = "PixelArtRoom"
LEFT, RIGHT, NEAR, FAR, CEILING = -2.1, 2.1, -1.8, 1.8, 2.5
WINDOW = (-0.95, 1.25, 0.95, 2.18)              # 左・右・下・上
DESK = (-1.05, 0.95, 1.16, 1.76, 0.74)          # 左・右・手前・奥・高さ
WARM, NEON = (1.0, 0.6, 0.27), (1.0, 0.2, 0.55)


def model(name, *mapped):
    return Model(FOLDER, name, mapped)


def texture(name):
    return f"{FOLDER}/{name}.png"


# ------------------------------ 画像 ------------------------------

def build_textures():
    write = lambda canvas, name: canvas.write(f"{FOLDER}/{name}")
    write(planks(96, 128, 8, ((0.4, 0.28, 0.19), (0.36, 0.25, 0.17), (0.44, 0.31, 0.21)), 3), "floor")
    write(planks(64, 128, 2, ((0.5, 0.35, 0.22), (0.47, 0.33, 0.21)), 8, (0.8, 0.0)), "wood")

    wall = Canvas(48, 48, (0.42, 0.5, 0.45))
    for x in range(0, 48, 12):
        wall.rect(x, 0, 1, 48, (0.37, 0.45, 0.41))
    for i, (x, y) in enumerate(((6, 8), (18, 32), (30, 8), (42, 32))):
        wall.stamp(x - 2, y - 3, (".#.#.", "##.##", "..#..", ".##..", "..##.", "..#.."), (0.33, 0.43, 0.39))
    write(wall, "wall")

    # 織り模様のラグ
    rug, red, cream, navy, gold = Canvas(136, 96, (0.42, 0.14, 0.13)), (0.42, 0.14, 0.13), (0.72, 0.6, 0.44), (0.15, 0.17, 0.3), (0.66, 0.42, 0.18)
    for inset, color in ((2, cream), (3, navy), (10, gold), (11, red)):
        rug.rect(inset, inset, 136 - inset * 2, 96 - inset * 2, color)
    for x in range(8, 130, 8):
        for y in (5, 88):
            rug.stamp(x - 2, y, (".#.", "###", ".#."), cream)
    for y in range(14, 84, 8):
        for x in (4, 129):
            rug.stamp(x, y, (".#.", "###", ".#."), cream)
    for y in range(96):
        for x in range(136):
            d = abs(x - 67.5) / 1.35 + abs(y - 47.5)
            for low, high, color in ((0, 5, gold), (8, 13, navy), (13, 15, cream), (21, 23, gold), (27, 34, navy), (34, 36, cream)):
                if low <= d < high:
                    rug.dot(x, y, color)
    for x, y in ((24, 24), (111, 24), (24, 71), (111, 71)):
        rug.disc(x, y, 8, navy)
        rug.disc(x, y, 5, gold)
        rug.disc(x, y, 2, cream)
    rug.shade(lambda x, y: 1.0 - 0.14 * ((x + y) % 2) + 0.12 * (noise3(x * 0.13, y * 0.13, 1.0) - 0.5))
    write(rug, "rug")

    blanket = Canvas(48, 48, (0.2, 0.3, 0.32))
    for a, w, color in ((4, 10, (0.13, 0.21, 0.25)), (20, 3, (0.7, 0.6, 0.45)), (30, 10, (0.46, 0.2, 0.16))):
        for y in range(48):
            for x in range(48):
                for v in (x, y):
                    if a <= v < a + w:
                        old = blanket.pixels[y * 48 + x]
                        blanket.dot(x, y, tuple((p + q) / 2 for p, q in zip(old, color)))
    blanket.shade(lambda x, y: 0.92 + 0.12 * ((x + y) % 3 == 0))
    write(blanket, "blanket")

    fur = Canvas(16, 16, (0.8, 0.48, 0.22))
    for x, w in ((2, 3), (8, 2), (12, 3)):
        fur.rect(x, 0, w, 11, (0.58, 0.29, 0.12))
    write(fur, "fur")

    sky = Canvas(48, 68, (0.92, 0.86, 0.74))
    sky.rect(4, 4, 40, 46, (0.95, 0.62, 0.42))
    for y, c in ((4, (0.24, 0.27, 0.45)), (14, (0.5, 0.36, 0.52)), (22, (0.82, 0.46, 0.46))):
        sky.rect(4, y, 40, 10, c)
    sky.disc(24, 29, 9, (1.0, 0.9, 0.65))
    for x in range(4, 44):
        far, near = 36 - round(5 * abs(math.sin(x * 0.21))), 42 - round(4 * abs(math.sin(x * 0.13 + 1)))
        sky.rect(x, far, 1, 50 - far, (0.4, 0.27, 0.42))
        sky.rect(x, near, 1, 50 - near, (0.17, 0.18, 0.31))
    sky.rect(8, 55, 32, 3, (0.2, 0.2, 0.3))
    sky.rect(14, 60, 20, 2, (0.6, 0.4, 0.35))
    write(sky, "poster_sunset")

    tape = Canvas(48, 60, (0.15, 0.25, 0.28))
    tape.rect(6, 14, 36, 24, (0.88, 0.8, 0.66))
    tape.rect(9, 17, 30, 13, (0.85, 0.38, 0.26))
    tape.rect(9, 20, 30, 2, (0.95, 0.72, 0.35))
    tape.rect(14, 23, 20, 6, (0.15, 0.17, 0.22))
    for x in (18, 30):
        tape.disc(x, 26, 2.6, (0.9, 0.87, 0.78))
        tape.dot(x, 26, (0.15, 0.17, 0.22))
    tape.rect(13, 33, 22, 5, (0.55, 0.5, 0.42))
    tape.stamp(9, 43, ("#...###...###.###", "#...#.#...#....#.", "#...#.#...##...#.", "#...#.#...#....#.", "###.###...#...###"), (0.95, 0.72, 0.35))
    tape.rect(9, 52, 30, 1, (0.85, 0.38, 0.26))
    write(tape, "poster_tape")

    wave = Canvas(40, 56, (0.87, 0.83, 0.74))
    wave.disc(28, 15, 7, (0.82, 0.3, 0.22))
    for k in range(6):
        for x in range(40):
            y = 28 + k * 5 + round(2.4 * math.sin(x * 0.35 + k * 1.4))
            wave.rect(x, y, 1, 56 - y, ((0.2, 0.35, 0.48), (0.75, 0.8, 0.78))[k % 2])
    write(wave, "poster_wave")

    screen = Canvas(64, 40, (0.08, 0.09, 0.16))
    screen.rect(0, 0, 64, 4, (0.2, 0.18, 0.32))
    for x, c in ((2, (0.95, 0.4, 0.4)), (5, (0.95, 0.75, 0.3)), (8, (0.4, 0.85, 0.5))):
        screen.rect(x, 1, 2, 2, c)
    for k, color in enumerate(((0.95, 0.5, 0.6), (0.95, 0.75, 0.4), (0.4, 0.8, 0.85), (0.6, 0.55, 0.95))):
        y = 7 + k * 6
        screen.rect(1, y, 9, 5, tuple(c * 0.5 for c in color))
        for start, length in (((12, 14), (30, 20)), ((12, 26), (44, 12)), ((18, 9), (30, 9), (46, 14)), ((12, 48),))[k]:
            screen.rect(start, y, length, 5, tuple(c * 0.4 for c in color))
            for x in range(start, start + length):
                h = 1 + round(1.6 * abs(math.sin(x * (0.7 + k * 0.23))))
                screen.rect(x, y + 2 - h // 2, 1, h, color)
    screen.rect(33, 5, 1, 27, (1.0, 1.0, 1.0))
    screen.rect(0, 33, 64, 7, (0.13, 0.13, 0.22))
    screen.stamp(28, 34, ("#..", "##.", "###", "##.", "#.."), (0.9, 0.9, 0.95))
    write(screen, "screen")

    keys = Canvas(34, 16, (0.1, 0.1, 0.13))
    for y in range(4):
        for x in range(11):
            keys.rect(1 + x * 3, 1 + y * 3, 2, 2, (0.26, 0.26, 0.32))
    keys.rect(9, 13, 15, 2, (0.26, 0.26, 0.32))
    write(keys, "keys")

    page = Canvas(32, 24, (0.9, 0.85, 0.74))
    page.rect(15, 0, 2, 24, (0.66, 0.6, 0.52))
    rng = random.Random(4)
    for side in (2, 18):
        for y in range(3, 21, 3):
            x = side
            while x < side + 11:
                w = rng.randint(1, 4)
                page.rect(x, y, min(w, side + 12 - x), 1, (0.3, 0.32, 0.45))
                x += w + 1
    page.rect(19, 11, 10, 9, (0.9, 0.85, 0.74))
    page.stamp(20, 11, ("..#...#..", "..##.##..", ".#######.", ".#.#.#.#.", ".#######.", "..#####..", "...###..."), (0.42, 0.3, 0.36))
    write(page, "page")

    record = Canvas(48, 48, (0.07, 0.07, 0.09))
    for r in range(8, 24):
        record.disc(24, 24, r + 1, (0.13, 0.13, 0.16) if r % 3 == 0 else (0.075, 0.075, 0.095), r)
    for i in range(60):
        a = 0.6 + i * 0.006
        for s in (0.0, math.pi):
            record.line(round(24 + 9 * math.cos(a + s)), round(24 + 9 * math.sin(a + s)), round(24 + 22 * math.cos(a + s)), round(24 + 22 * math.sin(a + s)), (0.2, 0.2, 0.26))
    record.disc(24, 24, 8, (0.85, 0.42, 0.22))
    record.disc(24, 24, 6.5, (0.93, 0.8, 0.6), 5)
    record.rect(19, 21, 10, 1, (0.3, 0.12, 0.1))
    record.disc(24, 24, 1.2, (0.05, 0.05, 0.05))
    write(record, "record")

    moon = Canvas(32, 32, (0.13, 0.15, 0.3))
    moon.disc(16, 13, 8, (0.95, 0.85, 0.62))
    moon.disc(19, 11, 7, (0.13, 0.15, 0.3))
    for x in range(32):
        y = 25 + round(1.5 * math.sin(x * 0.5))
        moon.rect(x, y, 1, 32 - y, (0.3, 0.36, 0.5))
    for x, y in ((4, 5), (25, 20), (27, 6), (8, 20)):
        moon.dot(x, y, (1.0, 0.95, 0.8))
    write(moon, "sleeve_moon")

    city = Canvas(32, 32, (0.88, 0.45, 0.42))
    city.disc(16, 16, 9, (0.98, 0.78, 0.45))
    for x, h in ((0, 12), (5, 18), (10, 9), (15, 15), (20, 21), (25, 11), (29, 16)):
        city.rect(x, 32 - h, 5, h, (0.24, 0.15, 0.3))
        for y in range(34 - h, 31, 3):
            city.dot(x + 1, y, (0.98, 0.78, 0.45))
            city.dot(x + 3, y + 1, (0.7, 0.35, 0.4))
    write(city, "sleeve_city")

    leaves = Canvas(32, 32, (0.85, 0.78, 0.62))
    for x, y, s in ((8, 9, 1), (22, 8, -1), (15, 18, 1), (6, 25, -1), (26, 24, 1)):
        for k in range(-5, 6):
            w = round(2.6 * math.cos(k * 0.28))
            leaves.rect(x + s * k // 2 - w, y + k, 2 * w + 1, 1, (0.25, 0.42, 0.33))
            leaves.dot(x + s * k // 2, y + k, (0.6, 0.7, 0.5))
    write(leaves, "sleeve_leaf")

    # 街のビルの窓。1 画素が 0.25 m
    rng, windows = random.Random(12), Canvas(64, 96, (0.17, 0.14, 0.27))
    for y in range(0, 96, 6):
        row = rng.choice((0.25, 0.4, 0.55))
        for x in range(0, 64, 5):
            if rng.random() < row:
                color = rng.choice(((1.0, 0.7, 0.36), (1.0, 0.78, 0.5), (0.95, 0.55, 0.25), (0.6, 0.78, 1.0)))
                gain = rng.uniform(0.35, 1.0)
                windows.rect(x + 1, y + 2, 3, 3, tuple(c * gain for c in color))
                if rng.random() < 0.4:
                    windows.rect(x + 1, y + 2, 1, 3, tuple(c * gain * 0.4 for c in color))
    write(windows, "windows")

    # ガラスの水滴。止まっている粒と、流れる筋
    rng, drops = random.Random(6), Canvas(96, 96, (0.75, 0.85, 1.0, 0.0))
    for _ in range(230):
        x, y = rng.randrange(96), rng.randrange(96)
        drops.dot(x, y, (0.8, 0.88, 1.0, rng.uniform(0.25, 0.6)))
        if rng.random() < 0.35:
            drops.dot(x, (y + 1) % 96, (0.55, 0.65, 0.85, 0.5))
    write(drops, "drops")
    rng, streaks = random.Random(9), Canvas(96, 96, (0.75, 0.85, 1.0, 0.0))
    for _ in range(15):
        x, y, length = rng.randrange(96), rng.randrange(96), rng.randint(12, 40)
        for k in range(length):
            x = (x + (rng.random() < 0.08) - (rng.random() < 0.08)) % 96
            streaks.dot(x, (y + k) % 96, (0.7, 0.8, 1.0, 0.08 + 0.3 * k / length))
        for i, j in ((0, 0), (0, 1), (1, 0), (1, 1), (0, 2)):
            streaks.dot((x + i) % 96, (y + length + j) % 96, (0.85, 0.92, 1.0, 0.75))
    write(streaks, "streaks")


# ------------------------------ 部屋 ------------------------------

def build_shell():
    m = model("shell", "floor", "wall")
    t = 0.18
    x0, x1, y0, y1 = WINDOW
    block(m["floor"], LEFT - t, RIGHT + t, -t, 0.0, NEAR - t, FAR + t)
    block(m["ceiling"], LEFT - t, RIGHT + t, CEILING, CEILING + t, NEAR - t, FAR + t)
    block(m["wall"], LEFT - t, LEFT, 0.0, CEILING, NEAR - t, FAR + t)
    block(m["wall"], RIGHT, RIGHT + t, 0.0, CEILING, NEAR - t, FAR + t)
    block(m["wall"], LEFT, RIGHT, 0.0, CEILING, NEAR - t, NEAR)
    for a, b, c, d in ((LEFT, x0, 0.0, CEILING), (x1, RIGHT, 0.0, CEILING), (x0, x1, 0.0, y0), (x0, x1, y1, CEILING)):
        block(m["wall"], a, b, c, d, FAR, FAR + t)
    # 巾木と廻り縁
    for y, h, d in ((0.0, 0.1, 0.025), (CEILING - 0.07, 0.07, 0.04)):
        block(m["trim"], LEFT, LEFT + d, y, y + h, NEAR, FAR)
        block(m["trim"], RIGHT - d, RIGHT, y, y + h, NEAR, FAR)
        block(m["trim"], LEFT, RIGHT, y, y + h, FAR - d, FAR)
        block(m["trim"], LEFT, RIGHT, y, y + h, NEAR, NEAR + d)
    # 窓枠と桟
    f = 0.07
    for a, b, c, d in ((x0 - f, x1 + f, y1, y1 + f), (x0 - f, x0, y0, y1), (x1, x1 + f, y0, y1)):
        block(m["frame"], a, b, c, d, FAR - 0.04, FAR + 0.1)
    block(m["frame"], x0 - f - 0.05, x1 + f + 0.05, y0 - 0.05, y0, FAR - 0.13, FAR + 0.14)
    for x in (x0 + 0.02, (x0 + x1) / 2, x1 - 0.02):
        block(m["frame"], x - 0.025, x + 0.025, y0, y1, FAR + 0.02, FAR + 0.09)
    for y in (y0 + 0.02, y0 + 0.86, y1 - 0.02):
        block(m["frame"], x0, x1, y - 0.02, y + 0.02, FAR + 0.03, FAR + 0.08)
    # 入口の扉
    block(m["trim"], 0.55, 1.55, 0.0, 2.1, NEAR, NEAR + 0.05)
    block(m["door"], 0.62, 1.48, 0.0, 2.03, NEAR, NEAR + 0.07)
    for y in (0.2, 1.1):
        block(m["frame"], 0.74, 1.36, y, y + 0.72, NEAR + 0.07, NEAR + 0.08)
    lathe(m["brass"], (0.72, 1.0, NEAR + 0.1), [(0.0, -0.03), (0.03, -0.02), (0.03, 0.02), (0.0, 0.03)], 8)
    m.write()

    for name, z in (("glass", FAR + 0.06), ("glass_run", FAR + 0.05)):
        m = model(name, "glass")
        m["glass"].flat((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z))
        m.write()

    # 束ねたカーテンと、レール
    m = model("curtain")
    for side, a, b in ((-1, x0 - 0.42, x0 + 0.1), (1, x1 - 0.1, x1 + 0.42)):
        def point(u, v, a=a, b=b, side=side):
            tie = math.exp(-((v - 0.42) / 0.16) ** 2)
            middle = (a + side * -0.02 + 0.09 if side < 0 else b - 0.09)
            x = a + (b - a) * u
            x += (middle - x) * tie * 0.62
            return (x, 0.62 + 1.72 * v, FAR - 0.1 + 0.03 * math.sin(u * 30) * (1 - 0.4 * tie))
        sheet(m["cloth"], lambda u, v: point(1 - u, v), 30, 14, True)
        block(m["tie"], (a if side < 0 else b - 0.21), (a + 0.21 if side < 0 else b), 1.32, 1.37, FAR - 0.15, FAR - 0.05)
    tube(m["rail"], (x0 - 0.5, 2.36, FAR - 0.1), (x1 + 0.5, 2.36, FAR - 0.1), 0.014, 0.014, 6)
    for x in (x0 - 0.52, x1 + 0.52):
        lathe(m["rail"], (x, 2.36, FAR - 0.1), [(0.0, -0.035), (0.03, 0.0), (0.0, 0.035)], 8)
    m.write()


def build_city():
    rng = random.Random(21)
    m = model("city", "tower", "tower_far")
    for i in range(34):
        far = i >= 14
        z = rng.uniform(42, 70) if far else rng.uniform(15, 36)
        x, w, top = rng.uniform(-1.1, 1.1) * z, rng.uniform(5, 11), rng.uniform(1, 13) if far else rng.uniform(-6, 4.5)
        part = m["tower_far" if far else "tower"]
        block(part, x - w / 2, x + w / 2, -34.0, top, z, z + 6)
        if not far:
            block(m["roof"], x - w / 2 - 0.15, x + w / 2 + 0.15, top, top + 0.35, z - 0.15, z + 6)
            block(m["roof"], x - 0.8, x + 0.6, top + 0.35, top + 1.6, z + 1.2, z + 2.8)
            if i % 3 == 0:
                tube(m["roof"], (x + 1.2, top, z + 1), (x + 1.2, top + 3.2, z + 1), 0.06, 0.03, 4)
                block(m["beacon"], x + 1.1, x + 1.3, top + 3.2, top + 3.4, z + 0.9, z + 1.1)
    m.write()
    # 向かいのビルの看板。点滅する物は別のモデル
    m = model("signs")
    for part, x, y, z, w, h in (("pink", 4.4, 0.6, 14.0, 0.8, 3.2), ("cyan", -3.4, 1.2, 14.5, 0.7, 2.4), ("amber", 9.5, 2.4, 21.0, 3.4, 0.9)):
        block(m["board"], x - w / 2 - 0.15, x + w / 2 + 0.15, y - h / 2 - 0.15, y + h / 2 + 0.15, z, z + 0.3)
        for k in range(4):
            if h > w:
                block(m[part], x - w * 0.36, x + w * 0.36, y + h * (0.27 - k * 0.24), y + h * (0.42 - k * 0.24), z - 0.05, z)
            else:
                block(m[part], x + w * (k * 0.24 - 0.44), x + w * (k * 0.24 - 0.28), y - h * 0.3, y + h * 0.3, z - 0.05, z)
    m.write()
    m = model("twinkle")
    for _ in range(9):
        z = rng.uniform(40.5, 41.5)
        x, y = rng.uniform(-22, 26), rng.uniform(-3, 5)
        block(m["glow"], x, x + 0.8, y, y + 0.8, z, z + 0.1)
    m.write()


# ------------------------------ 家具 ------------------------------

def build_desk():
    x0, x1, z0, z1, top = DESK
    m = model("desk", "wood")
    block(m["wood"], x0, x1, top - 0.04, top, z0, z1)
    for x in (x0 + 0.05, x1 - 0.1):
        for z in (z0 + 0.04, z1 - 0.09):
            block(m["leg"], x, x + 0.05, 0.0, top - 0.04, z, z + 0.05)
    block(m["leg"], x0 + 0.05, x1 - 0.05, top - 0.12, top - 0.04, z1 - 0.08, z1 - 0.05)
    block(m["wood"], x1 - 0.47, x1 - 0.04, 0.2, top - 0.04, z0 + 0.03, z1 - 0.04)
    for k in range(3):
        y = 0.215 + k * 0.16
        block(m["drawer"], x1 - 0.455, x1 - 0.055, y, y + 0.145, z0 + 0.015, z0 + 0.03)
        block(m["brass"], x1 - 0.3, x1 - 0.21, y + 0.07, y + 0.085, z0, z0 + 0.015)
    m.write()

    m = model("laptop", "screen", "keys")
    block(m["body"], -0.17, 0.17, 0.0, 0.016, -0.12, 0.12)
    m["keys"].flat((0.15, 0.0165, 0.09), (0.15, 0.0165, -0.045), (-0.15, 0.0165, -0.045), (-0.15, 0.0165, 0.09))
    block(m["pad"], -0.045, 0.045, 0.016, 0.0175, -0.11, -0.055)
    lid, face = Mesh(), Mesh()
    block(lid, -0.17, 0.17, 0.0, 0.225, 0.0, 0.01)
    face.flat((0.16, 0.012, -0.001), (-0.16, 0.012, -0.001), (-0.16, 0.212, -0.001), (0.16, 0.212, -0.001))
    place(m["body"], lid, (0, 0.014, 0.115), (16, 0, 0))
    place(m["screen"], face, (0, 0.014, 0.115), (16, 0, 0))
    m.write()

    m = model("headphones")
    tube(m["wood"], (0, 0, 0), (0, 0.24, 0), 0.012, 0.012, 6)
    lathe(m["wood"], (0, 0, 0), [(0.0, 0.0), (0.065, 0.0), (0.06, 0.018), (0.0, 0.02)], 12)
    band = [(math.cos(a) * 0.082, 0.17 + math.sin(a) * 0.09, 0.0) for a in (math.pi * i / 12 for i in range(13))]
    path_tube(m["band"], band, 0.011, 6)
    for s in (-1, 1):
        cup = Mesh()
        lathe(cup, (0, 0, 0), [(0.0, -0.02), (0.036, -0.02), (0.042, -0.005), (0.036, 0.018), (0.0, 0.02)], 12)
        place(m["pad"], cup, (s * 0.075, 0.13, 0), (0, 0, 90 * s))
        ring = Mesh()
        lathe(ring, (0, 0, 0), [(0.0, 0.021), (0.024, 0.021), (0.022, 0.026), (0.0, 0.026)], 12)
        place(m["band"], ring, (s * 0.075, 0.13, 0), (0, 0, -90 * s))
    m.write()

    m = model("mug")
    lathe(m["cup"], (0, 0, 0), [(0.0, 0.0), (0.036, 0.0), (0.042, 0.01), (0.042, 0.095), (0.036, 0.095), (0.035, 0.08)], 12)
    lathe(m["coffee"], (0, 0, 0), [(0.036, 0.08), (0.0, 0.081)], 12)
    path_tube(m["cup"], [(0.04, 0.078, 0), (0.068, 0.072, 0), (0.074, 0.048, 0), (0.064, 0.026, 0), (0.04, 0.02, 0)], 0.007, 5)
    lathe(m["stripe"], (0, 0, 0), [(0.0425, 0.03), (0.0432, 0.032), (0.0432, 0.046), (0.0425, 0.048)], 12)
    m.write()

    m = model("notebook", "page")
    block(m["cover"], -0.17, 0.17, 0.0, 0.006, -0.12, 0.12)
    for s in (-1, 1):
        sheet(m["page"], lambda u, v, s=s: (s * 0.16 * (v if s > 0 else 1 - v), 0.008 + 0.014 * math.sin(math.pi * min((v if s > 0 else 1 - v) * 1.3, 1.0)), -0.112 + 0.224 * u), 1, 6)
    pen = Mesh()
    tube(pen, (0, 0, -0.07), (0, 0, 0.06), 0.005, 0.005, 6)
    place(m["pen"], pen, (0.07, 0.03, -0.02), (0, 38, 0))
    m.write()

    m = model("pen_holder")
    lathe(m["cup"], (0, 0, 0), [(0.0, 0.0), (0.035, 0.0), (0.038, 0.1), (0.032, 0.1), (0.03, 0.05), (0.0, 0.05)], 8, False)
    for i, (part, dx, dz, h) in enumerate((("red", 0.02, 0.01, 0.17), ("yellow", -0.018, 0.014, 0.185), ("blue", 0.004, -0.02, 0.16), ("wood", -0.012, -0.012, 0.19))):
        tube(m[part], (dx * 0.6, 0.05, dz * 0.6), (dx * 1.9, h, dz * 1.9), 0.0055, 0.0055, 5)
    m.write()

    m = model("desk_lamp")
    lathe(m["metal"], (0, 0, 0), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.015), (0.03, 0.028), (0.0, 0.028)], 14)
    path_tube(m["metal"], [(0, 0.02, 0), (-0.06, 0.24, 0.0), (0.0, 0.44, 0.0)], 0.009, 6)
    path_tube(m["metal"], [(0.0, 0.44, 0.0), (0.12, 0.5, -0.05), (0.2, 0.47, -0.09)], 0.009, 6)
    for p in ((-0.06, 0.24, 0.0), (0.0, 0.44, 0.0)):
        lathe(m["brass"], p, [(0.0, -0.016), (0.016, 0.0), (0.0, 0.016)], 8)
    shade, bulb = Mesh(), Mesh()
    lathe(shade, (0, 0, 0), [(0.1, -0.09), (0.088, -0.088), (0.034, 0.02), (0.0, 0.03)], 14)
    lathe(shade, (0, 0, 0), [(0.0, 0.032), (0.038, 0.022), (0.1, -0.09)][::-1], 14)
    lathe(bulb, (0, 0, 0), [(0.0, -0.075), (0.03, -0.06), (0.034, -0.035), (0.0, 0.0)], 10)
    place(m["metal"], shade, (0.2, 0.46, -0.09), (0, 0, 14))
    place(m["glow"], bulb, (0.2, 0.46, -0.09), (0, 0, 14))
    m.write()

    m = model("speaker")
    block(m["wood"], -0.075, 0.075, 0.0, 0.24, -0.08, 0.08)
    block(m["dark"], -0.066, 0.066, 0.01, 0.23, -0.085, -0.08)
    for y, r in ((0.08, 0.052), (0.182, 0.026)):
        cone = Mesh()
        lathe(cone, (0, 0, 0), [(r, 0.0), (r * 0.9, 0.012), (r * 0.8, 0.006), (r * 0.3, -0.004), (0.0, 0.008)], 14)
        place(m["cone"], cone, (0, y, -0.085), (-90, 0, 0))
    block(m["led"], 0.045, 0.055, 0.02, 0.028, -0.088, -0.085)
    m.write()

    m = model("cassettes")
    for i, (part, dx, r) in enumerate((("a", 0.0, 4), ("b", 0.006, -7), ("c", -0.004, 11))):
        case = Mesh()
        block(case, -0.054, 0.054, 0.0, 0.016, -0.034, 0.034)
        place(m[part], case, (dx, i * 0.0165, 0), (0, r, 0))
    label = Mesh()
    block(label, -0.042, 0.042, 0.0, 0.001, -0.012, 0.024)
    place(m["label"], label, (-0.004, 0.0495, 0), (0, 11, 0))
    m.write()

    m = model("cactus")
    top = pot(m, 0.045, 0.075)
    for x, h, r in ((0.0, 0.12, 0.026), (0.028, 0.07, 0.016)):
        lathe(m["leaf"], (x, top, 0), [(r * 0.8, -0.01), (r, h * 0.3), (r, h * 0.7), (r * 0.6, h * 0.94), (0.0, h)], 8, False)
    lathe(m["flower"], (0, top + 0.12, 0), [(0.004, -0.004), (0.017, 0.012), (0.0, 0.006)], 6, False)
    m.write()


def build_chair():
    m = model("chair", "wood", "cloth")
    block(m["wood"], -0.21, 0.21, 0.43, 0.46, -0.2, 0.2)
    for x in (-1, 1):
        tube(m["wood"], (x * 0.2, 0.0, -0.21), (x * 0.17, 0.44, -0.17), 0.018, 0.018, 6)
        tube(m["wood"], (x * 0.2, 0.0, 0.21), (x * 0.17, 0.44, 0.17), 0.018, 0.018, 6)
        tube(m["wood"], (x * 0.19, 0.45, -0.18), (x * 0.2, 0.9, -0.25), 0.017, 0.015, 6)
        tube(m["wood"], (x * 0.187, 0.18, -0.195), (x * 0.187, 0.18, 0.195), 0.012, 0.012, 5)
    for i in range(4):
        x = -0.12 + i * 0.08
        tube(m["wood"], (x, 0.45, -0.185), (x, 0.84, -0.24), 0.009, 0.009, 5)
    block(m["wood"], -0.225, 0.225, 0.82, 0.92, -0.265, -0.235)
    cushion(m["seat"], (0, 0.48, 0), (0.38, 0.07, 0.36), 0.5, 16, 6)
    # 背に掛けた毛布。座る側から背の上を越えて、後ろへ垂れる
    def throw(u, v):
        over = (v - 0.42) * 2
        drop = 0.62 * abs(over) ** 1.4 * (0.5 if over < 0 else 0.62) + 0.012 * math.sin(u * 9)
        return ((u - 0.5) * 0.37 + 0.02 * over, 0.935 - drop, -0.25 - 0.034 * max(min(over * 5, 1.0), -1.0) + 0.006 * math.sin(u * 21) - 0.03 * over)
    sheet(m["cloth"], throw, 16, 16, True)
    for i in range(12):
        x, y, z = throw(i / 11, 1.0)
        block(m["fringe"], x - 0.006, x + 0.006, y - 0.045, y, z - 0.004, z + 0.004)
    m.write()


def books(m, rng, x0, x1, y, z, depth, tallest, colors, lean=True):
    """x0 から x1 まで本を並べる。背は -Z を向く"""
    x = x0
    while x < x1 - 0.015:
        w, h = rng.uniform(0.014, 0.042), tallest * rng.uniform(0.68, 1.0)
        if x + w > x1:
            break
        part, d = rng.choice(colors), depth * rng.uniform(0.78, 1.0)
        block(m[part], x, x + w - 0.0015, y, y + h, z, z + d)
        if w > 0.022:
            band = rng.choice(("gilt", "paper"))
            for k in (0.16, 0.8):
                block(m[band], x + 0.002, x + w - 0.0035, y + h * k, y + h * k + 0.012, z - 0.001, z)
        x += w
        if lean and rng.random() < 0.09:
            x += rng.uniform(0.03, 0.09)


BOOK_COLORS = ("book_a", "book_b", "book_c", "book_d", "book_e", "book_f")


def build_shelf():
    """高さ 1.95 m の本棚。正面は -Z"""
    rng, m, w, d = random.Random(31), model("shelf", "wood"), 0.86, 0.27
    for x in (0.0, w - 0.025):
        block(m["wood"], x, x + 0.025, 0.0, 1.95, 0.0, d)
    block(m["back"], 0.02, w - 0.02, 0.0, 1.95, d - 0.012, d)
    levels = (0.06, 0.45, 0.82, 1.17, 1.52, 1.925)
    for y in levels:
        block(m["wood"], 0.0, w, y, y + 0.025, 0.0, d)
    fill = ((0.03, 0.83, 0.3), (0.03, 0.56, 0.26), (0.32, 0.83, 0.25), (0.03, 0.47, 0.25), (0.42, 0.83, 0.27))
    for y, (a, b, h) in zip(levels, fill):
        books(m, rng, a, b, y + 0.025, 0.045, 0.18, h, BOOK_COLORS)
    # 横に積んだ本、箱、カメラ、額
    for i, part in enumerate(("book_c", "book_a", "book_e")):
        block(m[part], 0.6 + i * 0.008, 0.81 - i * 0.01, 0.475 + i * 0.03, 0.503 + i * 0.03, 0.05, 0.2)
        block(m["paper"], 0.604 + i * 0.008, 0.806 - i * 0.01, 0.48 + i * 0.03, 0.498 + i * 0.03, 0.048, 0.05)
    block(m["dark"], 0.07, 0.2, 0.845, 0.925, 0.07, 0.13)
    block(m["metal"], 0.07, 0.2, 0.925, 0.945, 0.075, 0.125)
    lens = Mesh()
    lathe(lens, (0, 0, 0), [(0.034, 0.0), (0.034, 0.045), (0.026, 0.045), (0.022, 0.03), (0.0, 0.03)], 12)
    place(m["dark"], lens, (0.135, 0.885, 0.07), (-90, 0, 0))
    block(m["gilt"], 0.52, 0.66, 1.195, 1.36, 0.14, 0.155)
    block(m["paper"], 0.535, 0.645, 1.21, 1.345, 0.137, 0.14)
    block(m["book_d"], 0.545, 0.635, 1.22, 1.27, 0.135, 0.137)
    lathe(m["gilt"], (0.75, 1.195, 0.13), [(0.0, 0.0), (0.045, 0.0), (0.04, 0.02), (0.01, 0.03), (0.0, 0.03)], 10)
    lathe(m["globe"], (0.75, 1.3, 0.13), [(0.066 * math.sin(a), -0.066 * math.cos(a)) for a in (math.pi * i / 8 for i in range(9))], 12)
    block(m["box"], 0.06, 0.36, 1.545, 1.72, 0.05, 0.22)
    block(m["paper"], 0.15, 0.27, 1.62, 1.67, 0.048, 0.05)
    m.write()


def build_record_corner():
    """レコードの棚。正面は -Z、左下の手前が原点"""
    rng, w, d, h = random.Random(8), 1.2, 0.4, 0.58
    m = model("record_cabinet", "wood")
    for y in (0.08, 0.32, h - 0.03):
        block(m["wood"], 0.0, w, y - 0.0, y + 0.03, 0.0, d)
    for x in (0.0, 0.392, 0.785, w - 0.03):
        block(m["wood"], x, x + 0.03, 0.08, h, 0.0, d)
    block(m["back"], 0.0, w, 0.08, h, d - 0.015, d)
    for x in (0.06, w - 0.1):
        for z in (0.04, d - 0.08):
            tube(m["leg"], (x + 0.02, 0.0, z + 0.02), (x + 0.02, 0.09, z + 0.02), 0.014, 0.02, 6)
    for x0 in (0.035, 0.427, 0.82):
        for y in (0.11, 0.35):
            x = x0
            while x < x0 + 0.345 * (0.72 if (x0, y) == (0.82, 0.35) else 1.0):
                t = rng.uniform(0.004, 0.009)
                block(m[rng.choice(BOOK_COLORS + ("paper", "dark"))], x, x + t - 0.001, y, y + 0.198, 0.03 + rng.uniform(0, 0.012), 0.34)
                x += t
    m.write()

    m = model("turntable", "wood")
    block(m["wood"], -0.23, 0.23, 0.02, 0.095, -0.18, 0.18)
    block(m["top"], -0.225, 0.225, 0.095, 0.1, -0.175, 0.175)
    for x in (-0.19, 0.19):
        for z in (-0.14, 0.14):
            lathe(m["dark"], (x, 0, z), [(0.0, 0.0), (0.022, 0.0), (0.022, 0.02), (0.0, 0.02)], 8)
    lathe(m["metal"], (-0.05, 0.1, 0.0), [(0.155, 0.0), (0.155, 0.014), (0.0, 0.014)], 24)
    lathe(m["metal"], (0.17, 0.1, 0.11), [(0.032, 0.0), (0.03, 0.03), (0.012, 0.034), (0.012, 0.052), (0.0, 0.052)], 12)
    path_tube(m["metal"], [(0.17, 0.145, 0.15), (0.17, 0.145, 0.05), (0.15, 0.14, -0.05), (0.07, 0.125, -0.085)], 0.0055, 5)
    block(m["dark"], 0.045, 0.085, 0.116, 0.128, -0.1, -0.075)
    for z in (-0.13, -0.095):
        lathe(m["metal"], (0.185, 0.1, z), [(0.012, 0.0), (0.011, 0.012), (0.0, 0.012)], 8)
    block(m["led"], -0.205, -0.193, 0.1, 0.104, -0.16, -0.148)
    m.write()
    m = model("record", "record")
    lathe(m["record"], (0, 0, 0), [(0.15, 0.0), (0.15, 0.003), (0.0, 0.004)], 28)
    m.write()

    # アンプ。針の付いた 2 つのメーター
    m = model("amplifier")
    block(m["body"], -0.17, 0.17, 0.015, 0.13, -0.12, 0.14)
    block(m["face"], -0.165, 0.165, 0.02, 0.125, -0.126, -0.12)
    for x in (-0.095, -0.005):
        block(m["glow"], x - 0.038, x + 0.038, 0.062, 0.112, -0.129, -0.126)
        path_tube(m["dark"], [(x, 0.064, -0.131), (x + 0.014, 0.102, -0.131)], 0.0025, 4)
    for x, r in ((0.09, 0.027), (-0.1, 0.01), (-0.06, 0.01), (-0.02, 0.01), (0.02, 0.01)):
        knob = Mesh()
        lathe(knob, (0, 0, 0), [(r, 0.0), (r * 0.9, 0.018), (0.0, 0.018)], 12)
        place(m["knob"], knob, (x, 0.08 if r > 0.02 else 0.04, -0.126), (-90, 0, 0))
    m.write()

    for name in ("sleeve", "sleeve_b", "sleeve_c"):
        m = model(name, "art")
        block(m["art"], -0.155, 0.155, 0.0, 0.31, 0.0, 0.004)
        m.write()


def build_bed():
    """左の壁に沿ったベッド。長さは Z、頭は手前（-Z）"""
    m = model("bed", "wood", "blanket")
    x0, x1, z0, z1 = LEFT + 0.04, -1.08, NEAR + 0.05, 0.32
    for z, h in ((z0, 0.88), (z1 - 0.05, 0.5)):
        block(m["wood"], x0, x1, 0.1, h, z, z + 0.05)
        block(m["wood"], x0 - 0.0, x1 + 0.015, h, h + 0.035, z - 0.012, z + 0.062)
    for x in (x0, x1 - 0.04):
        block(m["wood"], x, x + 0.04, 0.16, 0.32, z0, z1)
        for z in (z0, z1 - 0.06):
            block(m["wood"], x - 0.005, x + 0.05, 0.0, 0.12, z, z + 0.06)
    width, length = x1 - x0, z1 - z0
    cushion(m["sheet"], ((x0 + x1) / 2, 0.38, (z0 + z1) / 2), (width - 0.02, 0.24, length - 0.1), 0.18, 24, 8)
    # 掛け布団。足元と手前の横に垂れ、頭の側で折り返す
    def quilt(u, v):
        z = z1 - 0.045 - 1.32 * u
        s = v * (width + 0.32)
        flat, over = min(s, width - 0.02), max(s - width + 0.02, 0.0)
        fold = 0.012 * math.sin(z * 11 + v * 5) + 0.02 * (noise3(z * 4, v * 6, 2.0) - 0.5)
        bulge = 0.055 * math.sin(math.pi * min(max(v * 1.1, 0.0), 1.0)) * (0.7 + 0.3 * math.sin(u * 3))
        return (x0 + 0.01 + flat + (0.03 + 0.012 * math.sin(z * 16)) * min(over * 12, 1.0), 0.505 + bulge * (1 if over == 0 else 0.4) + fold - over * 0.95, z)
    sheet(m["blanket"], lambda u, v: quilt(1 - u, v), 34, 22, True)
    sheet(m["sheet"], lambda u, v: add(quilt(1.0 + 0.12 * (1 - u), v), (0.004, 0.028 - 0.02 * abs(u - 0.5), 0.05)), 5, 22, True)
    for (x, z), part, r in (((-1.76, -1.47), "pillow", 6), ((-1.36, -1.45), "pillow", -5)):
        puff = Mesh()
        cushion(puff, (0, 0, 0), (0.46, 0.17, 0.34), 0.5, 18, 8)
        place(m[part], puff, (x, 0.59, z), (-22, r, 0))
    puff = Mesh()
    cushion(puff, (0, 0, 0), (0.33, 0.13, 0.33), 0.42, 16, 8)
    place(m["accent"], puff, (-1.5, 0.65, -1.25), (-48, 14, 0))
    m.write()

    # 丸くなって眠る猫。向きは頭が +X の手前
    m = model("cat", "fur")
    cushion(m["fur"], (0, 0.085, 0), (0.36, 0.19, 0.27), 0.85, 20, 10)
    cushion(m["fur"], (-0.07, 0.1, 0.04), (0.2, 0.18, 0.2), 0.9, 16, 8)
    m.write()
    m = model("cat_head", "fur")
    cushion(m["fur"], (0, 0, 0), (0.135, 0.115, 0.125), 0.85, 16, 8)
    for s in (-1, 1):
        ear = Mesh()
        lathe(ear, (0, 0, 0), [(0.033, 0.0), (0.0, 0.066)], 4, False)
        place(m["fur"], ear, (s * 0.041, 0.04, 0.004), (0, 45, -s * 12), (1, 1, 0.7))
        path_tube(m["dark"], [(s * 0.042, 0.006, -0.056), (s * 0.03, 0.0, -0.063), (s * 0.018, 0.005, -0.065)], 0.0035, 4)
    cushion(m["white"], (0, -0.026, -0.046), (0.06, 0.04, 0.04), 0.9, 10, 6)
    cushion(m["nose"], (0, -0.009, -0.07), (0.014, 0.01, 0.01), 1.0, 6, 4)
    m.write()
    m = model("cat_tail", "fur")
    path_tube(m["fur"], [(math.cos(a) * 0.19, 0.03 + 0.004 * i, math.sin(a) * 0.155) for i, a in enumerate(math.radians(-200 + 17 * k) for k in range(9))], 0.026, 7, 0.02)
    cushion(m["white"], (0.05, 0.024, -0.12), (0.08, 0.04, 0.045), 0.9, 10, 6)
    m.write()

    # ベッドの脇の台と、紙のランプ
    m = model("night_table", "wood")
    block(m["wood"], -0.2, 0.2, 0.42, 0.45, -0.18, 0.18)
    block(m["wood"], -0.19, 0.19, 0.28, 0.42, -0.16, 0.17)
    block(m["drawer"], -0.175, 0.175, 0.295, 0.405, -0.17, -0.16)
    block(m["brass"], -0.03, 0.03, 0.345, 0.357, -0.18, -0.17)
    for x in (-0.16, 0.16):
        for z in (-0.13, 0.14):
            tube(m["wood"], (x * 1.08, 0.0, z * 1.08), (x, 0.29, z), 0.012, 0.018, 6)
    block(m["book_a"], 0.03, 0.17, 0.45, 0.478, -0.13, 0.05)
    block(m["book_d"], 0.045, 0.165, 0.478, 0.5, -0.115, 0.05)
    lathe(m["glass"], (0.1, 0.5, -0.03), [(0.0, 0.0), (0.024, 0.0), (0.029, 0.085), (0.024, 0.085), (0.02, 0.05), (0.0, 0.05)], 10)
    m.write()
    m = model("paper_lamp")
    lathe(m["wood"], (0, 0, 0), [(0.0, 0.0), (0.06, 0.0), (0.055, 0.02), (0.012, 0.03), (0.012, 0.07), (0.0, 0.07)], 10)
    profile = [(0.045, 0.06), (0.085, 0.09), (0.105, 0.14), (0.108, 0.18), (0.098, 0.235), (0.075, 0.275), (0.045, 0.3)]
    lathe(m["glow"], (0, 0, 0), profile, 14)
    for r, y in profile:
        lathe(m["rib"], (0, y, 0), [(r + 0.001, -0.003), (r + 0.004, 0.0), (r + 0.001, 0.003)], 14)
    m.write()


def build_props():
    m = model("rug", "rug")
    m["rug"].flat((0.85, 0.012, 0.6), (0.85, 0.012, -0.6), (-0.85, 0.012, -0.6), (-0.85, 0.012, 0.6))
    for i in range(34):
        z = -0.59 + i * 1.18 / 33
        for s in (-1, 1):
            block(m["fringe"], *sorted((s * 0.85, s * 0.91)), 0.0, 0.01, z - 0.009, z + 0.009)
    m.write()

    m = model("floor_cushion")
    cushion(m["cloth"], (0, 0.08, 0), (0.52, 0.17, 0.52), 0.45, 20, 8)
    lathe(m["button"], (0, 0.155, 0), [(0.02, 0.0), (0.016, 0.012), (0.0, 0.014)], 8)
    m.write()

    m = model("slippers")
    for x, r in ((-0.075, 8), (0.075, -14)):
        shoe, inside = Mesh(), Mesh()
        cushion(shoe, (0, 0.015, 0), (0.1, 0.03, 0.26), 0.6, 14, 6)
        cushion(shoe, (0, 0.04, 0.06), (0.1, 0.07, 0.14), 0.7, 14, 6)
        cushion(inside, (0, 0.027, -0.05), (0.075, 0.018, 0.13), 0.7, 12, 4)
        place(m["cloth"], shoe, (x, 0, 0), (0, r, 0))
        place(m["inside"], inside, (x, 0, 0), (0, r, 0))
    m.write()

    # 壁に立てかけるギター。背が +Z
    m = model("guitar")
    for y, r in ((0.17, 0.19), (0.44, 0.14), (0.31, 0.125)):
        body, side = Mesh(), Mesh()
        lathe(body, (0, 0, 0), [(r, 0.0), (r - 0.006, 0.003), (0.0, 0.003)], 20)
        lathe(side, (0, 0, 0), [(0.0, -0.09), (r - 0.004, -0.09), (r, -0.085), (r, 0.0)], 20)
        place(m["top"], body, (0, y, 0), (-90, 0, 0))
        place(m["side"], side, (0, y, 0), (-90, 0, 0))
    hole = Mesh()
    lathe(hole, (0, 0, 0), [(0.05, 0.0), (0.0, 0.001)], 14)
    place(m["dark"], hole, (0, 0.36, -0.004), (-90, 0, 0))
    block(m["dark"], -0.06, 0.06, 0.15, 0.175, -0.012, -0.002)
    block(m["neck"], -0.026, 0.026, 0.42, 0.95, -0.02, 0.008)
    block(m["side"], -0.034, 0.034, 0.95, 1.1, -0.014, 0.008)
    for y in (0.5, 0.57, 0.64, 0.71, 0.78, 0.85, 0.91):
        block(m["string"], -0.026, 0.026, y, y + 0.004, -0.022, -0.02)
    for i in range(4):
        x = -0.0165 + i * 0.011
        block(m["string"], x - 0.0015, x + 0.0015, 0.17, 0.96, -0.025, -0.022)
    for y in (0.98, 1.02, 1.06):
        for s in (-1, 1):
            block(m["string"], *sorted((s * 0.034, s * 0.055)), y, y + 0.014, -0.008, 0.002)
    m.write()

    # つり下げた豆電球のひも。壁に沿って垂れる
    m = model("fairy_wire")
    bulbs = [Model(FOLDER, f"fairy_bulbs_{k}") for k in range(2)]
    anchors = [(LEFT + 0.03, 2.28, -1.7), (LEFT + 0.03, 2.22, -0.75), (LEFT + 0.03, 2.3, 0.25), (LEFT + 0.03, 2.2, 1.2), (LEFT + 0.05, 2.33, FAR - 0.04), (-1.3, 2.3, FAR - 0.03)]
    k = 0
    for a, b in zip(anchors, anchors[1:]):
        count = max(3, round(math.dist(a, b) / 0.115))
        points = [tuple(p + (q - p) * i / count - (0.17 * math.sin(math.pi * i / count) * min(math.dist(a, b), 1.0) if n == 1 else 0.0) for n, (p, q) in enumerate(zip(a, b))) for i in range(count + 1)]
        path_tube(m["wire"], points, 0.003, 4)
        for p in points[1:-1]:
            lathe(bulbs[k % 2]["glow"], add(p, (0.0, -0.028, 0.0)), [(0.0, -0.014), (0.0105, 0.0), (0.007, 0.014), (0.0, 0.02)], 6)
            k += 1
    m.write()
    for b in bulbs:
        b.write()

    for name, w, h in (("poster_sunset", 0.48, 0.68), ("poster_tape", 0.44, 0.55), ("poster_wave", 0.36, 0.5)):
        m = model(name, "art")
        m["art"].flat((w / 2, -h / 2, 0), (-w / 2, -h / 2, 0), (-w / 2, h / 2, 0), (w / 2, h / 2, 0))
        for x in (-w / 2 + 0.03, w / 2 - 0.03):
            block(m["tape"], x - 0.025, x + 0.025, h / 2 - 0.018, h / 2 + 0.014, -0.002, 0.0)
        m.write()

    # 写真を挟んだひも
    m = model("photos")
    path_tube(m["wire"], [(-0.5, 0.06, 0), (-0.2, 0.0, 0), (0.15, 0.0, 0), (0.5, 0.06, 0)], 0.0025, 4)
    for i, (x, tint) in enumerate(((-0.36, "photo_a"), (-0.12, "photo_b"), (0.12, "photo_c"), (0.36, "photo_a"))):
        card, face = Mesh(), Mesh()
        block(card, -0.05, 0.05, -0.13, 0.0, -0.003, 0.0)
        block(face, -0.041, 0.041, -0.098, -0.012, -0.0045, -0.003)
        block(face, 0.0, 0.0 + 0.0001, -0.05, -0.0499, -0.003, -0.0029)
        place(m["paper"], card, (x, 0.012, 0), (0, 0, (-4, 3, -2, 5)[i]))
        place(m[tint], face, (x, 0.012, 0), (0, 0, (-4, 3, -2, 5)[i]))
        block(m["clip"], x - 0.006, x + 0.006, -0.01, 0.028, -0.008, 0.002)
    m.write()

    # 植物
    rng = random.Random(77)
    m = model("monstera")
    broad_plant(m, rng, pot(m, 0.16, 0.3), 0.95, 19, 0.27, 0.25, 0.42)
    m.write()
    m = model("sansevieria")
    blade_plant(m, rng, pot(m, 0.095, 0.17), 0.62, 11, 0.06)
    m.write()
    m = model("pothos")
    top = pot(m, 0.075, 0.12)
    broad_plant(m, rng, top, 0.12, 9, 0.085, 0.07, 0.8)
    for a, length in ((-1.9, 0.5), (-1.2, 0.34), (-2.6, 0.72)):
        x, z = math.cos(a), math.sin(a)
        vine(m, rng, [(x * 0.05, top, z * 0.05), (x * 0.1, top + 0.015, z * 0.1), (x * 0.13, top - 0.1, z * 0.13)] + [(x * 0.13 + 0.015 * math.sin(k * 1.3), top - 0.1 - length * k / 5, z * 0.13) for k in range(1, 6)], 0.075, 0.042)
    m.write()
    m = model("hanging_plant")
    top = pot(m, 0.095, 0.14, False)
    broad_plant(m, rng, top, 0.13, 10, 0.1, 0.075, 0.95)
    for a, length in ((0.5, 0.42), (1.9, 0.3), (3.4, 0.55), (4.6, 0.38), (5.7, 0.26)):
        x, z = math.cos(a), math.sin(a)
        vine(m, rng, [(x * 0.07, top, z * 0.07), (x * 0.12, top - 0.01, z * 0.12)] + [(x * 0.135 + 0.012 * math.sin(k * 1.7), top - 0.02 - length * k / 5, z * 0.135) for k in range(1, 6)], 0.065, 0.04)
    for k in range(3):
        a = 2 * math.pi * k / 3
        path_tube(m["rope"], [(math.cos(a) * 0.098, 0.13, math.sin(a) * 0.098), (0.0, 0.62, 0.0)], 0.0045, 4)
    tube(m["rope"], (0, 0.6, 0), (0, 0.78, 0), 0.006, 0.006, 5)
    m.write()

    m = model("bin")
    lathe(m["metal"], (0, 0, 0), [(0.0, 0.0), (0.1, 0.0), (0.125, 0.27), (0.115, 0.27), (0.095, 0.04), (0.0, 0.04)], 14, False)
    for x, y, z, r in ((0.02, 0.22, 0.01, 0.055), (-0.05, 0.24, 0.03, 0.045), (0.24, 0.03, -0.12, 0.035)):
        cushion(m["paper"], (x, y, z), (r * 2, r * 1.7, r * 1.9), 0.8, 8, 5)
    m.write()

    m = model("backpack")
    cushion(m["cloth"], (0, 0.2, 0), (0.3, 0.42, 0.18), 0.5, 16, 10)
    cushion(m["pocket"], (0, 0.14, -0.08), (0.23, 0.2, 0.09), 0.45, 14, 8)
    path_tube(m["pocket"], [(-0.05, 0.39, 0), (-0.03, 0.45, 0), (0.03, 0.45, 0), (0.05, 0.39, 0)], 0.009, 5)
    block(m["brass"], -0.09, 0.09, 0.222, 0.229, -0.125, -0.115)
    m.write()

    m = model("book_pile")
    for i, (part, w, d, r) in enumerate((("book_b", 0.24, 0.17, 5), ("book_f", 0.22, 0.16, -9), ("book_a", 0.2, 0.14, 14), ("book_e", 0.2, 0.15, -3))):
        cover, pages = Mesh(), Mesh()
        block(cover, -w / 2, w / 2, 0.0, 0.032, -d / 2, d / 2)
        block(pages, -w / 2 + 0.004, w / 2 + 0.002, 0.005, 0.027, -d / 2 - 0.001, d / 2 - 0.004)
        place(m[part], cover, (0, i * 0.0325, 0), (0, r, 0))
        place(m["paper"], pages, (0, i * 0.0325, 0), (0, r, 0))
    m.write()


# ------------------------------ 空とパーティクル ------------------------------

def sky_color(d):
    """街の明かりで下が紫に染まった、雨雲の空"""
    x, y, z = d
    base = [a + (b - a) * min(max(y * 1.6 + 0.12, 0.0), 1.0) for a, b in zip((0.13, 0.055, 0.12), (0.012, 0.018, 0.05))]
    cloud = sum(noise3(x * f + 3, y * f * 2.2, z * f) * a for f, a in ((3, 0.6), (7, 0.3), (15, 0.12)))
    glow_low = max(0.0, 1.0 - abs(y) * 3.0) * 0.05
    return [max(c * (0.55 + 0.9 * cloud) + glow_low * t, 0.0) for c, t in zip(base, (1.0, 0.45, 0.6))]


def build_particles():
    # 速さの幅を 0 にすると、エンジンが勝手な速さを付けるので、わずかに幅を持たせる
    write_particle_texture(f"{FOLDER}/rain", 4, 32, lambda x, y: 0.13 + 0.1 * y)
    write_particle_texture(f"{FOLDER}/steam", 48, 48, lambda x, y: smoke_alpha(x, y) * 0.05)
    write_particles("PixelArtRoomRain", type=1, boxSize=[14.0, 5.0, 10.0], boxRotation=[0, 0, 0], particleCount=12, frequency=0.016, scaleRangeX=[0.009, 0.014], scaleRangeY=[0.4, 0.7], velRangeX=[-0.015, -0.008], velRangeY=[-0.24, -0.18],
                    velRangeZ=[-0.001, 0.001], lifeTimeRange=[0.6, 0.9], texturePath=texture("rain"), startColor=[0.6, 0.7, 1.0, 1.0], endColor=[0.6, 0.7, 1.0, 1.0])
    write_particles("PixelArtRoomSteam", type=0, radius=0.02, particleCount=1, frequency=0.14, scaleRangeX=[0.03, 0.045], scaleRangeY=[0.03, 0.045], velRangeX=[-0.0004, 0.0005], velRangeY=[0.0012, 0.002], velRangeZ=[-0.0004, 0.0004],
                    lifeTimeRange=[1.4, 2.2], useAlphaFade=True, useScaleFade=True, endScaleDefault=[0.11, 0.11, 0.11], texturePath=texture("steam"), startColor=[0.9, 0.86, 0.8, 1.0], endColor=[0.9, 0.86, 0.8, 1.0])


# ------------------------------ 配置 ------------------------------

VIEWS = (("Room", (-0.92, 1.52, -1.6), (7, 18, 0)), ("Desk", (0.42, 1.3, 0.42), (17, -13, 0)), ("Bed", (0.2, 1.22, 0.12), (13, 247, 0)))


def build_scene():
    scene = begin_scene(VIEWS, {"dotResolution": 512, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.07, 0.04, 0.1, 0.55], "highlightStrength": 1.0, "gridStep": 0.25},
                        texture("sky").replace("png", "dds"), 1.7, (34, 163, 0), (0.4, 0.52, 1.0), 1.8, 14.0, effects="PixelArtChill", near=0.05, moveSpeed=1.4, strafeSpeed=0.12)

    def put(name, model_name, paint, position=(0, 0, 0), turn=0.0, parent=None, more=None, cast_shadow=True, rotate=None, size=1.0):
        return scene.actor(name, position, rotate or (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    wood = image(texture("wood"), (0.32, 0.64), roughness=0.55, sideways=True)
    dark_wood = image(texture("wood"), (0.32, 0.64), color=(0.72, 0.6, 0.58), roughness=0.5, sideways=True)
    dark, metal, brass, paper = surface((0.08, 0.08, 0.11), 0.6), surface((0.5, 0.5, 0.54), 0.35, metallic=0.5), surface((0.75, 0.55, 0.25), 0.35, metallic=0.6), surface((0.86, 0.8, 0.68))
    wire = surface((0.1, 0.12, 0.1))
    book = dict(zip(BOOK_COLORS, (surface(c, 0.8) for c in ((0.5, 0.16, 0.14), (0.16, 0.27, 0.36), (0.7, 0.5, 0.22), (0.2, 0.34, 0.26), (0.72, 0.63, 0.5), (0.35, 0.2, 0.33))))) | {"gilt": brass, "paper": paper}

    shell = scene.actor("Shell")
    put("Walls", "shell", {"floor": image(texture("floor"), (0.96, 1.28), roughness=0.42), "wall": image(texture("wall"), (0.72, 0.72)), "ceiling": surface((0.5, 0.49, 0.47)), "trim": surface((0.36, 0.24, 0.17), 0.6),
                           "frame": surface((0.34, 0.22, 0.15), 0.55), "door": surface((0.3, 0.2, 0.15), 0.55), "brass": brass}, parent=shell)
    glass = {"material": "PixelArtGlass", "roughness": 0.25}
    x0, x1, y0, y1 = WINDOW
    put("Glass", "glass", {"glass": image(texture("drops"), (0.9, 0.9), **glass)}, parent=shell, cast_shadow=False)
    put("Glass Streaks", "glass_run", {"glass": image(texture("streaks"), (0.9, 0.9), **glass)}, parent=shell, cast_shadow=False, more={"UvScroll": script("UvScroll", tiling=[1 / 0.9, 1 / 0.9], speed=[0.0, -0.045])})
    put("Curtain", "curtain", {"cloth": surface((0.5, 0.27, 0.2)), "tie": surface((0.7, 0.52, 0.28)), "rail": brass}, parent=shell)

    outside = scene.actor("Outside")
    lit = lambda size, gain: image(texture("windows"), size, glow=gain)
    put("City", "city", {"tower": lit((16, 24), 1.1) | {"color": [0.05, 0.05, 0.1, 1.0]}, "tower_far": lit((16, 24), 0.55) | {"color": [0.07, 0.05, 0.12, 1.0]}, "roof": surface((0.1, 0.09, 0.17), emissiveColor=[0.12, 0.1, 0.2], emissiveIntensity=0.35), "beacon": glow((1.0, 0.12, 0.06), 3.0)}, parent=outside, cast_shadow=False)
    put("Signs", "signs", {"board": dark, "pink": glow(NEON, 2.6), "cyan": glow((0.2, 0.8, 1.0), 2.0), "amber": glow((1.0, 0.55, 0.15), 1.8)}, parent=outside, cast_shadow=False)
    twinkle = scene.actor("Twinkle", parent=outside, components={"Flicker": script("Flicker", interval=7.0, blinks=1, blinkSeconds=5.0)})
    put("Windows", "twinkle", {"glow": glow((1.0, 0.75, 0.42), 0.9)}, parent=twinkle, cast_shadow=False)
    scene.actor("Rain", (0.2, 4.4, 7.4), parent=outside, components={"ParticleSystemComponent": particles("PixelArtRoomRain")})

    desk = put("Desk", "desk", {"wood": wood, "leg": surface((0.13, 0.12, 0.14), 0.5), "drawer": surface((0.42, 0.28, 0.18), 0.55), "brass": brass})
    top = DESK[4]
    put("Laptop", "laptop", {"body": surface((0.34, 0.34, 0.4), 0.35, metallic=0.4), "screen": image(texture("screen"), (0.32, 0.2), (0, 0.112), glow=1.25), "keys": image(texture("keys"), (0.3, 0.135), (0, 0.0225), roughness=0.6), "pad": surface((0.26, 0.26, 0.31), 0.3)},
        (-0.12, top, 1.47), -4, desk, {"LightComponent": light("Point", (0.6, 0.7, 1.0), 0.35, 1.1)})
    put("Headphones", "headphones", {"wood": surface((0.45, 0.29, 0.18), 0.6), "band": surface((0.75, 0.68, 0.58), 0.5), "pad": surface((0.16, 0.15, 0.18), 0.6)}, (0.26, top, 1.6), -18, desk)
    put("Mug", "mug", {"cup": surface((0.8, 0.74, 0.64), 0.35), "coffee": surface((0.14, 0.07, 0.04), 0.2), "stripe": surface((0.25, 0.42, 0.42), 0.4)}, (0.2, top, 1.3), 25, desk)
    scene.actor("Steam", (0.2, top + 0.09, 1.3), parent=desk, components={"ParticleSystemComponent": particles("PixelArtRoomSteam")})
    put("Notebook", "notebook", {"cover": surface((0.24, 0.3, 0.42)), "page": image(texture("page"), (0.32, 0.224)), "pen": surface((0.7, 0.2, 0.15), 0.4)}, (-0.52, top, 1.31), 14, desk)
    put("Pen Holder", "pen_holder", {"cup": surface((0.3, 0.42, 0.38), 0.5), "red": surface((0.75, 0.2, 0.15)), "yellow": surface((0.85, 0.65, 0.2)), "blue": surface((0.2, 0.35, 0.6)), "wood": surface((0.7, 0.5, 0.3))}, (-0.52, top, 1.66), 0, desk)
    put("Desk Lamp", "desk_lamp", {"metal": surface((0.2, 0.36, 0.33), 0.4), "brass": brass, "glow": glow((1.0, 0.8, 0.5), 4.0)}, (-0.9, top, 1.62), -8, desk)
    scene.actor("Lamp Light", (-0.7, top + 0.4, 1.5), (84, 60, 0), parent=desk, components={"LightComponent": light("Spot", (1.0, 0.72, 0.4), 2.6, 2.4, 1.2, True, spotAngle=1.1)})
    put("Speaker L", "speaker", {"wood": dark_wood, "dark": dark, "cone": surface((0.22, 0.22, 0.27), 0.5), "led": glow((0.3, 1.0, 0.5), 1.5)}, (0.52, top, 1.62), 12, desk)
    put("Speaker R", "speaker", {"wood": dark_wood, "dark": dark, "cone": surface((0.22, 0.22, 0.27), 0.5), "led": glow((0.3, 1.0, 0.5), 1.5)}, (0.82, top, 1.6), 20, desk)
    put("Cassettes", "cassettes", {"a": surface((0.75, 0.42, 0.25), 0.5), "b": surface((0.2, 0.3, 0.4), 0.5), "c": surface((0.82, 0.76, 0.64), 0.5), "label": surface((0.85, 0.35, 0.3))}, (0.46, top, 1.34), 0, desk)
    put("Desk Books", "book_pile", book, (0.75, top, 1.33), 6, desk, size=0.82)
    green = {"leaf": surface((0.22, 0.44, 0.24), 0.7), "leaf_dark": surface((0.11, 0.3, 0.2), 0.7), "stem": surface((0.28, 0.34, 0.16)), "soil": surface((0.12, 0.08, 0.06))}
    put("Cactus", "cactus", green | {"pot": surface((0.7, 0.36, 0.22)), "flower": surface((0.9, 0.35, 0.45))}, (1.0, WINDOW[2], FAR - 0.06), 0, desk)
    put("Sill Plant", "pothos", green | {"pot": surface((0.72, 0.68, 0.6), 0.5), "leaf": surface((0.3, 0.45, 0.2), 0.7)}, (-0.78, WINDOW[2], FAR - 0.06), 200, desk, size=0.7)
    put("Chair", "chair", {"wood": dark_wood, "seat": surface((0.7, 0.55, 0.33)), "cloth": image(texture("blanket"), (0.3, 0.3), color=(1.5, 1.25, 1.0)), "fringe": surface((0.72, 0.6, 0.45))}, (-0.62, 0, 0.8), 34)

    records = put("Record Cabinet", "record_cabinet", book | {"wood": wood, "back": surface((0.25, 0.16, 0.11)), "leg": brass, "dark": dark}, (RIGHT - 0.42, 0, 0.2), 90)
    put("Turntable", "turntable", {"wood": dark_wood, "top": surface((0.17, 0.17, 0.2), 0.4), "dark": dark, "metal": metal, "led": glow((1.0, 0.35, 0.15), 2.5)}, (0.29, 0.58, 0.2), 0, records)
    put("Record", "record", {"record": image(texture("record"), (0.3, 0.3), roughness=0.3)}, (0.24, 0.694, 0.2), 0, records, {"Spinner": script("Spinner", speed=3.49)})
    put("Amplifier", "amplifier", {"body": dark_wood, "face": surface((0.62, 0.58, 0.5), 0.3, metallic=0.4), "glow": glow((1.0, 0.66, 0.3), 1.5), "dark": dark, "knob": metal}, (0.76, 0.58, 0.21), 0, records)
    put("Sleeve City", "sleeve", {"art": image(texture("sleeve_city"), (0.31, 0.31), (0, 0.155))}, (1.04, 0.58, 0.33), 0, records, rotate=(12, 0, 0))
    put("Sleeve Moon", "sleeve_b", {"art": image(texture("sleeve_moon"), (0.31, 0.31), (0, 0.155))}, (0.5, 0.0, -0.13), 0, records, rotate=(18, 6, 0))
    put("Sleeve Leaf", "sleeve_c", {"art": image(texture("sleeve_leaf"), (0.31, 0.31), (0, 0.155))}, (0.62, 0.02, -0.5), 0, records, rotate=(90, 35, 0))

    shelf = put("Bookshelf", "shelf", book | {"wood": dark_wood, "back": surface((0.24, 0.16, 0.12)), "dark": dark, "metal": metal, "globe": surface((0.25, 0.42, 0.5), 0.5), "box": surface((0.55, 0.42, 0.28))}, (RIGHT - 0.28, 0, 1.24), 90)
    put("Shelf Plant", "pothos", green | {"pot": surface((0.78, 0.5, 0.36))}, (0.2, 1.95, 0.12), 20, shelf)
    put("Monstera", "monstera", green | {"pot": surface((0.72, 0.68, 0.62), 0.6)}, (1.62, 0, 1.47), 30)

    bed = put("Bed", "bed", {"wood": wood, "sheet": surface((0.72, 0.68, 0.64)), "blanket": image(texture("blanket"), (0.5, 0.5)), "pillow": surface((0.8, 0.74, 0.68)), "accent": surface((0.74, 0.45, 0.2))})
    fur = image(texture("fur"), (0.15, 0.2), (0, 0.12))
    cat = scene.actor("Cat", (-1.4, 0.55, -0.45), (0, -75, 0), (1.2, 1.2, 1.2), parent=bed)
    put("Body", "cat", {"fur": fur}, parent=cat, more={"Bob": script("Bob", stretch=[0.012, 0.05, 0.012], period=3.6)})
    put("Head", "cat_head", {"fur": fur, "dark": dark, "white": surface((0.88, 0.8, 0.7)), "nose": surface((0.75, 0.4, 0.38))}, (0.135, 0.075, -0.085), 20, cat, {"Bob": script("Bob", move=[0.0, 0.003, 0.0], period=3.6)})
    put("Tail", "cat_tail", {"fur": fur, "white": surface((0.88, 0.8, 0.7))}, parent=cat)
    table = put("Night Table", "night_table", book | {"wood": dark_wood, "drawer": surface((0.36, 0.23, 0.16), 0.5), "brass": brass, "glass": surface((0.6, 0.72, 0.75), 0.15)}, (LEFT + 0.24, 0, 0.6), -90)
    put("Paper Lamp", "paper_lamp", {"wood": surface((0.3, 0.19, 0.12)), "glow": glow((1.0, 0.62, 0.28), 1.6), "rib": surface((0.55, 0.32, 0.16))}, (-0.09, 0.45, 0.02), 0, table, cast_shadow=False)
    scene.actor("Paper Lamp Light", (-0.09, 0.68, 0.02), parent=table, components={"LightComponent": light("Point", WARM, 2.6, 5.5, 1.2, True)})

    walls = scene.actor("Wall Decorations")
    put("Poster Sunset", "poster_sunset", {"art": image(texture("poster_sunset"), (0.48, 0.68)), "tape": surface((0.8, 0.74, 0.55))}, (LEFT + 0.006, 1.62, -1.02), 0, walls, rotate=(0, -90, 0))
    put("Poster Tape", "poster_tape", {"art": image(texture("poster_tape"), (0.44, 0.55)), "tape": surface((0.8, 0.74, 0.55))}, (LEFT + 0.006, 1.53, -0.4), 0, walls, rotate=(0, -90, 0))
    put("Poster Wave", "poster_wave", {"art": image(texture("poster_wave"), (0.36, 0.5)), "tape": surface((0.8, 0.74, 0.55))}, (RIGHT - 0.006, 1.62, -0.05), 0, walls, rotate=(0, 90, 0))
    put("Photos", "photos", {"wire": wire, "paper": paper, "photo_a": surface((0.35, 0.5, 0.58)), "photo_b": surface((0.72, 0.42, 0.3)), "photo_c": surface((0.4, 0.45, 0.3)), "clip": surface((0.6, 0.42, 0.25))}, (LEFT + 0.012, 1.62, 0.42), -90, walls)
    put("Fairy Wire", "fairy_wire", {"wire": wire}, parent=walls, cast_shadow=False)
    for k in range(2):
        holder = scene.actor(f"Fairy Lights {k + 1}", parent=walls, components={"Flicker": script("Flicker", interval=9.0, blinks=1, blinkSeconds=0.5, phase=0.45 * k)})
        put("Bulbs", f"fairy_bulbs_{k}", {"glow": glow((1.0, 0.7, 0.34), 2.6)}, parent=holder, cast_shadow=False)
    for i, z in enumerate((-1.2, 0.0), 1):
        scene.actor(f"Fairy Glow {i}", (LEFT + 0.3, 2.05, z), parent=walls, components={"LightComponent": light("Point", WARM, 0.55, 1.6)})

    props = scene.actor("Props")
    put("Rug", "rug", {"rug": image(texture("rug"), (1.7, 1.2)), "fringe": surface((0.72, 0.62, 0.48))}, (0.1, 0, -0.28), 5, props)
    put("Floor Cushion", "floor_cushion", {"cloth": surface((0.28, 0.4, 0.38)), "button": surface((0.7, 0.55, 0.3))}, (0.82, 0.01, 0.35), 20, props)
    put("Slippers", "slippers", {"cloth": surface((0.55, 0.36, 0.38)), "inside": surface((0.8, 0.7, 0.62))}, (-0.82, 0.0, -0.5), 78, props)
    put("Guitar", "guitar", {"top": surface((0.78, 0.5, 0.24), 0.35), "side": surface((0.33, 0.17, 0.1), 0.4), "dark": dark, "neck": surface((0.24, 0.14, 0.1), 0.5), "string": metal}, (1.88, 0.02, -1.45), 0, props, rotate=(8, 118, 0))
    put("Sansevieria", "sansevieria", green | {"pot": surface((0.66, 0.4, 0.28)), "leaf": surface((0.32, 0.44, 0.22), 0.6)}, (-1.35, 0, 1.5), 0, props)
    put("Hanging Plant", "hanging_plant", green | {"pot": surface((0.85, 0.78, 0.68), 0.5), "rope": surface((0.72, 0.62, 0.46))}, (-1.38, 1.72, 1.3), 0, props)
    put("Bin", "bin", {"metal": surface((0.3, 0.34, 0.36), 0.5), "paper": paper}, (1.18, 0, 1.36), 0, props)
    put("Backpack", "backpack", {"cloth": surface((0.42, 0.33, 0.2)), "pocket": surface((0.32, 0.24, 0.15)), "brass": brass}, (1.72, 0, -1.02), 60, props)
    put("Book Pile", "book_pile", book, (0.42, 0.012, 0.02), 40, props)
    put("Rug Mug", "mug", {"cup": surface((0.35, 0.45, 0.55), 0.35), "coffee": surface((0.2, 0.1, 0.05), 0.2), "stripe": surface((0.8, 0.74, 0.62), 0.4)}, (0.18, 0.012, -0.05), 120, props)
    scene.actor("Neon Glow", (1.0, 1.5, 1.6), parent=outside, components={"LightComponent": light("Point", NEON, 0.6, 1.5)})
    scene.actor("Record Glow", (1.5, 1.25, -0.3), components={"LightComponent": light("Point", WARM, 1.5, 2.6)})
    scene.actor("Room Glow", (0.2, 2.1, -0.2), components={"LightComponent": light("Point", (1.0, 0.7, 0.45), 0.9, 4.5, 1.0)})
    scene.write("PixelArtRoom")
    return len(scene.actors)


def build_shared():
    """Lo-Fi のシーンで使う、ガラスのマテリアルと画面の仕上げ"""
    write_json(RESOURCES / "Materials" / "PixelArtGlass.mat.json", {"Shader": "PBR", "Values": {"roughness": 0.15, "color": [0.8, 0.9, 1.0, 0.15]}, "Textures": {}, "Blend": "Alpha", "Cull": "None", "DepthWrite": False, "Queue": 3000})
    write_json(RESOURCES / "Json" / "PostEffects" / "PixelArtChill.json", {"Effects": [
        {"Name": "Bloom", "Param": {"intensity": 0.9, "scatter": 0.75, "threshold": 0.95, "tint": [1.0, 0.93, 0.86]}},
        {"Name": "Vignette", "Param": {"power": 0.18, "range": 20.0, "color": [0.03, 0.02, 0.06]}}]})


if __name__ == "__main__":
    build_shared()
    build_textures()
    build_shell()
    build_city()
    build_desk()
    build_chair()
    build_shelf()
    build_record_corner()
    build_bed()
    build_props()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", sky_color)
    build_particles()
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
