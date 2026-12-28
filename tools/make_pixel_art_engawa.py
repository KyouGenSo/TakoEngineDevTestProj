"""PixelArtEngawa シーン（夏の宵の縁側）のモデル・画像・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_engawa.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
画面の仕上げ（PixelArtChill）は make_pixel_art_room.py が作る物を使う。
家は +Z の側、庭は -Z の側で、花火は庭の向こうに上がる。
"""
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, Mesh, add, cross, dot, mul, noise3, normalize, smoke_alpha, tube, write_particle_texture
from pixel_art_scene import (Canvas, Model, begin_scene, block, cushion, disc, fern, glow, image, lathe, leaf, light, particles, path_tube, place, planks, pot, script,
                             sheet, surface, thin_leaf, vine, write_normal, write_particles, write_sky)

FOLDER = "PixelArtEngawa"
FLOOR, CEILING, LINTEL = 0.5, 2.95, 2.32     # 床・天井・鴨居の高さ
ROOM = (-2.7, 2.7, 1.0, 4.6)                 # 畳の部屋の左・右・手前・奥。縁側は Z の 0〜1
SIDE = 5.2                                   # 家の左右の端
POND = (2.3, -3.3, 1.75, 1.15)               # 池の X・Z と、半分の幅と奥行
FENCE = -8.2                                 # 竹垣の Z
WARM = (1.0, 0.62, 0.3)


def model(name, *mapped):
    return Model(FOLDER, name, mapped)


def texture(name):
    return f"{FOLDER}/{name}.png"


def eaves(z):
    """屋根の高さ。軒先が Z -0.95、棟が Z 2.8"""
    return 2.72 + 1.95 * (z + 0.95) / 3.75


def shore(turn):
    """池の縁の、半径の割合"""
    return 1.0 + 0.1 * math.sin(turn * 2 + 0.6) + 0.07 * math.sin(turn * 3 + 2.0)


# ------------------------------ 画像 ------------------------------

def build_textures():
    write = lambda canvas, name: canvas.write(f"{FOLDER}/{name}")
    write(planks(64, 128, 4, ((0.42, 0.28, 0.19), (0.39, 0.26, 0.18), (0.45, 0.31, 0.21)), 5, (0.6, 0.2)), "boards")
    write(planks(32, 96, 2, ((0.34, 0.22, 0.16), (0.32, 0.21, 0.15)), 9, (0.85, 0.0)), "wood")

    # 1.8 m 角に、畳 2 枚
    mat, rng = Canvas(144, 144, (0.62, 0.64, 0.42)), random.Random(4)
    for y in range(144):
        for x in range(144):
            gain = (0.96 if y < 72 else 1.03) * (0.95 if x % 2 else 1.03) * (0.985 if (y // 2 + x // 6) % 2 else 1.0)
            mat.dot(x, y, tuple(c * gain for c in (0.62, 0.64, 0.42)))
    for y in (0, 69, 72, 141):
        mat.rect(0, y, 144, 3, (0.15, 0.24, 0.22))
        for x in range(2, 144, 8):
            mat.rect(x, y + 1, 3, 1, (0.45, 0.42, 0.25))
    mat.rect(0, 0, 1, 144, (0.4, 0.42, 0.28))
    write(mat, "tatami")

    rng, wall = random.Random(6), Canvas(64, 64, (0.6, 0.54, 0.43))
    for _ in range(420):
        wall.dot(rng.randrange(64), rng.randrange(64), rng.choice(((0.55, 0.49, 0.39), (0.65, 0.59, 0.47), (0.57, 0.52, 0.41))))
    write(wall, "wall")

    # 山と月を描いたふすま
    door = Canvas(72, 144, (0.83, 0.77, 0.64))
    door.disc(50, 34, 9, (0.93, 0.85, 0.62))
    for x in range(72):
        far, near = 78 - round(17 * abs(math.sin(x * 0.055 + 0.4))), 104 - round(20 * abs(math.sin(x * 0.04 + 1.6)))
        for y in range(far, 144):
            t = min((y - far) / 30, 1.0)
            door.dot(x, y, tuple(a + (b - a) * t for a, b in zip((0.52, 0.56, 0.54), (0.83, 0.77, 0.64))))
        for y in range(near, 144):
            t = min((y - near) / 34, 1.0)
            door.dot(x, y, tuple(a + (b - a) * t for a, b in zip((0.33, 0.4, 0.4), (0.8, 0.73, 0.6))))
    for x, y, w in ((6, 58, 26), (34, 92, 30), (0, 120, 24)):
        door.rect(x, y, w, 2, (0.86, 0.7, 0.38))
        door.rect(x + 5, y + 3, w - 8, 1, (0.86, 0.7, 0.38))
    door.rect(0, 0, 72, 3, (0.13, 0.09, 0.08))
    door.rect(0, 141, 72, 3, (0.13, 0.09, 0.08))
    door.rect(0, 0, 3, 144, (0.13, 0.09, 0.08))
    door.rect(69, 0, 3, 144, (0.13, 0.09, 0.08))
    door.disc(63, 78, 3, (0.13, 0.09, 0.08))
    door.disc(63, 78, 1.8, (0.5, 0.38, 0.22))
    write(door, "fusuma")

    scroll = Canvas(36, 104, (0.35, 0.42, 0.42))
    scroll.rect(4, 14, 28, 76, (0.9, 0.86, 0.75))
    scroll.disc(19, 34, 8, (0.86, 0.72, 0.45))
    rng = random.Random(3)
    for k in range(13):
        x, bend = 8 + k * 1.8, rng.uniform(-7, 7)
        for j in range(rng.randint(22, 42)):
            scroll.dot(round(x + bend * (j / 40) ** 2), 88 - j, (0.25, 0.3, 0.27))
    scroll.rect(26, 80, 4, 4, (0.72, 0.22, 0.17))
    write(scroll, "scroll")

    reed = Canvas(48, 48, (0.62, 0.52, 0.3))
    rng = random.Random(8)
    for y in range(48):
        gain = 0.62 if y % 3 == 2 else rng.uniform(0.9, 1.1)
        for x in range(48):
            reed.dot(x, y, tuple(c * gain * (0.8 if x % 24 == 0 else 1.0) for c in (0.62, 0.52, 0.3)))
    write(reed, "reed")

    bamboo = Canvas(48, 64, (0.55, 0.5, 0.32))
    rng = random.Random(9)
    for k in range(8):
        tone, joint = rng.uniform(0.85, 1.1), rng.randrange(64)
        for y in range(64):
            for i in range(6):
                bamboo.dot(k * 6 + i, y, tuple(c * tone * (0.6, 0.9, 1.08, 1.05, 0.92, 0.78)[i] * (0.62 if y == joint else 1.0) for c in (0.55, 0.5, 0.32)))
    write(bamboo, "bamboo")

    rng, moss = random.Random(9), Canvas(64, 64, (0.23, 0.33, 0.19))
    for _ in range(620):
        x, y, c = rng.randrange(64), rng.randrange(64), rng.choice(((0.19, 0.28, 0.17), (0.28, 0.39, 0.21), (0.33, 0.43, 0.23), (0.2, 0.31, 0.2)))
        for j in range(rng.randint(1, 3)):
            moss.dot(x, (y + j) % 64, c)
    write(moss, "moss")
    rng, gravel = random.Random(2), Canvas(48, 48, (0.5, 0.5, 0.5))
    for _ in range(420):
        x, y, c = rng.randrange(48), rng.randrange(48), rng.choice(((0.6, 0.6, 0.6), (0.45, 0.46, 0.5), (0.53, 0.52, 0.5), (0.68, 0.67, 0.65)))
        gravel.dot(x, y, c)
        gravel.dot((x + 1) % 48, y, tuple(v * 0.92 for v in c))
    write(gravel, "gravel")

    fan = Canvas(32, 32, (0.9, 0.87, 0.78))
    for x, y in ((11, 12), (21, 19)):
        fan.disc(x, y, 3.2, (0.85, 0.27, 0.2))
        fan.stamp(x + 2, y - 3, ("..#", ".##", "##.", "##.", ".##", "..#"), (0.93, 0.45, 0.32))
        fan.dot(x - 2, y - 1, (0.1, 0.1, 0.12))
    for x in range(32):
        fan.dot(x, 26 + round(1.4 * math.sin(x * 0.7)), (0.35, 0.55, 0.65))
        fan.dot(x, 6 + round(1.4 * math.sin(x * 0.6 + 2)), (0.35, 0.55, 0.65))
    write(fan, "uchiwa")
    slip = Canvas(12, 40, (0.88, 0.85, 0.76))
    slip.rect(0, 0, 12, 7, (0.3, 0.46, 0.58))
    slip.stamp(4, 11, ("#", "#", "#.", "#", "#", "#", "#...#", ".###."), (0.2, 0.2, 0.26))
    slip.stamp(3, 23, ("..#..", "#####", "..#..", ".###.", "#.#.#", ".##.."), (0.2, 0.2, 0.26))
    write(slip, "slip")

    cloth = Canvas(24, 24, (0.17, 0.24, 0.42))
    for x, y in ((6, 6), (18, 18)):
        cloth.stamp(x - 3, y - 3, ("..#.#..", ".#####.", "..#.#..", ".#####.", "..#.#.."), (0.72, 0.72, 0.68))
    write(cloth, "cloth")

    waves = [(1, 2, 0.35, 0.3), (2, 3, 0.25, 1.1), (-1, 4, 0.22, 2.0), (3, 5, 0.12, 0.7), (-3, 4, 0.12, 2.9), (5, 6, 0.06, 1.7)]
    write_normal(f"{FOLDER}/ripples", 64, lambda x, y: 0.012 * sum(a * math.sin(2 * math.pi * (i * x + j * y) + p) for i, j, a, p in waves))


# ------------------------------ 家 ------------------------------

def shoji(m, x0, x1, z):
    """障子 1 枚。紙が両側から光って見える"""
    y0, y1 = FLOOR + 0.02, LINTEL
    block(m["paper"], x0 + 0.02, x1 - 0.02, y0 + 0.36, y1 - 0.03, z - 0.004, z + 0.004)
    block(m["panel"], x0 + 0.02, x1 - 0.02, y0 + 0.03, y0 + 0.36, z - 0.008, z + 0.008)
    for a, b, c, d in ((x0, x0 + 0.035, y0, y1), (x1 - 0.035, x1, y0, y1), (x0, x1, y0, y0 + 0.045), (x0, x1, y1 - 0.04, y1), (x0, x1, y0 + 0.35, y0 + 0.385)):
        block(m["frame"], a, b, c, d, z - 0.017, z + 0.017)
    for k in range(1, 4):
        x = x0 + (x1 - x0) * k / 4
        block(m["frame"], x - 0.006, x + 0.006, y0 + 0.36, y1, z - 0.012, z + 0.012)
    for k in range(1, 7):
        y = y0 + 0.385 + (y1 - y0 - 0.42) * k / 7
        block(m["frame"], x0, x1, y - 0.006, y + 0.006, z - 0.012, z + 0.012)


def build_house():
    x0, x1, z0, z1 = ROOM
    m = model("shell", "tatami", "boards", "wall", "ceiling")
    block(m["tatami"], x0, x1, FLOOR - 0.06, FLOOR, z0 + 0.06, z1)
    block(m["boards"], -SIDE, SIDE, FLOOR - 0.05, FLOOR - 0.01, 0.0, z0 - 0.06)
    block(m["wood"], -SIDE, SIDE, FLOOR - 0.14, FLOOR - 0.012, -0.03, 0.03)
    block(m["wood"], -SIDE, SIDE, FLOOR - 0.06, FLOOR + 0.004, z0 - 0.06, z0 + 0.06)
    block(m["ceiling"], x0, x1, CEILING, CEILING + 0.05, z0, z1)
    for i in range(9):
        x = x0 + (x1 - x0) * i / 8
        block(m["wood"], x - 0.015, x + 0.015, CEILING - 0.025, CEILING, z0, z1)
    # 左右と奥の壁。奥は、左がふすま、右が床の間
    for s in (-1, 1):
        a, b = sorted((s * x1, s * (x1 + 0.12)))
        block(m["wall"], a, b, FLOOR, CEILING, z0, z1)
    block(m["wall"], x0, x1, FLOOR, CEILING, z1 + 0.75, z1 + 0.85)
    block(m["wall"], x0, 0.98, LINTEL, CEILING, z1, z1 + 0.1)
    block(m["wall"], 2.62, x1, FLOOR, CEILING, z1, z1 + 0.75)
    block(m["wall"], 0.9, 0.98, FLOOR, CEILING, z1 + 0.02, z1 + 0.8)
    block(m["boards"], 0.98, 2.62, FLOOR, FLOOR + 0.12, z1, z1 + 0.76)
    block(m["wall"], 0.98, 2.62, 2.5, CEILING, z1, z1 + 0.06)
    # 外の左右の壁と腰板
    for s in (-1, 1):
        a, b = sorted((s * (x1 + 0.12), s * SIDE))
        block(m["wall"], a, b, FLOOR, 3.72, z0 - 0.02, z0 + 0.1)
        block(m["wood"], a, b, FLOOR, FLOOR + 0.75, z0 - 0.045, z0 - 0.02)
        for k in range(9):
            x = a + (b - a) * k / 8
            block(m["post"], x - 0.012, x + 0.012, FLOOR, FLOOR + 0.75, z0 - 0.06, z0 - 0.045)
        side0, side1 = sorted((s * SIDE, s * (SIDE - 0.12)))
        block(m["wall"], side0, side1, 0.3, 3.0, z0 - 0.02, 5.2)
        for x in (s * (x1 + 0.06), s * SIDE):
            block(m["post"], x - 0.06, x + 0.06, FLOOR, 3.7, z0 - 0.07, z0 + 0.06)
    # 部屋の柱・鴨居・長押・垂れ壁
    for x in (x0, x1):
        block(m["post"], x - 0.055, x + 0.055, FLOOR, CEILING, z0 - 0.055, z0 + 0.055)
        block(m["post"], x - 0.055, x + 0.055, FLOOR, CEILING, z1 - 0.055, z1 + 0.055)
    for x in (0.94, 2.62):
        block(m["post"], x - 0.05, x + 0.05, FLOOR, CEILING, z1 - 0.03, z1 + 0.05)
    block(m["post"], x0, x1, LINTEL, LINTEL + 0.06, z0 - 0.05, z0 + 0.05)
    block(m["post"], x0, 0.94, LINTEL, LINTEL + 0.06, z1 - 0.04, z1 + 0.04)
    block(m["wall"], x0, x1, LINTEL + 0.06, 3.72, z0 - 0.02, z0 + 0.02)
    for s in (-1, 1):
        block(m["post"], *sorted((s * x1, s * (x1 - 0.03))), LINTEL, LINTEL + 0.09, z0, z1)
    # 縁側の柱と桁、沓脱石
    for x in (-SIDE + 0.1, -1.95, 1.95, SIDE - 0.1):
        block(m["post"], x - 0.055, x + 0.055, 0.12, 2.86, -0.01, 0.1)
        block(m["stone"], x - 0.13, x + 0.13, 0.0, 0.13, -0.09, 0.17)
    block(m["post"], -SIDE - 0.1, SIDE + 0.1, 2.72, 2.88, -0.02, 0.1)
    for x in (-3.4, -0.9, 0.9, 3.4):
        block(m["post"], x - 0.05, x + 0.05, 0.12, FLOOR - 0.05, 0.05, 0.14)
        block(m["stone"], x - 0.11, x + 0.11, 0.0, 0.12, 0.0, 0.2)
    block(m["void"], -SIDE + 0.1, SIDE - 0.1, 0.0, FLOOR - 0.06, 0.55, 0.6)
    m.write()

    m = model("step_stone")
    lathe(m["stone"], (0, 0, 0), [(0.5, -0.05), (0.52, 0.14), (0.47, 0.2), (0.0, 0.215)], 11, False)
    m.write()

    m = model("shoji")
    shoji(m, -2.65, -1.78, z0 + 0.025)
    shoji(m, -2.6, -1.73, z0 - 0.02)
    shoji(m, 1.78, 2.65, z0 + 0.025)
    shoji(m, 1.73, 2.6, z0 - 0.02)
    m.write()
    m = model("fusuma", "art")
    for i in range(4):
        a = x0 + 0.055 + i * 0.89
        block(m["art"], a, a + 0.885, FLOOR + 0.01, LINTEL, z1 + 0.01 * (i % 2), z1 + 0.03 + 0.01 * (i % 2))
    m.write()

    # 瓦屋根。平らな面に、丸い瓦の列と段
    m = model("roof")
    left, right, columns = -SIDE - 0.55, SIDE + 0.55, 45
    top_z, front = 2.8, -0.95
    m["tile"].flat((left, eaves(front) + 0.06, front), (left, eaves(top_z) + 0.06, top_z), (right, eaves(top_z) + 0.06, top_z), (right, eaves(front) + 0.06, front))
    back = lambda z: eaves(2 * top_z - z)
    m["tile"].flat((right, eaves(front) + 0.06, 2 * top_z - front), (right, eaves(top_z) + 0.06, top_z), (left, eaves(top_z) + 0.06, top_z), (left, eaves(front) + 0.06, 2 * top_z - front))
    for i in range(columns + 1):
        x = left + (right - left) * i / columns
        tube(m["round"], (x, eaves(front) + 0.075, front), (x, eaves(top_z) + 0.075, top_z), 0.05, 0.05, 6)
        cap = Mesh()
        lathe(cap, (0, 0, 0), [(0.062, 0.0), (0.06, 0.02), (0.03, 0.02), (0.0, 0.028)], 10)
        place(m["cap"], cap, (x, eaves(front) + 0.065, front - 0.005), (-90, 0, 0))
    for k in range(1, 15):
        z = front + (top_z - front) * k / 15
        y = eaves(z)
        m["lip"].flat((right, y + 0.06, z), (left, y + 0.06, z), (left, y + 0.085, z - 0.004), (right, y + 0.085, z - 0.004))
        m["lip"].flat((left, y + 0.085, z - 0.004), (left, y + 0.105, z + 0.2), (right, y + 0.105, z + 0.2), (right, y + 0.085, z - 0.004))
    block(m["round"], left, right, eaves(top_z) + 0.04, eaves(top_z) + 0.3, top_z - 0.13, top_z + 0.13)
    for x in (left, right):
        block(m["cap"], x - 0.07, x + 0.07, eaves(top_z) + 0.02, eaves(top_z) + 0.5, top_z - 0.2, top_z + 0.2)
        s = 1 if x > 0 else -1
        gable = [(x - s * 0.5, 2.9, front + 1.0), (x - s * 0.5, 2.9, 2 * top_z - front - 1.0), (x - s * 0.5, eaves(top_z), top_z)]
        m["wall"].flat(*(gable if s < 0 else reversed(gable)))
        m["wall"].flat(*(gable if s > 0 else reversed(gable)))
    # 軒の裏と垂木
    m["under"].flat((left, eaves(front), front), (right, eaves(front), front), (right, eaves(1.0), 1.0), (left, eaves(1.0), 1.0))
    block(m["rafter"], left, right, eaves(front) - 0.04, eaves(front) + 0.05, front - 0.015, front + 0.02)
    for i in range(29):
        x = left + 0.1 + (right - left - 0.2) * i / 28
        m["rafter"].flat((x - 0.025, eaves(front) - 0.055, front + 0.03), (x + 0.025, eaves(front) - 0.055, front + 0.03), (x + 0.025, eaves(0.98) - 0.055, 0.98), (x - 0.025, eaves(0.98) - 0.055, 0.98))
        for s in (-1, 1):
            side = [(x + s * 0.025, eaves(front) - 0.055, front + 0.03), (x + s * 0.025, eaves(front), front + 0.03), (x + s * 0.025, eaves(0.98), 0.98), (x + s * 0.025, eaves(0.98) - 0.055, 0.98)]
            m["rafter"].flat(*(side if s > 0 else reversed(side)))
        m["rafter"].flat((x + 0.025, eaves(front) - 0.055, front + 0.03), (x - 0.025, eaves(front) - 0.055, front + 0.03), (x - 0.025, eaves(front), front + 0.03), (x + 0.025, eaves(front), front + 0.03))
    m.write()


# ------------------------------ 部屋の中 ------------------------------

def build_room():
    m = model("low_table")
    lathe(m["wood"], (0, 0.31, 0), [(0.0, 0.0), (0.46, 0.0), (0.48, 0.015), (0.47, 0.035), (0.0, 0.035)], 26)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        tube(m["wood"], (math.cos(a) * 0.36, 0, math.sin(a) * 0.36), (math.cos(a) * 0.32, 0.31, math.sin(a) * 0.32), 0.02, 0.03, 6)
    m.write()
    m = model("tea_set")
    lathe(m["tray"], (0, 0, 0), [(0.0, 0.0), (0.16, 0.0), (0.175, 0.018), (0.165, 0.018), (0.155, 0.006), (0.0, 0.006)], 18)
    lathe(m["pot"], (-0.05, 0.006, 0.02), [(0.0, 0.0), (0.04, 0.0), (0.062, 0.035), (0.045, 0.075), (0.02, 0.085), (0.012, 0.1), (0.0, 0.102)], 12)
    tube(m["pot"], (0.0, 0.045, -0.01), (0.045, 0.075, -0.035), 0.012, 0.008, 6)
    tube(m["pot"], (-0.07, 0.05, 0.07), (-0.095, 0.06, 0.14), 0.011, 0.014, 6)
    for x, z in ((0.08, 0.06), (0.06, -0.09)):
        lathe(m["cup"], (x, 0.006, z), [(0.0, 0.0), (0.022, 0.0), (0.032, 0.05), (0.028, 0.05), (0.024, 0.036)], 10)
        lathe(m["tea"], (x, 0.006, z), [(0.028, 0.038), (0.0, 0.039)], 10)
    m.write()
    m = model("orange_bowl")
    lathe(m["bowl"], (0, 0, 0), [(0.0, 0.0), (0.05, 0.0), (0.05, 0.015), (0.11, 0.06), (0.1, 0.06), (0.04, 0.022), (0.0, 0.022)], 14)
    for x, y, z in ((0.04, 0.055, 0.02), (-0.04, 0.055, 0.025), (0.0, 0.055, -0.045), (0.0, 0.1, 0.0)):
        cushion(m["fruit"], (x, y, z), (0.075, 0.062, 0.075), 0.95, 10, 7)
    m.write()

    m = model("floor_cushion", "cloth")
    cushion(m["cloth"], (0, 0.045, 0), (0.56, 0.09, 0.56), 0.35, 20, 7)
    for x in (-0.25, 0.25):
        for z in (-0.25, 0.25):
            tube(m["tassel"], (x, 0.045, z), (x * 1.22, 0.012, z * 1.22), 0.012, 0.006, 4)
    m.write()

    # 首を振る扇風機。羽根は Z の軸で回り、正面は -Z
    m = model("fan_stand")
    lathe(m["body"], (0, 0, 0), [(0.0, 0.0), (0.15, 0.0), (0.15, 0.03), (0.05, 0.055), (0.0, 0.055)], 16)
    tube(m["steel"], (0, 0.05, 0), (0, 0.56, 0), 0.016, 0.014, 8)
    for k, part in enumerate(("steel", "steel", "red")):
        block(m[part], -0.045 + k * 0.035, -0.022 + k * 0.035, 0.035, 0.06, -0.135, -0.11)
    m.write()
    m = model("fan_head")
    back = Mesh()
    lathe(back, (0, 0, 0), [(0.0, -0.09), (0.045, -0.08), (0.06, 0.0), (0.05, 0.05), (0.0, 0.05)], 12)
    place(m["body"], back, (0, 0, 0.06), (-90, 0, 0))
    for z, r in ((-0.075, 0.1), (-0.06, 0.155), (-0.02, 0.18), (0.02, 0.17)):
        path_tube(m["steel"], [(math.cos(a) * r, math.sin(a) * r, z) for a in (2 * math.pi * i / 20 for i in range(21))], 0.005, 4)
    for k in range(16):
        a = 2 * math.pi * k / 16
        c, s = math.cos(a), math.sin(a)
        path_tube(m["steel"], [(c * 0.03, s * 0.03, -0.082), (c * 0.1, s * 0.1, -0.075), (c * 0.155, s * 0.155, -0.06), (c * 0.18, s * 0.18, -0.02), (c * 0.17, s * 0.17, 0.02), (c * 0.05, s * 0.05, 0.05)], 0.0028, 3)
    hub = Mesh()
    lathe(hub, (0, 0, 0), [(0.035, 0.0), (0.03, 0.01), (0.0, 0.012)], 10)
    place(m["body"], hub, (0, 0, -0.08), (-90, 0, 0))
    m.write()
    m = model("fan_blades")
    for k in range(3):
        blade = Mesh()
        sheet(blade, lambda u, v: (0.02 + 0.13 * u, (v - 0.5) * (0.05 + 0.13 * math.sin(math.pi * min(u * 0.75 + 0.1, 1.0))), -0.02 + 0.035 * (v - 0.5)), 4, 3, True)
        place(m["blade"], blade, (0, 0, 0), (0, 0, 120 * k))
    m.write()

    # 行灯
    m = model("andon")
    for x in (-0.13, 0.115):
        for z in (-0.13, 0.115):
            block(m["frame"], x, x + 0.015, 0.0, 0.56, z, z + 0.015)
    for y in (0.08, 0.2, 0.32, 0.44, 0.54):
        for s in (-1, 1):
            a, b = sorted((s * 0.13, s * 0.118))
            block(m["frame"], a, b, y, y + 0.01, -0.13, 0.13)
            block(m["frame"], -0.13, 0.13, y, y + 0.01, a, b)
    block(m["paper"], -0.115, 0.115, 0.085, 0.545, -0.115, 0.115)
    path_tube(m["frame"], [(-0.1, 0.55, 0), (-0.08, 0.64, 0), (0.08, 0.64, 0), (0.1, 0.55, 0)], 0.008, 5)
    m.write()

    # つり下げた四角い笠の灯り
    m = model("pendant")
    tube(m["dark"], (0, 0.18, 0), (0, 0.78, 0), 0.007, 0.007, 4)
    corner = lambda r, y: [(r, y, -r), (r, y, r), (-r, y, r), (-r, y, -r)]
    low, high = corner(0.27, 0.0), corner(0.1, 0.17)
    for i in range(4):
        k = (i + 1) % 4
        m["paper"].flat(low[k], low[i], high[i], high[k])
        m["paper"].flat(high[k], high[i], low[i], low[k])
        tube(m["frame"], low[i], low[k], 0.011, 0.011, 4)
        tube(m["frame"], high[i], high[k], 0.009, 0.009, 4)
        tube(m["frame"], low[i], high[i], 0.009, 0.009, 4)
    lathe(m["bulb"], (0, 0.03, 0), [(0.0, -0.03), (0.04, 0.0), (0.04, 0.05), (0.0, 0.09)], 9)
    m.write()

    m = model("scroll", "art")
    m["art"].flat((0.225, 0.0, 0), (-0.225, 0.0, 0), (-0.225, 1.3, 0), (0.225, 1.3, 0))
    for y in (0.0, 1.3):
        tube(m["wood"], (-0.26, y, 0), (0.26, y, 0), 0.014, 0.014, 6)
    m.write()
    # 花入れ。すすきと、ききょう
    m, rng = model("vase"), random.Random(5)
    lathe(m["pot"], (0, 0, 0), [(0.0, 0.0), (0.06, 0.0), (0.09, 0.08), (0.075, 0.15), (0.035, 0.19), (0.045, 0.215), (0.03, 0.2)], 14)
    for k in range(9):
        a, h = 2.4 * k, rng.uniform(0.35, 0.6)
        tip = (math.cos(a) * 0.17, 0.2 + h, math.sin(a) * 0.12)
        path_tube(m["stem"], [(0, 0.18, 0), (tip[0] * 0.35, 0.2 + h * 0.6, tip[2] * 0.35), tip], 0.004, 4)
        if k % 3 == 0:
            for j in range(5):
                b = 2 * math.pi * j / 5
                leaf(m["flower"], tip, add(tip, (math.cos(b) * 0.045, 0.015, math.sin(b) * 0.045)), 0.035, 0.0, 0.2, 2)
        else:
            for j in range(8):
                b = 2.4 * j
                leaf(m["plume"], add(tip, (0, -0.1 + j * 0.02, 0)), add(tip, (math.cos(b) * 0.04 + tip[0] * 0.2, 0.0 + j * 0.02, math.sin(b) * 0.04)), 0.014, 0.015, 0.1, 2)
        leaf(m["leaf"], (0, 0.2, 0), (math.cos(a + 1) * 0.16, 0.2 + h * 0.5, math.sin(a + 1) * 0.13), 0.028, 0.06, 0.2, 3)
    m.write()

    # 低い箪笥と、上の小物。正面は +X
    m = model("chest")
    block(m["wood"], 0.0, 0.38, 0.04, 0.72, -0.5, 0.5)
    for row in range(3):
        for k in range(2):
            z = -0.485 + k * 0.49
            block(m["drawer"], 0.38, 0.392, 0.07 + row * 0.215, 0.265 + row * 0.215, z, z + 0.48)
            tube(m["iron"], (0.4, 0.165 + row * 0.215, z + 0.19), (0.4, 0.165 + row * 0.215, z + 0.29), 0.008, 0.008, 5)
    cushion(m["cat_a"], (0.2, 0.79, 0.3), (0.12, 0.14, 0.12), 0.85, 12, 8)
    cushion(m["cat_a"], (0.21, 0.885, 0.3), (0.1, 0.09, 0.1), 0.95, 10, 7)
    for s in (-1, 1):
        lathe(m["cat_a"], (0.2, 0.92, 0.3 + s * 0.03), [(0.018, 0.0), (0.0, 0.032)], 4, False)
    tube(m["cat_a"], (0.24, 0.83, 0.35), (0.25, 0.95, 0.355), 0.018, 0.02, 6)
    block(m["red"], 0.15, 0.262, 0.842, 0.852, 0.25, 0.35)
    for k, part in enumerate(("red", "blue", "cat_a")):
        block(m[part], 0.08, 0.28, 0.72 + k * 0.026, 0.744 + k * 0.026, -0.36, -0.1)
    m.write()


# ------------------------------ 縁側の小物 ------------------------------

def build_engawa_props():
    m, rng = model("watermelon"), random.Random(7)
    lathe(m["tray"], (0, 0, 0), [(0.0, 0.0), (0.2, 0.0), (0.24, 0.022), (0.23, 0.022), (0.19, 0.008), (0.0, 0.008)], 20)
    for x, z, r in ((-0.09, 0.03, 20), (0.05, 0.07, -35), (0.1, -0.06, 70)):
        piece = Model(FOLDER, "piece")
        arc = [(math.cos(a), math.sin(a)) for a in (math.pi * i / 12 for i in range(13))]
        for part, ro, ri, half in (("rind", 0.12, 0.112, 0.028), ("white", 0.112, 0.103, 0.0278), ("red", 0.103, 0.0, 0.0276)):
            # 弧を下にして立てた、半円の切り身
            for (c0, s0), (c1, s1) in zip(arc, arc[1:]):
                for side in (-1, 1):
                    quad = [(c0 * ri, 0.12 - s0 * ri, side * half), (c0 * ro, 0.12 - s0 * ro, side * half), (c1 * ro, 0.12 - s1 * ro, side * half), (c1 * ri, 0.12 - s1 * ri, side * half)]
                    quad = quad[1:3] + [quad[0]] if ri == 0 else quad
                    piece[part].flat(*(reversed(quad) if side > 0 else quad))
                if part == "rind":
                    piece[part].flat((c0 * ro, 0.12 - s0 * ro, -half), (c0 * ro, 0.12 - s0 * ro, half), (c1 * ro, 0.12 - s1 * ro, half), (c1 * ro, 0.12 - s1 * ro, -half))
            if part != "rind":
                block(piece[part], -ro, -max(ri, 0.0), 0.119, 0.1205, -half, half)
                block(piece[part], max(ri, 0.0), ro, 0.119, 0.1205, -half, half)
        for k in range(9):
            a, d = math.pi * (0.15 + 0.7 * rng.random()), rng.uniform(0.035, 0.085)
            for side in (-1, 1):
                block(piece["seed"], math.cos(a) * d - 0.003, math.cos(a) * d + 0.003, 0.12 - math.sin(a) * d - 0.005, 0.12 - math.sin(a) * d + 0.005, *sorted((side * 0.0276, side * 0.0295)))
        for part, mesh in piece.parts.items():
            place(m[part], mesh, (x, 0.012, z), (-14, r, 0))
    m.write()

    # 蚊取り線香の豚。口は -Z
    m = model("pig")
    body, snout, inside = Mesh(), Mesh(), Mesh()
    lathe(body, (0, 0, 0), [(0.05, -0.15), (0.075, -0.148), (0.098, -0.1), (0.108, 0.0), (0.098, 0.09), (0.05, 0.135), (0.0, 0.14)], 16)
    lathe(inside, (0, 0, 0), [(0.075, -0.149), (0.052, -0.149), (0.05, -0.05), (0.0, -0.05)][::-1], 16)
    place(m["china"], body, (0, 0.135, 0), (90, 0, 0))
    place(m["dark"], inside, (0, 0.135, 0), (90, 0, 0))
    rim = [(math.cos(a) * 0.062, 0.135 + math.sin(a) * 0.062, -0.152) for a in (2 * math.pi * i / 18 for i in range(19))]
    path_tube(m["pink"], rim, 0.013, 6)
    for s in (-1, 1):
        for z in (-0.075, 0.075):
            tube(m["china"], (s * 0.055, 0.0, z), (s * 0.055, 0.06, z), 0.022, 0.026, 7)
        ear = Mesh()
        lathe(ear, (0, 0, 0), [(0.025, 0.0), (0.0, 0.05)], 5, False)
        place(m["china"], ear, (s * 0.06, 0.215, -0.09), (-25, 0, -s * 28))
        cushion(m["dark"], (s * 0.045, 0.218, -0.13), (0.014, 0.018, 0.012), 1.0, 6, 4)
        cushion(m["pink"], (s * 0.078, 0.18, -0.122), (0.026, 0.02, 0.016), 1.0, 6, 4)
    path_tube(m["china"], [(0, 0.17, 0.135), (0.02, 0.19, 0.155), (0.0, 0.205, 0.16), (-0.015, 0.19, 0.165)], 0.007, 5)
    path_tube(m["string"], [(0, 0.24, -0.05), (0.0, 0.3, -0.02), (0.0, 0.3, 0.03), (0, 0.24, 0.05)], 0.004, 4)
    coil = [(math.cos(a) * (0.012 + 0.0035 * a), 0.135 + math.sin(a) * (0.012 + 0.0035 * a), -0.07) for a in (0.5 * i for i in range(22))]
    path_tube(m["coil"], coil, 0.005, 4)
    cushion(m["ember"], coil[-1], (0.012, 0.012, 0.012), 1.0, 6, 4)
    m.write()

    m = model("ramune")
    lathe(m["glass"], (0, 0, 0), [(0.0, 0.0), (0.029, 0.0), (0.031, 0.09), (0.018, 0.125), (0.023, 0.15), (0.016, 0.182)], 10)
    lathe(m["cap"], (0, 0, 0), [(0.019, 0.18), (0.019, 0.205), (0.0, 0.205)], 10)
    lathe(m["label"], (0, 0, 0), [(0.0315, 0.028), (0.0318, 0.078)], 10)
    m.write()

    m = model("uchiwa", "art")
    disc(m["art"], (0, 0.012, 0), 0.135, 20, 0.94)
    lathe(m["rim"], (0, 0, 0), [(0.0, 0.004), (0.137, 0.004), (0.137, 0.011)], 20)
    block(m["rim"], -0.011, 0.011, 0.004, 0.016, -0.3, -0.11)
    m.write()

    # 下駄
    m = model("geta")
    for x, r in ((-0.075, 6), (0.08, -9)):
        shoe = Model(FOLDER, "shoe")
        cushion(shoe["wood"], (0, 0.055, 0), (0.095, 0.026, 0.235), 0.35, 16, 5)
        for z in (-0.055, 0.045):
            block(shoe["wood"], -0.042, 0.042, 0.0, 0.05, z - 0.011, z + 0.011)
        for s in (-1, 1):
            path_tube(shoe["strap"], [(0, 0.066, 0.06), (s * 0.022, 0.095, 0.03), (s * 0.04, 0.068, -0.035)], 0.007, 5)
        for part, mesh in shoe.parts.items():
            place(m[part], mesh, (x, 0, 0), (0, r, 0))
    m.write()

    # 風鈴。ひもの上の端が原点
    m = model("wind_bell")
    tube(m["string"], (0, 0, 0), (0, -0.12, 0), 0.0025, 0.0025, 4)
    lathe(m["glass"], (0, -0.12, 0), [(0.05, -0.085), (0.057, -0.05), (0.048, -0.015), (0.02, 0.0), (0.0, 0.002)], 14)
    lathe(m["glass"], (0, -0.12, 0), [(0.0, -0.002), (0.045, -0.018), (0.053, -0.05), (0.047, -0.084)][::-1], 14)
    for a in (0.6, 2.6, 4.7):
        fish = Mesh()
        cushion(fish, (0, 0, 0), (0.032, 0.02, 0.008), 1.0, 8, 5)
        fish.flat((-0.013, 0.0, 0.003), (-0.03, 0.012, 0.003), (-0.03, -0.012, 0.003))
        place(m["fish"], fish, (math.cos(a) * 0.055, -0.168, -math.sin(a) * 0.055), (0, math.degrees(a) + 90, 0))
    m.write()
    m = model("wind_slip", "art")
    tube(m["string"], (0, 0, 0), (0, -0.13, 0), 0.0025, 0.0025, 4)
    lathe(m["clapper"], (0, -0.045, 0), [(0.0, -0.008), (0.012, 0.0), (0.0, 0.008)], 7)
    for side in (1, -1):
        m["art"].flat(*[(x * side, y, -0.001 * side) for x, y in ((0.032, -0.33), (-0.032, -0.33), (-0.032, -0.12), (0.032, -0.12))])
    m.write()

    # 半分巻き上げたすだれ。上の端が原点
    m = model("blind", "reed")
    block(m["reed"], -0.95, 0.95, -0.78, 0.0, -0.006, 0.006)
    roll = Mesh()
    lathe(roll, (0, 0, 0), [(0.0, -0.95), (0.055, -0.95), (0.055, 0.95), (0.0, 0.95)], 10)
    place(m["roll"], roll, (0, -0.81, 0.02), (0, 0, 90))
    for x in (-0.6, 0.0, 0.6):
        block(m["tie"], x - 0.01, x + 0.01, -0.86, 0.0, -0.014, -0.007)
        path_tube(m["tie"], [(x, -0.75, -0.035), (x, -0.87, -0.03), (x, -0.87, 0.05), (x, -0.76, 0.06)], 0.006, 4)
    block(m["roll"], -0.98, 0.98, -0.01, 0.03, -0.015, 0.015)
    m.write()


# ------------------------------ 庭 ------------------------------

def rock(mesh, center, size, rng, flat=0.62):
    piece = Mesh()
    lathe(piece, (0, 0, 0), [(size * r * rng.uniform(0.88, 1.12), size * flat * y) for r, y in ((0.85, -0.5), (1.0, 0.1), (0.78, 0.62), (0.35, 0.88), (0.0, 0.92))], 8, False)
    place(mesh, piece, center, (rng.uniform(-8, 8), rng.uniform(0, 90), rng.uniform(-8, 8)), (1.0, 1.0, rng.uniform(0.7, 1.0)))


def build_garden():
    px, pz, pw, pd = POND
    m, rng = model("ground", "moss", "gravel"), random.Random(3)
    # 池の所を空けた地面。池の縁から外の枠へ、輪でつなぐ
    count = 48
    rings = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s, r = math.cos(a), math.sin(a), shore(a)
        reach = min((11.0 - px * (1 if c > 0 else -1)) / max(abs(c), 1e-6), (((0.55 - pz) if s > 0 else (pz - FENCE + 1.2)) / max(abs(s), 1e-6)))
        rings.append(((px + c * pw * r, -0.1, pz + s * pd * r), (px + c * pw * r * 1.04, 0.0, pz + s * pd * r * 1.04), (px + c * reach, 0.0, pz + s * reach)))
    for a, b in zip(rings, rings[1:] + rings[:1]):
        m["bank"].flat(b[0], b[1], a[1], a[0])
        m["moss"].flat(b[1], b[2], a[2], a[1])
    for x0, x1, z0, z1 in ((-11, 11, 0.55, 9),):
        m["moss"].flat((x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0))
    # 雨落ちの砂利
    m["gravel"].flat((-SIDE - 0.6, 0.012, -1.15), (-SIDE - 0.6, 0.012, -0.62), (SIDE + 0.6, 0.012, -0.62), (SIDE + 0.6, 0.012, -1.15))
    for x in range(-14, 15):
        for z in (-1.18, -0.59):
            rock(m["pebble"], (x * 0.4 + rng.uniform(-0.05, 0.05), 0.01, z), rng.uniform(0.07, 0.1), rng)
    m.write()

    m = model("pond", "water")
    m["water"].flat(*[(px + math.cos(a) * pw * 1.05 * shore(a), -0.07, pz + math.sin(a) * pd * 1.05 * shore(a)) for a in (-2 * math.pi * k / 32 for k in range(32))])
    m.write()

    m, rng = model("rocks"), random.Random(21)
    for k in range(25):
        a = 2 * math.pi * k / 25 + rng.uniform(-0.06, 0.06)
        r = shore(a) * 1.06
        size = rng.choice((0.13, 0.17, 0.21, 0.3))
        rock(m["stone" if k % 3 else "stone_dark"], (px + math.cos(a) * pw * r, 0.02, pz + math.sin(a) * pd * r), size, rng)
    for x, z, size in ((-3.9, -5.6, 0.5), (-4.6, -5.0, 0.34), (4.9, -5.6, 0.62), (5.6, -4.9, 0.4), (-6.0, -1.8, 0.36), (0.4, -6.9, 0.42)):
        rock(m["stone_dark" if size > 0.45 else "stone"], (x, 0.08, z), size, rng, 0.75)
    # 飛び石
    for x, z, r in ((0.05, -1.35, 0.27), (-0.3, -2.0, 0.25), (-0.15, -2.68, 0.28), (-0.6, -3.3, 0.25), (-0.45, -4.0, 0.27), (-0.95, -4.62, 0.25), (-0.85, -5.35, 0.28), (-1.3, -6.0, 0.25), (-1.25, -6.75, 0.27)):
        slab = Mesh()
        lathe(slab, (0, 0, 0), [(r, -0.03), (r * 1.02, 0.035), (r * 0.9, 0.055), (0.0, 0.06)], 9, False)
        place(m["slab"], slab, (x, 0, z), (0, rng.uniform(0, 90), 0), (1.0, 1.0, rng.uniform(0.75, 1.0)))
    m.write()

    # 雪見の灯籠
    m = model("stone_lantern")
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        path_tube(m["stone"], [(math.cos(a) * 0.3, 0.0, math.sin(a) * 0.3), (math.cos(a) * 0.29, 0.22, math.sin(a) * 0.29), (math.cos(a) * 0.17, 0.36, math.sin(a) * 0.17)], 0.055, 6, 0.07)
    lathe(m["stone"], (0, 0.34, 0), [(0.0, 0.0), (0.24, 0.0), (0.27, 0.05), (0.24, 0.09), (0.0, 0.09)], 6, False)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6 - math.pi / 6
        tube(m["stone"], (math.cos(a) * 0.17, 0.43, -math.sin(a) * 0.17), (math.cos(a) * 0.17, 0.66, -math.sin(a) * 0.17), 0.026, 0.026, 5)
    lathe(m["glow"], (0, 0.43, 0), [(0.13, 0.0), (0.13, 0.23)], 6, False)
    lathe(m["stone"], (0, 0.66, 0), [(0.0, -0.01), (0.2, 0.0), (0.44, 0.02), (0.42, 0.07), (0.2, 0.17), (0.08, 0.21), (0.0, 0.21)], 6, False)
    lathe(m["moss"], (0, 0.66, 0), [(0.3, 0.128), (0.2, 0.178), (0.0, 0.21)], 6, False)
    lathe(m["stone"], (0, 0.86, 0), [(0.05, 0.0), (0.075, 0.05), (0.045, 0.1), (0.0, 0.14)], 8)
    m.write()

    # 睡蓮
    m, rng = model("lilies"), random.Random(4)
    for k in range(13):
        a, r = 2.4 * k, 0.2 + 0.75 * math.sqrt(k / 13) * rng.uniform(0.8, 1.0)
        x, z, size = px + math.cos(a) * pw * r * 0.8, pz + math.sin(a) * pd * r * 0.8, rng.uniform(0.09, 0.15)
        turn = rng.uniform(0, 6)
        m["leaf" if k % 3 else "leaf_dark"].flat((x, -0.058, z), *[(x + math.cos(-b + turn) * size, -0.058 + 0.001 * k, z + math.sin(-b + turn) * size) for b in (0.35 + 5.6 * i / 11 for i in range(12))])
        if k in (2, 7, 10):
            for ring, (n, reach, rise) in enumerate(((7, 0.075, 0.03), (6, 0.05, 0.055))):
                for i in range(n):
                    b = 2 * math.pi * (i + ring * 0.5) / n
                    leaf(m["flower"], (x, -0.05, z), (x + math.cos(b) * reach, -0.05 + rise, z + math.sin(b) * reach), 0.035, 0.0, 0.3, 2)
            lathe(m["center"], (x, -0.03, z), [(0.014, 0.0), (0.0, 0.016)], 6)
    m.write()

    # 竹筒から池へ落ちる水
    m = model("bamboo_spout")
    tube(m["bamboo"], (0, 0, 0), (0, 0.62, 0), 0.045, 0.042, 8)
    tube(m["bamboo"], (0.06, 0.5, 0), (-0.4, 0.4, 0), 0.03, 0.028, 8)
    for y in (0.2, 0.42):
        lathe(m["joint"], (0, y, 0), [(0.047, -0.006), (0.05, 0.0), (0.047, 0.006)], 8)
    path_tube(m["water"], [(-0.4, 0.4, 0), (-0.44, 0.34, 0), (-0.46, 0.2, 0), (-0.47, -0.08, 0)], 0.011, 5, 0.007)
    m.write()

    # 竹垣
    m = model("fence", "bamboo")
    for x0, x1, z0, z1 in ((-9.5, 9.5, FENCE - 0.03, FENCE + 0.03), (-9.53, -9.47, FENCE, 1.0), (9.47, 9.53, FENCE, 1.0)):
        block(m["bamboo"], x0, x1, 0.05, 1.22, z0, z1)
    for y in (0.3, 0.75, 1.14):
        tube(m["pole"], (-9.5, y, FENCE + 0.055), (9.5, y, FENCE + 0.055), 0.026, 0.026, 6)
        for x in (-9.445, 9.445):
            tube(m["pole"], (x, y, FENCE), (x, y, 1.0), 0.026, 0.026, 6)
        for k in range(15):
            block(m["knot"], -9.1 + k * 1.3 - 0.02, -9.1 + k * 1.3 + 0.02, y - 0.035, y + 0.035, FENCE + 0.05, FENCE + 0.09)
    tube(m["pole"], (-9.55, 1.24, FENCE), (9.55, 1.24, FENCE), 0.045, 0.045, 7)
    m.write()

    # あじさい
    for n, seed in enumerate((3, 8)):
        m, rng = model(f"hydrangea_{n}"), random.Random(seed)
        for k in range(70):
            a, up = 2.4 * k, rng.uniform(0.05, 1.0)
            r = 0.52 * math.sqrt(max(1 - up * up * 0.75, 0.05))
            p = (math.cos(a) * r, 0.12 + 0.62 * up, math.sin(a) * r)
            leaf(m["leaf" if k % 3 else "leaf_dark"], (p[0] * 0.72, p[1] - 0.04, p[2] * 0.72), (p[0] * 1.2, p[1] + 0.02, p[2] * 1.2), 0.15, 0.06, 0.15, 2)
        for k in range(11):
            a, up = 2.4 * k + 0.7, 0.35 + 0.62 * (k + 1) / 11
            r = 0.55 * math.sqrt(max(1 - up * up * 0.8, 0.02))
            c = (math.cos(a) * r, 0.16 + 0.64 * up, math.sin(a) * r)
            cushion(m["core"], c, (0.17, 0.13, 0.17), 0.95, 6, 4)
            for j in range(20):
                b, v = 2.4 * j, 1 - 1.35 * (j + 0.5) / 20
                f = math.sqrt(max(1 - v * v, 0.0))
                out = (math.cos(b) * f, v, math.sin(b) * f)
                right = normalize(cross(out, (0.0, 1.0, 0.0) if f > 0.1 else (0.0, 0.0, 1.0)))
                up = cross(right, out)
                petals = [add(c, add((out[0] * 0.095, out[1] * 0.075, out[2] * 0.095), add(mul(right, 0.03 * math.cos(g + j)), mul(up, 0.03 * math.sin(g + j))))) for g in (math.pi * 1.5, math.pi, math.pi / 2, 0.0)]
                m[("flower", "flower_b")[j % 3 == 0]].flat(*petals)
        m.write()

    # 支柱に巻いた朝顔の鉢
    m, rng = model("morning_glory"), random.Random(6)
    top = pot(m, 0.15, 0.24)
    poles = [(math.cos(a) * 0.12, math.sin(a) * 0.12) for a in (2 * math.pi * k / 4 + 0.4 for k in range(4))]
    for x, z in poles:
        tube(m["pole"], (x, 0.1, z), (x * 1.15, 1.25, z * 1.15), 0.007, 0.007, 5)
    for y in (0.5, 0.82, 1.12):
        path_tube(m["pole"], [(math.cos(a) * 0.132, y, math.sin(a) * 0.132) for a in (2 * math.pi * i / 16 for i in range(17))], 0.005, 4)
    vine(m, rng, [(math.cos(i * 0.7) * 0.14, top + i * 0.037, math.sin(i * 0.7) * 0.14) for i in range(27)], 0.085, 0.062)
    for k in range(9):
        a, y = 2.4 * k, 0.36 + 0.09 * k
        bell = Mesh()
        lathe(bell, (0, 0, 0), [(0.0, 0.0), (0.008, 0.0), (0.018, 0.035), (0.052, 0.055)], 10)
        lathe(bell, (0, 0, 0), [(0.052, 0.056), (0.018, 0.038), (0.0, 0.02)], 10)
        place(m[("flower", "flower_b", "flower_c")[k % 3]], bell, (math.cos(a) * 0.17, y, math.sin(a) * 0.17), (62, 90 - math.degrees(a), 0))
        lathe(m["center"], (math.cos(a) * 0.2, y + 0.012, math.sin(a) * 0.2), [(0.0, 0.0), (0.012, 0.006), (0.0, 0.012)], 6)
    m.write()

    # 松。枝の先に、平らな葉の塊
    m, rng = model("pine"), random.Random(14)
    trunk = [(0, -0.1, 0), (0.12, 0.7, 0.05), (-0.12, 1.4, 0.02), (0.18, 2.1, -0.06), (0.02, 2.8, 0.0)]
    path_tube(m["bark"], trunk, 0.13, 8, 0.05)
    for x, y, z, w in ((0.85, 1.35, 0.1, 1.0), (-0.95, 1.75, -0.1, 1.1), (0.9, 2.25, -0.25, 0.95), (-0.6, 2.6, 0.2, 0.85), (0.1, 3.05, 0.0, 0.9), (0.25, 2.0, 0.65, 0.7), (-0.2, 2.25, -0.7, 0.75)):
        path_tube(m["bark"], [(0, y - 0.35, 0), (x * 0.55, y - 0.18, z * 0.55), (x, y - 0.05, z)], 0.04, 6, 0.02)
        for k in range(46):
            a, r = 2.4 * k, w * 0.5 * math.sqrt((k + 0.5) / 46)
            p = (x + math.cos(a) * r, y + 0.1 * (1 - (r / (w * 0.5)) ** 2), z + math.sin(a) * r * 0.8)
            for j in range(3):
                b = a + 2.1 * j
                thin_leaf(m["leaf" if (k + j) % 3 else "leaf_dark"], p, add(p, (math.cos(b) * 0.09, 0.11, math.sin(b) * 0.09)), 0.032)
    m.write()

    # 竹。葉は細く、少し垂れる
    m, rng = model("bamboo_grove"), random.Random(17)
    for k in range(17):
        x, z, h, lean = rng.uniform(-1.6, 1.6), rng.uniform(-0.7, 0.7), rng.uniform(4.2, 6.4), rng.uniform(-0.5, 0.5)
        at = lambda t, x=x, z=z, h=h, lean=lean: (x + lean * t * t, h * t, z + 0.2 * lean * t * t)
        path_tube(m["culm" if k % 3 else "culm_dark"], [at(i / 6) for i in range(7)], 0.042, 6, 0.014)
        for i in range(1, 12):
            lathe(m["joint"], at(i / 12), [(0.047 - 0.0022 * i, -0.008), (0.047 - 0.0022 * i, 0.008)], 5, False)
        for i in range(17):
            p, a = at(0.4 + 0.6 * i / 16), 2.4 * i + k
            tip = add(p, (math.cos(a) * 0.45, 0.1, math.sin(a) * 0.45))
            thin_leaf(m["culm_dark"], p, tip, 0.016)
            for j in range(4):
                b = a + (j - 1.5) * 0.55
                q = tuple(u + (v - u) * (0.5 + 0.17 * j) for u, v in zip(p, tip))
                thin_leaf(m["leaf" if (i + j) % 3 else "leaf_dark"], q, add(q, (math.cos(b) * 0.24, -0.1, math.sin(b) * 0.24)), 0.05, 0.05)
    m.write()

    # 草とシダ
    m, rng = model("grass"), random.Random(6)
    for k in range(20):
        a, r, h = rng.uniform(0, 6.28), rng.uniform(0, 0.12), rng.uniform(0.2, 0.46)
        x, z = math.cos(a) * r, math.sin(a) * r
        leaf(m["leaf" if k % 3 else "leaf_dark"], (x, 0, z), (x + math.cos(a) * h * 0.5, h, z + math.sin(a) * h * 0.5), 0.024, 0.07, 0.2, 3)
    m.write()
    m = model("fern")
    fern(m, random.Random(8), 0.02, 0.48, 11, 0.35)
    m.write()
    m, rng = model("shrubs"), random.Random(30)
    for x, z, size in ((-7.8, -6.8, 0.7), (-6.9, -7.3, 0.55), (-5.4, -7.2, 0.62), (-2.9, -7.4, 0.5), (1.6, -7.4, 0.6), (3.2, -7.3, 0.5), (6.3, -7.0, 0.72), (7.6, -6.2, 0.6), (8.2, -3.4, 0.65), (-8.3, -3.2, 0.7), (-8.4, -0.8, 0.55), (8.3, -1.0, 0.6)):
        for k in range(75):
            up = 1 - 1.15 * (k + 0.5) / 75
            a, f = 2.4 * k, math.sqrt(max(1 - up * up, 0.0))
            p = (x + math.cos(a) * f * size, size * (0.42 + 0.62 * up), z + math.sin(a) * f * size)
            thin_leaf(m["leaf" if k % 3 else "leaf_dark"], p, add(p, (math.cos(a) * 0.14, 0.09 + 0.05 * up, math.sin(a) * 0.14)), 0.13, 0.03)
        cushion(m["leaf_dark"], (x, size * 0.42, z), (size * 1.9, size * 1.2, size * 1.9), 0.95, 10, 6)
    m.write()


def build_far():
    """竹垣の向こうの、町の灯りと山"""
    m, rng = model("hills"), random.Random(5)
    for part, z, low, high, seed in (("near", -190, 3.0, 15.0, 2.0), ("middle", -330, 14.0, 40.0, 9.0), ("far", -520, 34.0, 82.0, 17.0)):
        count = 90
        width = -z * 2.6
        tops = [(width * (i / count - 0.5), low + (high - low) * noise3(i * 0.16 + seed, seed, 0.0) + 2.0 * noise3(i * 0.9, seed, 3.0), z) for i in range(count + 1)]
        for a, b in zip(tops, tops[1:]):
            m[part].flat((a[0], -40, z), (b[0], -40, z), b, a)
    m["near"].flat((-600, -14, -190), (-600, -14, FENCE - 1.3), (600, -14, FENCE - 1.3), (600, -14, -190))
    m.write()
    for n in range(2):
        m, rng = model(f"town_{n}"), random.Random(11 + n)
        for _ in range(80):
            x, y = rng.gauss(0, 75) + rng.choice((-60, 0, 90)), rng.uniform(-5, 1) + abs(rng.gauss(0, 3.0))
            size = rng.uniform(0.3, 0.65)
            block(m[rng.choice(("warm", "warm", "pale"))], x, x + size, y, y + size, -186, -185.5)
        m.write()


# ------------------------------ 空とパーティクル ------------------------------

def linear(color):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in color)


STOPS = [(y, linear(c)) for y, c in ((-0.05, (0.62, 0.42, 0.5)), (0.04, (0.66, 0.45, 0.52)), (0.13, (0.44, 0.38, 0.58)), (0.28, (0.23, 0.28, 0.52)), (0.55, (0.12, 0.17, 0.38)), (1.0, (0.06, 0.09, 0.25)))]
CELL = 24  # 星を引く、升目の細かさ


def scatter_stars(count):
    """升目 → (向き, 明るさ)"""
    rng, stars = random.Random(77), {}
    for _ in range(count):
        d = normalize((rng.gauss(0, 1), abs(rng.gauss(0, 1)), rng.gauss(0, 1)))
        stars[tuple(math.floor(v * CELL) for v in d)] = (d, rng.uniform(0.15, 0.8) ** 1.5)
    return stars


STARS = scatter_stars(420)


def sky_color(d):
    """日が沈んで少したった、藍色の空。庭の側（-Z）の低い所だけ、まだ赤い"""
    x, y, z = d
    height = max(y, -0.05)
    for (y0, a), (y1, b) in zip(STOPS, STOPS[1:]):
        if height <= y1:
            t = (height - y0) / (y1 - y0)
            color = [p + (q - p) * t for p, q in zip(a, b)]
            break
    toward = 0.5 - 0.5 * z / max(math.hypot(x, z), 1e-6)
    color = [c * (0.6 + 0.5 * toward) for c in color]
    if y > 0.02:
        k = 1.0 / (y + 0.16)
        cloud = noise3(x * k * 0.7 + 4, 1.0, z * k * 1.5) * 0.65 + noise3(x * k * 1.9, 5.0, z * k * 4.0) * 0.35
        cover = min(max((cloud - 0.55) * 5.0, 0.0), 1.0) * min(y * 8, 1.0) * (1 - min(max((y - 0.4) * 3, 0.0), 1.0))
        color = [c + (v - c) * cover * 0.6 for c, v in zip(color, linear((0.42, 0.33, 0.5)))]
        star, light_of = STARS.get(tuple(math.floor(v * CELL) for v in d), (None, 0.0))
        if star and dot(star, d) > math.cos(math.radians(0.24)):
            color = [c + light_of * min(max((y - 0.15) * 4, 0.0), 1.0) * (1 - cover) for c in color]
    return color


def build_effects():
    write_particle_texture(f"{FOLDER}/smoke", 48, 48, lambda x, y: smoke_alpha(x, y) * 0.06)
    write_particle_texture(f"{FOLDER}/firefly", 16, 16, lambda x, y: 1.0 if math.hypot(x, y) < 0.3 else max(0.0, 1.0 - math.hypot(x, y)) * 0.4)
    write_particle_texture(f"{FOLDER}/spark", 8, 8, lambda x, y: 1.0 if math.hypot(x, y) < 0.75 else 0.0)
    write_particles("PixelArtEngawaSmoke", type=0, radius=0.012, particleCount=1, frequency=0.12, scaleRangeX=[0.02, 0.03], scaleRangeY=[0.02, 0.03], velRangeX=[-0.0006, 0.0003], velRangeY=[0.0022, 0.0032], velRangeZ=[-0.0008, -0.0002],
                    lifeTimeRange=[2.6, 3.8], useAlphaFade=True, useScaleFade=True, endScaleDefault=[0.16, 0.16, 0.16], useCurlNoise=True, noiseScale=2.2, noiseStrength=0.00005, texturePath=texture("smoke"), startColor=[0.8, 0.82, 0.95, 1.0], endColor=[0.7, 0.75, 0.95, 1.0])
    write_particles("PixelArtEngawaFireflies", type=1, boxSize=[8.5, 1.1, 5.5], boxRotation=[0, 0, 0], particleCount=1, frequency=0.22, scaleRangeX=[0.024, 0.036], scaleRangeY=[0.024, 0.036], velRangeX=[-0.002, 0.002], velRangeY=[-0.0008, 0.0014], velRangeZ=[-0.002, 0.002],
                    lifeTimeRange=[3.5, 6.5], useAlphaFade=True, useCurlNoise=True, noiseScale=0.7, noiseStrength=0.0001, blendMode=0, texturePath=texture("firefly"), startColor=[2.0, 2.1, 0.6, 1.0], endColor=[1.3, 1.6, 0.35, 1.0])
    # 花火。速さ ÷（1 - damping）が、開く半径になる
    for name, start, end, seconds, count, speed in (("Gold", (3.0, 1.9, 0.8), (2.0, 0.6, 0.15), 6.1, 300, 0.78), ("Red", (3.0, 0.7, 0.75), (1.4, 0.25, 0.9), 7.7, 260, 0.64), ("Blue", (0.7, 1.7, 3.0), (0.4, 0.5, 1.8), 9.3, 260, 0.68)):
        write_particles(f"PixelArtEngawaFirework{name}", type=0, radius=0.3, particleCount=count, frequency=seconds, scaleRangeX=[0.55, 0.95], scaleRangeY=[0.55, 0.95], velRangeX=[-1, 1], velRangeY=[-1, 1], velRangeZ=[-1, 1], isNormalize=True, speedRange=[speed * 0.4, speed],
                        damping=0.965, lifeTimeRange=[1.5, 2.6], useAlphaFade=True, blendMode=0, texturePath=texture("spark"), startColor=[*start, 1.0], endColor=[*end, 1.0])


# ------------------------------ 配置 ------------------------------

VIEWS = (("Garden", (-2.5, 1.5, -6.8), (1, 23, 0)), ("Engawa", (-2.1, 1.36, 0.62), (15, 109, 0)), ("Room", (-0.4, 1.42, 4.05), (0, 176, 0)))


def build_scene():
    scene = begin_scene(VIEWS, {"dotResolution": 512, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.05, 0.04, 0.12, 0.55], "highlightStrength": 1.0, "gridStep": 0.4},
                        f"{FOLDER}/sky.dds", 1.7, (38, 24, 0), (0.5, 0.58, 0.95), 1.2, 24.0, effects="PixelArtChill", near=0.05, far=900.0, moveSpeed=1.8, strafeSpeed=0.15)

    def put(name, model_name, paint, position=(0, 0, 0), turn=0.0, parent=None, more=None, cast_shadow=True, rotate=None, size=1.0):
        return scene.actor(name, position, rotate or (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    dark, iron, steel = surface((0.1, 0.08, 0.1), 0.6), surface((0.16, 0.15, 0.18), 0.4, metallic=0.4), surface((0.66, 0.68, 0.7), 0.3, metallic=0.5)
    post, lacquer = surface((0.3, 0.19, 0.14), 0.6), surface((0.32, 0.16, 0.11), 0.25)
    stone, stone_dark = surface((0.46, 0.46, 0.5), 0.9), surface((0.33, 0.34, 0.4), 0.9)
    china, red, string = surface((0.86, 0.82, 0.76), 0.3), surface((0.76, 0.2, 0.17), 0.45), surface((0.75, 0.7, 0.6))
    paper = surface((0.8, 0.74, 0.62), 0.9, emissiveColor=[1.0, 0.66, 0.36], emissiveIntensity=0.2)
    wall = image(texture("wall"), (0.9, 0.9))

    house = scene.actor("House")
    put("Shell", "shell", {"tatami": image(texture("tatami"), (1.8, 1.8), (0, 1.9), roughness=0.75), "boards": image(texture("boards"), (0.6, 1.2), roughness=0.35, sideways=True), "wall": wall, "ceiling": image(texture("wood"), (0.6, 1.8), roughness=0.7),
                           "wood": post, "post": surface((0.36, 0.23, 0.16), 0.55), "stone": stone, "void": surface((0.03, 0.03, 0.05))}, parent=house)
    put("Roof", "roof", {"tile": surface((0.19, 0.21, 0.29), 0.5), "round": surface((0.24, 0.26, 0.35), 0.45), "cap": surface((0.29, 0.31, 0.4), 0.45), "lip": surface((0.22, 0.24, 0.33), 0.5), "wall": surface((0.6, 0.5, 0.38)), "under": surface((0.32, 0.22, 0.16)), "rafter": surface((0.38, 0.25, 0.17), 0.7)}, parent=house)
    put("Shoji", "shoji", {"paper": paper, "panel": surface((0.4, 0.26, 0.17), 0.6), "frame": surface((0.3, 0.19, 0.13), 0.6)}, parent=house)
    put("Fusuma", "fusuma", {"art": image(texture("fusuma"), (0.89, 1.81), (-2.2, 1.415))}, parent=house)
    put("Step Stone", "step_stone", {"stone": stone}, (0.0, 0.0, -0.42), 0, house)

    room = scene.actor("Room", (0, FLOOR, 0))
    table = put("Low Table", "low_table", {"wood": lacquer}, (0.1, 0, 2.75), 20, room)
    put("Tea Set", "tea_set", {"tray": surface((0.16, 0.1, 0.09), 0.3), "pot": surface((0.5, 0.25, 0.17), 0.5), "cup": surface((0.45, 0.58, 0.56), 0.35), "tea": surface((0.5, 0.52, 0.16), 0.2)}, (-0.14, 0.345, 0.1), 10, table)
    put("Orange Bowl", "orange_bowl", {"bowl": surface((0.3, 0.38, 0.5), 0.4), "fruit": surface((0.92, 0.5, 0.12), 0.55)}, (0.22, 0.345, -0.08), 0, table)
    zabuton = lambda color: {"cloth": image(texture("cloth"), (0.28, 0.28), color=color), "tassel": string}
    for i, (x, z, r, color) in enumerate(((-0.75, 2.45, 14, (1.0, 1.0, 1.0)), (0.95, 2.6, -18, (1.0, 1.0, 1.0)), (0.2, 3.65, 5, (2.6, 0.9, 0.55))), 1):
        put(f"Zabuton {i}", "floor_cushion", zabuton(color), (x, 0, z), r, room)
    fan = put("Fan", "fan_stand", {"body": surface((0.45, 0.68, 0.68), 0.35), "steel": steel, "red": red}, (-1.95, 0, 1.75), 0, room)
    head = scene.actor("Head", (0, 0.68, 0), (0, -120, 0), parent=fan, components=Model.written["fan_head"].components({"body": surface((0.45, 0.68, 0.68), 0.35), "steel": steel}) | {"Bob": script("Bob", turn=[0.0, 0.55, 0.0], period=9.0)})
    put("Blades", "fan_blades", {"blade": surface((0.42, 0.66, 0.78), 0.3)}, (0, 0, -0.02), 0, head, {"Spinner": script("Spinner", speed=19.0, axis=[0.0, 0.0, 1.0])}, False)
    put("Andon", "andon", {"frame": dark, "paper": glow((1.0, 0.62, 0.28), 1.5)}, (2.2, 0, 2.0), 12, room, cast_shadow=False)
    scene.actor("Andon Light", (2.1, 0.35, 1.85), parent=room, components={"LightComponent": light("Point", WARM, 0.8, 3.2, 1.3)})
    pendant = put("Pendant", "pendant", {"dark": dark, "paper": glow((1.0, 0.72, 0.4), 1.25), "frame": post, "bulb": glow((1.0, 0.85, 0.6), 2.5)}, (0.1, 1.68, 2.75), 0, room, cast_shadow=False)
    scene.actor("Pendant Light", (0, -0.08, 0), parent=pendant, components={"LightComponent": light("Point", (1.0, 0.72, 0.42), 2.6, 8.0, 1.1, True)})
    scene.actor("Room Glow", (0, 1.9, 3.8), parent=room, components={"LightComponent": light("Point", (1.0, 0.74, 0.5), 0.6, 4.0, 1.1)})
    put("Scroll", "scroll", {"art": image(texture("scroll"), (0.45, 1.3), (0, 0.65)), "wood": dark}, (1.8, 0.62, 5.33), 0, room)
    put("Vase", "vase", {"pot": surface((0.28, 0.36, 0.4), 0.35), "stem": surface((0.4, 0.42, 0.22)), "flower": surface((0.45, 0.4, 0.78)), "plume": surface((0.78, 0.68, 0.52)), "leaf": surface((0.32, 0.42, 0.22))}, (1.42, 0.12, 5.0), 0, room)
    put("Chest", "chest", {"wood": lacquer, "drawer": surface((0.4, 0.21, 0.14), 0.3), "iron": iron, "cat_a": china, "red": red, "blue": surface((0.24, 0.34, 0.5))}, (-2.68, 0, 3.75), 0, room)

    props = scene.actor("Engawa", (0, FLOOR - 0.01, 0))
    put("Watermelon", "watermelon", {"tray": surface((0.42, 0.26, 0.16), 0.4), "rind": surface((0.16, 0.36, 0.18), 0.4), "white": surface((0.85, 0.88, 0.72), 0.5), "red": surface((0.88, 0.22, 0.2), 0.35), "seed": dark}, (-0.85, 0, 0.4), 28, props)
    put("Pig", "pig", {"china": china, "pink": surface((0.88, 0.55, 0.52), 0.4), "dark": surface((0.05, 0.04, 0.05)), "string": iron, "coil": surface((0.2, 0.42, 0.26)), "ember": glow((1.0, 0.3, 0.08), 4.0)}, (0.62, 0, 0.55), 52, props)
    scene.actor("Coil Smoke", (0.54, 0.16, 0.42), parent=props, components={"ParticleSystemComponent": particles("PixelArtEngawaSmoke")})
    ramune = {"glass": surface((0.42, 0.74, 0.78), 0.1, emissiveColor=[0.2, 0.5, 0.55], emissiveIntensity=0.25), "cap": surface((0.3, 0.55, 0.8), 0.4), "label": china}
    put("Ramune 1", "ramune", ramune, (-0.42, 0, 0.28), 0, props)
    put("Ramune 2", "ramune", ramune, (-0.3, 0, 0.4), 0, props)
    put("Uchiwa", "uchiwa", {"art": image(texture("uchiwa"), (0.27, 0.27)), "rim": surface((0.7, 0.56, 0.34))}, (0.05, 0, 0.42), 48, props)
    put("Engawa Zabuton", "floor_cushion", zabuton((1.0, 1.0, 1.0)), (-1.45, 0, 0.52), 8, props)
    put("Geta", "geta", {"wood": surface((0.62, 0.44, 0.28), 0.6), "strap": red}, (0.05, -0.275, -0.42), 172, props)
    glass = surface((0.62, 0.8, 0.84), 0.1, emissiveColor=[0.4, 0.62, 0.68], emissiveIntensity=0.5)
    for i, (x, z) in enumerate(((-0.95, -0.2), (0.75, -0.3)), 1):
        bell = put(f"Wind Bell {i}", "wind_bell", {"string": string, "glass": glass, "fish": red}, (x, 2.06, z), 60 * i, props, {"Sway": script("Sway", angle=0.06, period=2.6, phase=0.35 * i)}, False)
        put("Slip", "wind_slip", {"string": string, "clapper": red, "art": image(texture("slip"), (0.064, 0.21), (0, -0.225))}, (0, -0.15, 0), 0, bell, {"Sway": script("Sway", angle=0.32, period=1.9, phase=0.2 * i)}, False)
    for i, x in enumerate((-3.45, 3.45), 1):
        put(f"Blind {i}", "blind", {"reed": image(texture("reed"), (0.6, 0.6)), "roll": surface((0.6, 0.48, 0.28)), "tie": surface((0.45, 0.2, 0.17))}, (x, 2.26, -0.06), 0, props, size=1.25)

    garden = scene.actor("Garden")
    green = {"leaf": surface((0.24, 0.39, 0.2), 0.8), "leaf_dark": surface((0.14, 0.27, 0.18), 0.8), "stem": surface((0.32, 0.36, 0.18)), "bark": surface((0.3, 0.22, 0.2)), "pole": surface((0.6, 0.5, 0.3)), "soil": surface((0.14, 0.1, 0.09))}
    put("Ground", "ground", {"moss": image(texture("moss"), (1.6, 1.6)), "gravel": image(texture("gravel"), (0.9, 0.9)), "bank": surface((0.2, 0.19, 0.2)), "pebble": stone_dark}, parent=garden)
    water = image(texture("ripples"), (1.5, 1.5), color=(0.03, 0.06, 0.1), roughness=0.16, normalScale=0.6)
    water["textures"] = {"gNormalTexture": texture("ripples")}
    put("Pond", "pond", {"water": water}, parent=garden, cast_shadow=False, more={"UvScroll": script("UvScroll", tiling=[1 / 1.5, 1 / 1.5], speed=[0.02, 0.035])})
    put("Rocks", "rocks", {"stone": stone, "stone_dark": stone_dark, "slab": surface((0.52, 0.52, 0.56), 0.85)}, parent=garden)
    put("Lilies", "lilies", green | {"leaf": surface((0.24, 0.46, 0.26), 0.45), "flower": surface((0.92, 0.7, 0.78), 0.6, emissiveColor=[0.9, 0.5, 0.65], emissiveIntensity=0.15), "center": surface((0.95, 0.75, 0.25))}, parent=garden)
    lantern = put("Stone Lantern", "stone_lantern", {"stone": stone, "glow": glow((1.0, 0.64, 0.3), 2.0), "moss": surface((0.26, 0.38, 0.2))}, (3.45, 0, -1.72), 15, garden, size=1.15)
    scene.actor("Light", (0, 0.55, 0), parent=lantern, components={"LightComponent": light("Point", WARM, 2.6, 4.5, 1.3)})
    second = put("Stone Lantern 2", "stone_lantern", {"stone": stone, "glow": glow((1.0, 0.64, 0.3), 2.0), "moss": surface((0.26, 0.38, 0.2))}, (-5.7, 0, -4.1), 40, garden)
    scene.actor("Light", (0, 0.55, 0), parent=second, components={"LightComponent": light("Point", WARM, 2.0, 3.8, 1.3)})
    put("Bamboo Spout", "bamboo_spout", {"bamboo": surface((0.5, 0.55, 0.3), 0.6), "joint": surface((0.34, 0.38, 0.2)), "water": surface((0.6, 0.75, 0.9), 0.1, emissiveColor=[0.4, 0.55, 0.7], emissiveIntensity=0.3)}, (4.35, 0, -2.75), 8, garden)
    put("Bamboo Fence", "fence", {"bamboo": image(texture("bamboo"), (0.48, 1.17), (0, 0.635)), "pole": surface((0.56, 0.5, 0.3), 0.7), "knot": dark}, parent=garden)
    blue = {"core": surface((0.3, 0.36, 0.55)), "flower": surface((0.42, 0.52, 0.86), cast=False), "flower_b": surface((0.62, 0.66, 0.92), cast=False)}
    violet = {"core": surface((0.42, 0.3, 0.52)), "flower": surface((0.66, 0.44, 0.8), cast=False), "flower_b": surface((0.84, 0.62, 0.86), cast=False)}
    for i, (x, z, r, n, paint, size) in enumerate(((-4.4, -1.7, 0, 0, blue, 1.0), (-5.4, -2.3, 60, 1, violet, 1.1), (-4.9, -3.1, 130, 0, violet, 0.9), (4.7, -1.55, 200, 1, blue, 1.05), (5.7, -2.1, 20, 0, violet, 1.0), (0.9, -5.7, 80, 1, blue, 0.95), (2.0, -6.2, 10, 0, violet, 1.05), (-2.5, -6.6, 40, 1, blue, 1.0)), 1):
        put(f"Hydrangea {i}", f"hydrangea_{n}", green | paint, (x, 0, z), r, garden, size=size)
    glory = green | {"pot": surface((0.62, 0.34, 0.22)), "flower": surface((0.36, 0.42, 0.88)), "flower_b": surface((0.78, 0.36, 0.62)), "flower_c": surface((0.52, 0.36, 0.8)), "center": china}
    put("Morning Glory 1", "morning_glory", glory, (-2.05, 0, -0.82), 0, garden)
    put("Morning Glory 2", "morning_glory", glory, (-2.55, 0, -0.98), 130, garden, size=0.9)
    put("Morning Glory 3", "morning_glory", glory, (2.1, 0, -0.85), 70, garden, size=0.95)
    put("Pine", "pine", green, (-6.6, 0, -5.4), 25, garden, size=1.2)
    grove = {"culm": surface((0.4, 0.5, 0.26), 0.55), "culm_dark": surface((0.28, 0.38, 0.22), 0.6), "joint": surface((0.55, 0.58, 0.36), cast=False), "leaf": surface((0.32, 0.46, 0.2), 0.75), "leaf_dark": surface((0.18, 0.31, 0.18), 0.75, cast=False)}
    put("Bamboo 1", "bamboo_grove", grove, (7.2, 0, -7.4), 0, garden, {"Sway": script("Sway", angle=0.012, period=5.2)})
    put("Bamboo 2", "bamboo_grove", grove, (7.6, 0, 0.2), 70, garden, {"Sway": script("Sway", angle=0.012, period=4.7, phase=0.4)})
    put("Bamboo 3", "bamboo_grove", grove, (-8.0, 0, 0.0), 110, garden, {"Sway": script("Sway", angle=0.012, period=5.0, phase=0.7)})
    put("Shrubs", "shrubs", green | {"leaf": green["leaf"] | {"cast": False}}, parent=garden)
    rng = random.Random(9)
    spots = [(0.35, -4.45), (0.5, -2.3), (4.0, -4.4), (4.4, -3.3), (1.2, -4.8), (-0.9, -1.9), (-1.5, -3.4), (-0.1, -5.9), (-2.2, -2.2), (3.3, -5.2), (-3.0, -1.6), (5.2, -3.6), (-1.9, -5.3)]
    for i, (x, z) in enumerate(spots, 1):
        put(f"Grass {i}", "grass" if i % 3 else "fern", green, (x, 0, z), rng.uniform(0, 360), garden, {"Sway": script("Sway", angle=0.04, period=3.0, phase=round(rng.random(), 2))} if i % 3 else None, False, size=rng.uniform(0.85, 1.25))
    scene.actor("Fireflies", (1.0, 0.75, -3.8), parent=garden, components={"ParticleSystemComponent": particles("PixelArtEngawaFireflies")})

    far = scene.actor("Far")
    haze = lambda color: {"color": [0.0, 0.0, 0.0, 1.0], "enableLighting": 0, "emissiveColor": list(color), "emissiveIntensity": 1.0, "roughness": 1.0}
    put("Hills", "hills", {"near": haze((0.022, 0.03, 0.06)), "middle": haze((0.05, 0.055, 0.115)), "far": haze((0.105, 0.09, 0.175))}, parent=far, cast_shadow=False)
    for n in range(2):
        put(f"Town {n + 1}", f"town_{n}", {"warm": glow((1.0, 0.62, 0.28), 1.7), "pale": glow((0.8, 0.88, 1.0), 1.4)}, parent=far, cast_shadow=False)
    for name, x, y, z in (("Gold", -14, 38, -200), ("Red", 34, 30, -210), ("Blue", 118, 36, -190)):
        scene.actor(f"Firework {name}", (x, y, z), parent=far, components={"ParticleSystemComponent": particles(f"PixelArtEngawaFirework{name}")})
    scene.write("PixelArtEngawa")
    return len(scene.actors)


if __name__ == "__main__":
    build_textures()
    build_house()
    build_room()
    build_engawa_props()
    build_garden()
    build_far()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", sky_color)
    build_effects()
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
