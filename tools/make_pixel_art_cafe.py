"""PixelArtCafe シーン（午後の温室カフェ）のモデル・画像・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_cafe.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
画面の仕上げ（PixelArtChill）は make_pixel_art_room.py が作る物を使う。
"""
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, Mesh, add, dot, noise3, smoke_alpha, tube, write_json, write_particle_texture
from pixel_art_scene import (Canvas, Model, begin_scene, blade_plant, block, broad_plant, cushion, direction_to, disc, fern, glow, image, lathe, leaf, light, particles, path_tube,
                             place, planks, pot, script, sheet, surface, vine, write_particles, write_sky)

FOLDER = "PixelArtCafe"
W, D = 3.6, 3.0                              # 温室の半分の幅（X）と奥行（Z）
SILL, EAVE, RIDGE = 0.62, 2.5, 3.9           # 腰壁・軒・棟の高さ
COUNTER = (-2.1, 1.5, 1.15, 1.75, 1.02)      # 左・右・手前・奥・高さ
BENCH = (-2.1, 1.5, 2.45, 2.9, 0.92)         # 奥の作業台
SUN_PITCH, SUN_YAW = 41.0, 143.0             # 日差しの向き（奥の左から手前の右へ）
WARM = (1.0, 0.7, 0.38)


def model(name, *mapped):
    return Model(FOLDER, name, mapped)


def texture(name):
    return f"{FOLDER}/{name}.png"


def roof(z):
    """屋根の高さ"""
    return RIDGE + (EAVE - RIDGE) * abs(z) / D


# ------------------------------ 画像 ------------------------------

def build_textures():
    write = lambda canvas, name: canvas.write(f"{FOLDER}/{name}")
    write(planks(64, 128, 4, ((0.72, 0.53, 0.33), (0.68, 0.49, 0.3), (0.76, 0.57, 0.36)), 5, (0.78, 0.3)), "wood")
    write(planks(64, 64, 8, ((0.42, 0.53, 0.43), (0.4, 0.51, 0.41), (0.44, 0.55, 0.45)), 7, (0.62, 0.0)), "slats")

    rng, tile = random.Random(4), Canvas(48, 48, (0.78, 0.71, 0.6))
    for j in range(2):
        for i in range(2):
            gain = rng.uniform(0.94, 1.04)
            tile.rect(i * 24, j * 24, 24, 24, tuple(c * gain for c in (0.78, 0.71, 0.6)))
    for _ in range(80):
        tile.dot(rng.randrange(48), rng.randrange(48), rng.choice(((0.71, 0.63, 0.52), (0.84, 0.77, 0.67))))
    for k in (0, 24):
        tile.rect(k, 0, 1, 48, (0.62, 0.55, 0.46))
        tile.rect(0, k, 48, 1, (0.62, 0.55, 0.46))
    for y in range(48):
        for x in range(48):
            d = min(x % 24, 24 - x % 24) + min(y % 24, 24 - y % 24)
            if d <= 6:
                tile.dot(x, y, (0.6, 0.53, 0.44) if d == 6 else (0.36, 0.5, 0.42))
    write(tile, "floor")

    brick = Canvas(48, 32, (0.7, 0.64, 0.56))
    rng = random.Random(8)
    for row in range(4):
        for k in range(4):
            c = rng.choice(((0.86, 0.78, 0.68), (0.82, 0.73, 0.62), (0.88, 0.81, 0.72), (0.8, 0.66, 0.55)))
            for x in range(15 if row % 2 else 15):
                for y in range(7):
                    brick.dot((k * 16 + (8 if row % 2 else 0) + x) % 48, row * 8 + y, tuple(v * (1.05 if y == 0 else 0.94 if y == 6 else 1.0) for v in c))
    write(brick, "brick")

    rug = Canvas(96, 96, (0.86, 0.78, 0.62))
    for r, c in ((48, (0.66, 0.4, 0.28)), (45, (0.86, 0.78, 0.62)), (38, (0.36, 0.5, 0.42)), (34, (0.86, 0.78, 0.62)), (26, (0.8, 0.56, 0.32)), (22, (0.86, 0.78, 0.62)), (13, (0.36, 0.5, 0.42)), (8, (0.8, 0.56, 0.32))):
        rug.disc(48, 48, r, c)
    for k in range(24):
        a = 2 * math.pi * k / 24
        for r, c in ((41.5, (0.8, 0.56, 0.32)), (30, (0.66, 0.4, 0.28))):
            rug.disc(48 + r * math.cos(a), 48 + r * math.sin(a), 1.6, c)
    rug.shade(lambda x, y: 0.95 + 0.09 * (round(math.hypot(x - 47.5, y - 47.5)) % 2))
    write(rug, "rug")

    chalk, honey, green = (0.9, 0.88, 0.8), (0.95, 0.75, 0.42), (0.55, 0.78, 0.6)
    board = Canvas(112, 52, (0.14, 0.18, 0.17))
    board.shade(lambda x, y: 1.0 + 0.35 * (noise3(x * 0.08, y * 0.16, 3.0) - 0.4))
    board.text(8, 5, "COFFEE", honey, 2)
    for k, (name, price) in enumerate((("DRIP", "420"), ("LATTE", "480"), ("MOCHA", "520"))):
        board.text(8, 20 + k * 9, name, chalk)
        board.rect(30, 23 + k * 9, 12, 1, (0.45, 0.48, 0.45))
        board.text(44, 20 + k * 9, price, chalk)
    board.rect(59, 6, 1, 40, (0.45, 0.48, 0.45))
    board.text(66, 5, "CAKE", honey, 2)
    for k, (name, price) in enumerate((("LEMON", "450"), ("BERRY", "480"))):
        board.text(66, 20 + k * 9, name, chalk)
        board.text(96, 20 + k * 9, price, chalk)
    board.stamp(68, 38, ("..#..#..", ".#..#...", "........", "########", "#.....##", "#.....#.", "#######.", ".#####.."), chalk)
    for x in (84, 94, 104):
        board.stamp(x - 2, 40, ("..#..", ".###.", "#####", "..#..", "..#.."), green)
    write(board, "menu")

    sign = Canvas(32, 48, (0.14, 0.18, 0.17))
    sign.text(4, 5, "TODAY", honey)
    sign.text(4, 15, "LEMON", chalk)
    sign.text(4, 22, "TART", chalk)
    sign.stamp(9, 31, ("......#.....", ".....###....", "...#######..", ".##########.", "############", ".##########."), (0.95, 0.82, 0.4))
    sign.rect(7, 38, 17, 2, chalk)
    write(sign, "sign")

    latte = Canvas(16, 16, (0.62, 0.38, 0.2))
    latte.disc(8, 8, 8, (0.5, 0.28, 0.14))
    latte.disc(8, 8, 6.6, (0.66, 0.42, 0.24))
    latte.stamp(4, 4, (".#..#...", "######..", "######..", ".####...", "..##....", "..#....."), (0.95, 0.88, 0.75))
    write(latte, "latte")

    page = Canvas(32, 24, (0.92, 0.88, 0.78))
    page.rect(15, 0, 2, 24, (0.7, 0.64, 0.55))
    rng = random.Random(4)
    for y in range(3, 21, 2):
        page.rect(2, y, rng.randint(7, 11), 1, (0.45, 0.42, 0.42))
        if y > 12:
            page.rect(19, y, rng.randint(7, 11), 1, (0.45, 0.42, 0.42))
    page.rect(19, 3, 11, 8, (0.55, 0.7, 0.62))
    page.disc(24, 7, 3, (0.92, 0.78, 0.5))
    write(page, "page")

    sack = Canvas(32, 40, (0.72, 0.58, 0.4))
    sack.shade(lambda x, y: 0.9 + 0.16 * ((x + y) % 2))
    sack.text(4, 12, "COFFEE", (0.32, 0.2, 0.14))
    sack.disc(16, 26, 5, (0.32, 0.2, 0.14))
    sack.line(13, 29, 19, 23, (0.72, 0.58, 0.4))
    write(sack, "sack")

    check = Canvas(16, 16, (0.9, 0.83, 0.7))
    check.rect(0, 0, 8, 16, (0.84, 0.66, 0.5))
    for y in range(8):
        for x in range(16):
            check.dot(x, y, (0.72, 0.4, 0.28) if x < 8 else (0.84, 0.66, 0.5))
    write(check, "check")

    rng, lawn = random.Random(9), Canvas(48, 48, (0.4, 0.55, 0.26))
    for _ in range(420):
        x, y, c = rng.randrange(48), rng.randrange(48), rng.choice(((0.34, 0.49, 0.24), (0.48, 0.62, 0.3), (0.56, 0.66, 0.34), (0.37, 0.52, 0.25)))
        for j in range(rng.randint(1, 3)):
            lawn.dot(x, (y + j) % 48, c)
    write(lawn, "lawn")

    # ガラスの照り返し。斜めの薄い帯
    sheen = Canvas(64, 64, (1.0, 1.0, 1.0, 0.035))
    for y in range(64):
        for x in range(64):
            k = (x + y) % 64
            sheen.dot(x, y, (1.0, 0.98, 0.92, 0.13 if 8 <= k < 15 else 0.09 if 18 <= k < 20 else 0.035))
    write(sheen, "sheen")
    # 光の筋。端と先へ薄くなる
    beam = Canvas(32, 64, (1.0, 1.0, 1.0, 0.0))
    for y in range(64):
        for x in range(32):
            edge = min(1.0, (15.5 - abs(x - 15.5)) / 6)
            beam.dot(x, y, (1.0, 1.0, 1.0, edge * min(1.0, y / 6) * (1 - y / 63) ** 1.2))
    write(beam, "beam")


# ------------------------------ 温室 ------------------------------

def build_house():
    m = model("shell", "floor", "brick")
    t = 0.16
    block(m["floor"], -W, W, -0.12, 0.0, -D, D)
    for a, b, c, d in ((-W - t, W + t, D, D + t), (-W - t, -0.65, -D - t, -D), (0.65, W + t, -D - t, -D), (-W - t, -W, -D, D), (W, W + t, -D, D)):
        block(m["brick"], a, b, -0.1, SILL, c, d)
        block(m["sill"], a - 0.02, b + 0.02, SILL, SILL + 0.045, c - (0.02 if d - c > 1 or c > 0 else 0.0) - 0.03, d + 0.05)
    block(m["sill"], -0.65, 0.65, -0.1, 0.02, -D - t - 0.3, -D)
    # 窓際に物を置く棚
    block(m["sill"], -W, -W + 0.3, SILL, SILL + 0.045, -D, D)
    m.write()

    m = model("frame")
    iron = m["iron"]
    def bar(a, b, size):
        tube(iron, a, b, size, size, 4)
    xs = [-W + 0.6 * i for i in range(13)]
    for i, x in enumerate(xs):
        size = 0.038 if i % 2 == 0 else 0.018
        for z in (-D, D):
            if z < 0 and abs(x) < 0.5:
                bar((x, 2.15, z), (x, EAVE, z), size)
            else:
                bar((x, SILL, z), (x, EAVE, z), size)
            bar((x, EAVE, z), (x, RIDGE, 0), size)
    for i in range(1, 10):
        z = -D + 0.6 * i
        for x in (-W, W):
            bar((x, SILL, z), (x, roof(z), z), 0.038 if i == 5 else 0.02)
    for x in (-W, W):
        for z in (-D, D):
            bar((x, SILL, z), (x, EAVE, z), 0.05)
        for y in (1.75, EAVE):
            bar((x, y, -D), (x, y, D), 0.026)
    for z in (-D, D):
        bar((-W, EAVE, z), (W, EAVE, z), 0.045)
        if z > 0:
            bar((-W, 1.75, z), (W, 1.75, z), 0.024)
        else:
            bar((-W, 1.75, z), (-0.6, 1.75, z), 0.024)
            bar((0.6, 1.75, z), (W, 1.75, z), 0.024)
    for s in (-1, 1):
        for k in (1, 2):
            z = s * D * k / 3
            bar((-W, roof(z), z), (W, roof(z), z), 0.02)
    bar((-W - 0.05, RIDGE, 0), (W + 0.05, RIDGE, 0), 0.05)
    # 小屋の梁と、丸い飾り
    for x in (-2.4, 0.0, 2.4):
        bar((x, EAVE, -D), (x, EAVE, D), 0.03)
        bar((x, EAVE, 0), (x, RIDGE, 0), 0.02)
        for s in (-1, 1):
            path_tube(iron, [(x, EAVE - 0.62 + 0.62 * math.sin(a), s * (D - 0.62 + 0.62 * math.cos(a))) for a in (math.pi / 2 * i / 6 for i in range(7))], 0.014, 5)
            path_tube(iron, [(x, EAVE + 0.3 + 0.24 * math.sin(a), s * (0.36 + 0.24 * math.cos(a))) for a in (2 * math.pi * i / 12 for i in range(13))], 0.012, 4)
    # 入口の扉。開いている
    for x in (-0.62, 0.62):
        bar((x, 0, -D), (x, 2.15, -D), 0.035)
    bar((-0.62, 2.15, -D), (0.62, 2.15, -D), 0.03)
    for s in (-1, 1):
        hinge = lambda u, y, s=s: (s * (0.6 + 0.12 * u), y, -D - 0.58 * u)
        for u in (0.03, 0.97):
            bar(hinge(u, 0.05), hinge(u, 2.1), 0.022)
        for y in (0.05, 0.75, 1.42, 2.1):
            bar(hinge(0, y), hinge(1, y), 0.018)
    m.write()

    m = model("glass", "pane")
    pane = m["pane"]
    pane.flat((W, SILL, D), (-W, SILL, D), (-W, EAVE, D), (W, EAVE, D))
    for a, b in ((-W, -0.62), (0.62, W)):
        pane.flat((b, SILL, -D), (a, SILL, -D), (a, EAVE, -D), (b, EAVE, -D))
    for x in (-W, W):
        pane.flat((x, SILL, -D), (x, SILL, D), (x, EAVE, D), (x, RIDGE, 0), (x, EAVE, -D))
    for s in (-1, 1):
        pane.flat((-W, EAVE, s * D), (W, EAVE, s * D), (W, RIDGE, 0), (-W, RIDGE, 0))
    m.write()

    # 光の筋。上の端が原点で、下（-Y）へ伸びる板
    m = model("beam", "light")
    m["light"].flat((0.5, -4.4, 0), (-0.5, -4.4, 0), (-0.5, 0, 0), (0.5, 0, 0))
    m.write()

    m = model("fan")
    lathe(m["metal"], (0, 0, 0), [(0.0, -0.07), (0.05, -0.06), (0.085, -0.02), (0.085, 0.03), (0.03, 0.06), (0.0, 0.06)], 12)
    for k in range(4):
        blade = Mesh()
        block(blade, 0.17, 0.66, -0.006, 0.006, -0.065, 0.065)
        place(m["wood"], blade, (0, 0, 0), (12, 90 * k, 0))
        arm = Mesh()
        block(arm, 0.05, 0.22, -0.006, 0.006, -0.018, 0.018)
        place(m["metal"], arm, (0, 0, 0), (0, 90 * k, 0))
    m.write()
    m = model("rod")
    tube(m["metal"], (0, 0, 0), (0, 0.85, 0), 0.012, 0.012, 6)
    m.write()

    # 編んだ笠のつり下げ灯
    m = model("pendant")
    tube(m["wire"], (0, 0, 0), (0, 0.6, 0), 0.005, 0.005, 4)
    profile = [(0.15, -0.14), (0.145, -0.08), (0.11, -0.02), (0.055, 0.02), (0.03, 0.03)]
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        for k in range(14):
            a = 2 * math.pi * k / 14
            tube(m["rattan"], (math.cos(a) * r0, y0, math.sin(a) * r0), (math.cos(a) * r1, y1, math.sin(a) * r1), 0.0045, 0.0045, 3)
    for r, y in profile:
        path_tube(m["rattan"], [(math.cos(a) * r, y, math.sin(a) * r) for a in (2 * math.pi * i / 14 for i in range(15))], 0.006, 4)
    lathe(m["glow"], (0, -0.06, 0), [(0.0, -0.045), (0.035, -0.02), (0.035, 0.012), (0.0, 0.05)], 8)
    m.write()


# ------------------------------ カウンター ------------------------------

def cup(m, center, size=1.0, saucer=True, top="latte"):
    x, y, z = center
    s = size
    if saucer:
        lathe(m["china"], center, [(0.0, 0.0), (0.045 * s, 0.002), (0.075 * s, 0.013), (0.072 * s, 0.015), (0.04 * s, 0.008), (0.0, 0.008)], 14)
        y += 0.008
    lathe(m["china"], (x, y, z), [(0.0, 0.0), (0.024 * s, 0.0), (0.043 * s, 0.03 * s), (0.047 * s, 0.062 * s), (0.043 * s, 0.062 * s), (0.041 * s, 0.054 * s)], 14)
    lathe(m[top], (x, y, z), [(0.042 * s, 0.054 * s), (0.0, 0.055 * s)], 14)
    path_tube(m["china"], [(x + 0.043 * s, y + 0.05 * s, z), (x + 0.07 * s, y + 0.048 * s, z), (x + 0.068 * s, y + 0.026 * s, z), (x + 0.036 * s, y + 0.02 * s, z)], 0.0055 * s, 5)


def jar(m, center, radius, height, part, fill=0.8):
    lathe(m["jar"], center, [(0.0, 0.0), (radius, 0.0), (radius, height * 0.86), (radius * 0.8, height)], 12)
    lathe(m[part], center, [(radius * 1.004, height * 0.03), (radius * 1.004, height * 0.86 * fill)], 12)
    lathe(m["cork"], center, [(radius * 0.82, height * 0.97), (radius * 0.82, height * 1.1), (0.0, height * 1.1)], 12)


def build_counter():
    x0, x1, z0, z1, top = COUNTER
    m = model("counter", "slats", "wood")
    block(m["slats"], x0, x1, 0.1, top - 0.045, z0, z1)
    block(m["plinth"], x0 + 0.03, x1 - 0.03, 0.0, 0.1, z0 + 0.05, z1 - 0.03)
    block(m["wood"], x0 - 0.06, x1 + 0.06, top - 0.045, top, z0 - 0.08, z1 + 0.05)
    block(m["trim"], x0 - 0.01, x1 + 0.01, top - 0.12, top - 0.045, z0 - 0.015, z1)
    tube(m["brass"], (x0 + 0.1, 0.2, z0 - 0.12), (x1 - 0.1, 0.2, z0 - 0.12), 0.016, 0.016, 8)
    for x in (x0 + 0.2, (x0 + x1) / 2, x1 - 0.2):
        tube(m["brass"], (x, 0.2, z0), (x, 0.2, z0 - 0.12), 0.01, 0.01, 5)
    m.write()

    a, b, c, d, high = BENCH
    m = model("bench", "wood")
    block(m["body"], a, b, 0.08, high - 0.04, c, d)
    block(m["wood"], a - 0.03, b + 0.03, high - 0.04, high, c - 0.03, d + 0.05)
    for i in range(5):
        x = a + 0.03 + i * 0.71
        block(m["door"], x, x + 0.67, 0.12, high - 0.08, c - 0.015, c)
        block(m["brass"], x + 0.3, x + 0.38, high - 0.16, high - 0.145, c - 0.03, c - 0.015)
    # 奥の窓に付けた棚
    block(m["wood"], a + 0.05, b - 0.05, 1.6, 1.63, 2.66, 2.92)
    for x in (a + 0.3, (a + b) / 2, b - 0.3):
        path_tube(m["iron"], [(x, 1.42, 2.93), (x, 1.5, 2.8), (x, 1.6, 2.7)], 0.01, 4)
    m.write()

    # エスプレッソマシン。正面は -Z
    m = model("espresso")
    block(m["steel"], -0.32, 0.32, 0.05, 0.11, -0.22, 0.2)
    block(m["grate"], -0.29, 0.29, 0.11, 0.116, -0.21, -0.02)
    block(m["enamel"], -0.31, 0.31, 0.11, 0.44, 0.0, 0.2)
    block(m["enamel"], -0.32, 0.32, 0.31, 0.46, -0.16, 0.2)
    block(m["steel"], -0.325, 0.325, 0.46, 0.475, -0.17, 0.21)
    block(m["steel"], -0.3, 0.3, 0.335, 0.435, -0.168, -0.16)
    for x in (-0.31, 0.31):
        tube(m["brass"], (x, 0.52, -0.16), (x, 0.52, 0.2), 0.008, 0.008, 5)
        for z in (-0.15, 0.19):
            tube(m["brass"], (x, 0.47, z), (x, 0.52, z), 0.007, 0.007, 5)
    tube(m["brass"], (-0.31, 0.52, -0.16), (0.31, 0.52, -0.16), 0.008, 0.008, 5)
    for x in (-0.14, 0.14):
        lathe(m["steel"], (x, 0.24, -0.1), [(0.0, 0.0), (0.036, 0.0), (0.04, 0.03), (0.04, 0.07), (0.0, 0.07)], 12)
        tube(m["handle"], (x, 0.255, -0.13), (x, 0.235, -0.27), 0.012, 0.015, 7)
        lathe(m["steel"], (x, 0.21, -0.1), [(0.0, 0.0), (0.012, 0.0), (0.012, 0.03), (0.0, 0.03)], 6)
    for x in (-0.02, 0.06):
        dial = Mesh()
        lathe(dial, (0, 0, 0), [(0.032, 0.0), (0.03, 0.01), (0.0, 0.01)], 14)
        place(m["dial"], dial, (x - 0.02, 0.385, -0.168), (-90, 0, 0))
        block(m["handle"], x - 0.0215, x - 0.0185, 0.385, 0.408, -0.181, -0.178)
    for x in (-0.24, 0.24):
        knob = Mesh()
        lathe(knob, (0, 0, 0), [(0.02, 0.0), (0.018, 0.03), (0.0, 0.03)], 8)
        place(m["handle"], knob, (x, 0.385, -0.168), (-90, 0, 0))
        path_tube(m["steel"], [(x * 1.15, 0.33, -0.14), (x * 1.24, 0.25, -0.19), (x * 1.2, 0.14, -0.21)], 0.007, 5)
    for i, x in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        for k in range(2 if i % 2 else 1):
            lathe(m["china"], (x, 0.476 + k * 0.045, 0.05), [(0.0, 0.0), (0.024, 0.0), (0.042, 0.03), (0.045, 0.06), (0.04, 0.06), (0.0, 0.02)], 10)
    for x in (-0.27, 0.27):
        for z in (-0.17, 0.15):
            lathe(m["steel"], (x, 0, z), [(0.02, 0.0), (0.02, 0.05)], 8)
    m.write()

    m = model("grinder")
    block(m["body"], -0.08, 0.08, 0.0, 0.27, -0.1, 0.1)
    block(m["steel"], -0.05, 0.05, 0.03, 0.045, -0.17, -0.1)
    block(m["steel"], -0.03, 0.03, 0.17, 0.22, -0.16, -0.1)
    lathe(m["body"], (0, 0.27, 0), [(0.06, 0.0), (0.07, 0.03), (0.0, 0.03)], 12)
    lathe(m["bean"], (0, 0.3, 0), [(0.045, 0.0), (0.086, 0.1), (0.0, 0.11)], 12)
    lathe(m["jar"], (0, 0.3, 0), [(0.047, 0.0), (0.105, 0.14), (0.1, 0.15)], 12)
    lathe(m["body"], (0, 0.45, 0), [(0.105, 0.0), (0.1, 0.015), (0.0, 0.02)], 12)
    m.write()

    # ドリップの台。サーバーとドリッパー
    m = model("dripper")
    block(m["wood"], -0.16, 0.16, 0.0, 0.02, -0.09, 0.09)
    for x in (-0.14, 0.14):
        block(m["wood"], x - 0.01, x + 0.01, 0.02, 0.24, -0.015, 0.015)
    block(m["wood"], -0.16, 0.16, 0.235, 0.25, -0.06, 0.06)
    for x, fill in ((-0.07, 0.6), (0.07, 0.3)):
        lathe(m["glass"], (x, 0.02, 0), [(0.0, 0.0), (0.05, 0.0), (0.056, 0.05), (0.03, 0.11), (0.034, 0.13)], 12)
        lathe(m["coffee"], (x, 0.022, 0), [(0.0, 0.0), (0.0505, 0.0), (0.0565, 0.05 * fill * 1.6), (0.0, 0.05 * fill * 1.6 + 0.001)], 12)
        lathe(m["china"], (x, 0.25, 0), [(0.05, 0.0), (0.05, 0.008), (0.02, 0.01), (0.058, 0.085), (0.054, 0.085), (0.03, 0.05), (0.0, 0.05)], 12)
        lathe(m["paper"], (x, 0.25, 0), [(0.05, 0.072), (0.06, 0.098)], 12)
        lathe(m["coffee"], (x, 0.25, 0), [(0.052, 0.074), (0.0, 0.07)], 12)
    m.write()

    # 細口のやかん
    m = model("kettle")
    lathe(m["steel"], (0, 0, 0), [(0.0, 0.0), (0.075, 0.0), (0.08, 0.02), (0.055, 0.11), (0.03, 0.125), (0.0, 0.13)], 14)
    lathe(m["handle"], (0, 0.13, 0), [(0.012, 0.0), (0.014, 0.015), (0.0, 0.02)], 8)
    path_tube(m["steel"], [(0.07, 0.03, 0), (0.12, 0.05, 0), (0.12, 0.12, 0), (0.17, 0.15, 0)], 0.009, 6, 0.006)
    path_tube(m["handle"], [(-0.055, 0.1, 0), (-0.11, 0.12, 0), (-0.12, 0.07, 0), (-0.1, 0.03, 0)], 0.009, 5)
    m.write()

    # ケーキのケース。原点は下の真ん中
    m = model("cake_case", "wood")
    w, h, dz = 0.5, 0.42, 0.2
    block(m["wood"], -w, w, 0.0, 0.035, -dz, dz)
    block(m["wood"], -w, w, h, h + 0.02, -dz, dz)
    for x in (-w, w - 0.012):
        for z in (-dz, dz - 0.012):
            block(m["brass"], x, x + 0.012, 0.035, h, z, z + 0.012)
    block(m["shelf"], -w + 0.012, w - 0.012, 0.215, 0.222, -dz + 0.03, dz - 0.012)
    m.write()
    m = model("cakes")
    def plate(x, y, z, r=0.065):
        lathe(m["china"], (x, y, z), [(0.0, 0.0), (r * 0.6, 0.0), (r, 0.01), (r * 0.95, 0.012), (0.0, 0.006)], 12)
    def slice_of(x, y, z, layers, turned):
        """三角に切ったケーキ。layers は (色, 厚み)"""
        base = 0.0
        for part, thick in layers:
            wedge = Mesh()
            a, b, c = (0.0, -0.055), (0.042, 0.05), (-0.042, 0.05)
            for (px, pz), (qx, qz) in ((a, b), (b, c), (c, a)):
                wedge.flat((qx, base, qz), (px, base, pz), (px, base + thick, pz), (qx, base + thick, qz))
            wedge.flat((a[0], base + thick, a[1]), (c[0], base + thick, c[1]), (b[0], base + thick, b[1]))
            place(m[part], wedge, (x, y + 0.008, z), (0, turned, 0))
            base += thick
        return y + 0.008 + base
    short = (("sponge", 0.018), ("cream", 0.01), ("sponge", 0.018), ("cream", 0.012))
    choco = (("choco", 0.018), ("cream", 0.006), ("choco", 0.018), ("cream", 0.006), ("choco", 0.012))
    for k in range(4):
        x, y, z = -0.38 + k * 0.17, 0.222, -0.04 + 0.03 * (k % 2)
        plate(x, y, z)
        tall = slice_of(x, y, z, short if k % 2 == 0 else choco, 25 - 12 * k)
        lathe(m["berry" if k % 2 == 0 else "cream"], (x, tall, z + 0.015), [(0.013, 0.0), (0.015, 0.008), (0.0, 0.024)], 8)
    for k in range(3):
        plate(0.31 + 0.055 * k - 0.02, 0.222, -0.08 + 0.09 * k, 0.05)
        lathe(m["choco"], (0.29 + 0.055 * k, 0.23, -0.08 + 0.09 * k), [(0.022, 0.0), (0.03, 0.03), (0.0, 0.045)], 9)
    # 下の段は、丸いタルトとチーズケーキ、マフィン
    lathe(m["china"], (-0.27, 0.035, 0.0), [(0.05, 0.0), (0.05, 0.012), (0.15, 0.018), (0.15, 0.022), (0.0, 0.022)], 18)
    lathe(m["crust"], (-0.27, 0.057, 0.0), [(0.11, 0.0), (0.13, 0.035), (0.12, 0.035), (0.118, 0.025)], 18)
    lathe(m["lemon"], (-0.27, 0.057, 0.0), [(0.119, 0.026), (0.0, 0.03)], 18)
    for k in range(8):
        a = 2 * math.pi * k / 8
        lathe(m["cream"], (-0.27 + 0.085 * math.cos(a), 0.083, 0.085 * math.sin(a)), [(0.017, 0.0), (0.013, 0.014), (0.0, 0.026)], 7)
    lathe(m["china"], (0.05, 0.035, 0.02), [(0.04, 0.0), (0.12, 0.008), (0.12, 0.012), (0.0, 0.012)], 16)
    lathe(m["crust"], (0.05, 0.047, 0.02), [(0.1, 0.0), (0.1, 0.05), (0.0, 0.052)], 16)
    for k in range(9):
        a = 2.4 * k
        lathe(m["berry" if k % 3 else "blue"], (0.05 + 0.024 * math.sqrt(k) * math.cos(a), 0.098, 0.02 + 0.024 * math.sqrt(k) * math.sin(a)), [(0.012, 0.0), (0.014, 0.008), (0.0, 0.02)], 7)
    for k in range(5):
        x, z = 0.27 + 0.085 * (k % 3), -0.08 + 0.11 * (k // 3) + 0.02 * (k % 2)
        lathe(m["paper"], (x, 0.035, z), [(0.0, 0.0), (0.025, 0.0), (0.033, 0.035)], 10)
        cushion(m["crust" if k % 2 else "choco"], (x, 0.075, z), (0.082, 0.045, 0.082), 0.9, 10, 6)
    m.write()
    m = model("case_glass", "pane")
    m["pane"].flat((w, 0.035, -dz), (-w, 0.035, -dz), (-w, h, -dz), (w, h, -dz))
    m.write()

    # 棚と作業台の小物
    rng = random.Random(5)
    m = model("jars")
    for x, r, h, part, fill in ((-0.62, 0.05, 0.17, "bean", 0.8), (-0.49, 0.05, 0.17, "bean_light", 0.6), (-0.36, 0.05, 0.17, "tea", 0.7), (-0.21, 0.065, 0.22, "cookie", 0.75), (-0.04, 0.042, 0.13, "honey", 0.9), (0.06, 0.042, 0.13, "jam", 0.9)):
        jar(m, (x, 0, 0), r, h, part, fill)
    m.write()
    m = model("shelf_cups")
    for i in range(7):
        x = i * 0.115
        part = ("cup_a", "cup_b", "china", "cup_c")[i % 4]
        for k in range(1 + (i % 3 == 1)):
            lathe(m[part], (x, k * 0.065, 0), [(0.0, 0.0), (0.034, 0.0), (0.04, 0.075), (0.035, 0.075), (0.033, 0.02), (0.0, 0.02)], 10)
            path_tube(m[part], [(x + 0.037, k * 0.065 + 0.06, 0), (x + 0.06, k * 0.065 + 0.052, 0), (x + 0.057, k * 0.065 + 0.025, 0), (x + 0.035, k * 0.065 + 0.018, 0)], 0.005, 4)
    m.write()
    m = model("bottles")
    for i, (part, r, h) in enumerate((("green", 0.034, 0.27), ("amber", 0.03, 0.24), ("clear", 0.032, 0.25), ("amber", 0.034, 0.2))):
        x = i * 0.09
        lathe(m[part], (x, 0, 0), [(0.0, 0.0), (r, 0.0), (r, h * 0.55), (r * 0.36, h * 0.75), (r * 0.36, h * 0.94)], 10)
        lathe(m["cork"], (x, h * 0.94, 0), [(r * 0.4, 0.0), (r * 0.4, 0.02), (0.0, 0.02)], 8)
        lathe(m["label"], (x, 0, 0), [(r * 1.02, h * 0.15), (r * 1.02, h * 0.42)], 10)
    m.write()

    m = model("menu", "menu")
    block(m["wood"], -0.79, 0.79, -0.385, 0.385, 0.0, 0.03)
    m["menu"].flat((0.75, -0.348, -0.002), (-0.75, -0.348, -0.002), (-0.75, 0.348, -0.002), (0.75, 0.348, -0.002))
    for x in (-0.6, 0.6):
        tube(m["iron"], (x, 0.38, 0.015), (x, 0.9, 0.015), 0.006, 0.006, 4)
    m.write()
    m = model("a_sign", "art")
    for s in (-1, 1):
        face, art = Mesh(), Mesh()
        block(face, -0.25, 0.25, 0.0, 0.85, -0.012, 0.012)
        place(m["wood"], face, (0, 0.0, s * 0.17), (s * -11, 0, 0))
        if s < 0:
            art.flat((0.2, 0.12, -0.014), (-0.2, 0.12, -0.014), (-0.2, 0.8, -0.014), (0.2, 0.8, -0.014))
            place(m["art"], art, (0, 0.0, -0.17), (11, 0, 0))
    m.write()

    m = model("stool")
    lathe(m["seat"], (0, 0.68, 0), [(0.0, 0.0), (0.155, 0.0), (0.165, 0.015), (0.155, 0.035), (0.0, 0.035)], 16)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        tube(m["iron"], (math.cos(a) * 0.2, 0, math.sin(a) * 0.2), (math.cos(a) * 0.1, 0.69, math.sin(a) * 0.1), 0.012, 0.012, 5)
    path_tube(m["iron"], [(math.cos(a) * 0.165, 0.24, math.sin(a) * 0.165) for a in (2 * math.pi * i / 16 for i in range(17))], 0.009, 4)
    m.write()

    # カウンターの上の細かい物
    m = model("counter_props", "latte")
    cup(m, (0.0, 0, 0))
    cup(m, (0.2, 0, 0.06), 0.95)
    lathe(m["jar"], (0.46, 0, 0.1), [(0.0, 0.0), (0.045, 0.0), (0.05, 0.1), (0.045, 0.12)], 10)
    for k in range(6):
        lathe(m["coin"], (0.46 + 0.012 * math.cos(k * 2.4), 0.004 + 0.008 * k, 0.1 + 0.012 * math.sin(k * 2.4)), [(0.022, 0.0), (0.022, 0.005), (0.0, 0.005)], 8)
    block(m["card"], 0.42, 0.5, 0.0, 0.06, 0.02, 0.024)
    lathe(m["brass"], (-0.28, 0, -0.03), [(0.045, 0.0), (0.042, 0.006), (0.036, 0.03), (0.012, 0.045), (0.006, 0.055), (0.0, 0.058)], 12)
    m.write()


# ------------------------------ 客席 ------------------------------

def build_seats():
    m = model("table")
    lathe(m["marble"], (0, 0.71, 0), [(0.0, 0.0), (0.35, 0.0), (0.36, 0.012), (0.35, 0.028), (0.0, 0.028)], 24)
    lathe(m["iron"], (0, 0, 0), [(0.03, 0.06), (0.024, 0.1), (0.024, 0.62), (0.05, 0.71)], 10)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        c, s = math.cos(a), math.sin(a)
        path_tube(m["iron"], [(c * 0.02, 0.24, s * 0.02), (c * 0.1, 0.12, s * 0.1), (c * 0.2, 0.07, s * 0.2), (c * 0.29, 0.015, s * 0.29)], 0.015, 6)
        path_tube(m["iron"], [(c * 0.02, 0.58, s * 0.02), (c * 0.13, 0.64, s * 0.13), (c * 0.22, 0.705, s * 0.22)], 0.01, 5)
    m.write()

    # 曲げ木の椅子。背が +Z
    m = model("chair", "check")
    lathe(m["wood"], (0, 0.44, 0), [(0.0, 0.0), (0.19, 0.0), (0.2, 0.014), (0.19, 0.03), (0.0, 0.03)], 18)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        tube(m["wood"], (math.cos(a) * 0.23, 0, math.sin(a) * 0.23), (math.cos(a) * 0.16, 0.45, math.sin(a) * 0.16), 0.013, 0.017, 6)
    path_tube(m["wood"], [(math.cos(a) * 0.165, 0.22, math.sin(a) * 0.165) for a in (2 * math.pi * i / 14 for i in range(15))], 0.008, 4)
    for w, h, r in ((0.17, 0.44, 0.0145), (0.1, 0.33, 0.011)):
        path_tube(m["wood"], [(math.cos(a) * w, 0.45 + math.sin(a) ** 0.7 * h if 0 < a < math.pi else 0.45, 0.15 + 0.07 * (math.sin(a) ** 0.7 if 0 < a < math.pi else 0.0)) for a in (math.pi * i / 14 for i in range(15))], r, 6)
    cushion(m["check"], (0, 0.49, 0), (0.35, 0.055, 0.35), 0.55, 16, 6)
    m.write()

    m = model("rug", "rug")
    disc(m["rug"], (0, 0.011, 0), 1.15, 40)
    lathe(m["edge"], (0, 0, 0), [(1.165, 0.0), (1.15, 0.011)], 40)
    m.write()

    # 窓際の席の上
    m = model("table_a", "latte", "page")
    cup(m, (-0.12, 0, -0.1), 1.1)
    lathe(m["china"], (0.14, 0, -0.14), [(0.0, 0.0), (0.06, 0.0), (0.095, 0.012), (0.09, 0.014), (0.0, 0.006)], 16)
    wedge = Mesh()
    a, b, c = (0.0, -0.06), (0.045, 0.05), (-0.045, 0.05)
    for part, y0, y1 in (("crust", 0.0, 0.012), ("lemon", 0.012, 0.038), ("cream", 0.038, 0.05)):
        wedge = Mesh()
        for (px, pz), (qx, qz) in ((a, b), (b, c), (c, a)):
            wedge.flat((qx, y0, qz), (px, y0, pz), (px, y1, pz), (qx, y1, qz))
        wedge.flat((a[0], y1, a[1]), (c[0], y1, c[1]), (b[0], y1, b[1]))
        place(m[part], wedge, (0.14, 0.008, -0.14), (0, 40, 0))
    fork = Mesh()
    tube(fork, (0, 0, -0.06), (0, 0, 0.05), 0.003, 0.004, 4)
    block(fork, -0.009, 0.009, -0.002, 0.002, 0.05, 0.085)
    place(m["brass"], fork, (0.215, 0.014, -0.1), (0, 20, 0))
    book = Mesh()
    for s in (-1, 1):
        sheet(book, lambda u, v, s=s: (s * 0.14 * (v if s > 0 else 1 - v), 0.008 + 0.014 * math.sin(math.pi * min((v if s > 0 else 1 - v) * 1.3, 1.0)), -0.1 + 0.2 * u), 1, 6)
    place(m["page"], book, (0, 0, 0))
    m.parts["page"], pages = Mesh(), m.parts["page"]
    m["page"].has_uv = True
    place(m["page"], pages, (-0.03, 0, 0.14))
    block(m["cover"], -0.175, 0.115, 0.0, 0.007, 0.035, 0.245)
    lathe(m["vase"], (0.2, 0, 0.1), [(0.0, 0.0), (0.024, 0.0), (0.032, 0.03), (0.014, 0.075), (0.018, 0.09)], 10)
    rng = random.Random(2)
    for k in range(5):
        a = 2.4 * k
        tip = (0.2 + math.cos(a) * 0.045, 0.2 + 0.03 * (k % 3), 0.1 + math.sin(a) * 0.045)
        tube(m["stem"], (0.2, 0.08, 0.1), tip, 0.0025, 0.0025, 4)
        for j in range(6):
            b = a + math.pi * j / 3
            leaf(m["petal"], tip, add(tip, (math.cos(b) * 0.024, 0.004, math.sin(b) * 0.024)), 0.017, 0.003, 0.1, 2)
        lathe(m["lemon"], add(tip, (0, 0.002, 0)), [(0.007, 0.0), (0.0, 0.006)], 6)
    m.write()

    # もう 1 つの席の上
    m = model("table_b")
    for i, (part, w, d, r) in enumerate((("book_a", 0.2, 0.14, 12), ("book_b", 0.18, 0.13, -6), ("book_c", 0.17, 0.12, 20))):
        cover, pages = Mesh(), Mesh()
        block(cover, -w / 2, w / 2, 0.0, 0.028, -d / 2, d / 2)
        block(pages, -w / 2 + 0.004, w / 2 + 0.002, 0.004, 0.024, -d / 2 - 0.001, d / 2 - 0.004)
        place(m[part], cover, (-0.1, i * 0.0285, 0.08), (0, r, 0))
        place(m["paper"], pages, (-0.1, i * 0.0285, 0.08), (0, r, 0))
    lathe(m["soda"], (0.12, 0, -0.06), [(0.0, 0.0), (0.03, 0.0), (0.036, 0.1), (0.0, 0.1)], 12)
    lathe(m["jar"], (0.12, 0, -0.06), [(0.036, 0.1), (0.039, 0.135)], 12)
    cushion(m["cream"], (0.12, 0.118, -0.06), (0.06, 0.05, 0.06), 0.9, 10, 6)
    lathe(m["berry"], (0.12, 0.14, -0.06), [(0.0, 0.0), (0.012, 0.01), (0.0, 0.022)], 8)
    tube(m["straw"], (0.105, 0.09, -0.05), (0.075, 0.21, -0.03), 0.004, 0.004, 5)
    m.write()

    # 古いラジオ。正面は -Z
    m = model("radio")
    cushion(m["wood"], (0, 0.125, 0), (0.36, 0.25, 0.17), 0.22, 24, 8)
    block(m["cloth"], -0.145, 0.02, 0.045, 0.205, -0.091, -0.08)
    for k in range(6):
        block(m["brass"], -0.135 + k * 0.027, -0.128 + k * 0.027, 0.05, 0.2, -0.095, -0.09)
    block(m["glow"], 0.04, 0.15, 0.135, 0.2, -0.09, -0.08)
    block(m["dark"], 0.09, 0.094, 0.135, 0.2, -0.093, -0.09)
    for x in (0.065, 0.125):
        knob = Mesh()
        lathe(knob, (0, 0, 0), [(0.02, 0.0), (0.017, 0.018), (0.0, 0.018)], 10)
        place(m["brass"], knob, (x, 0.08, -0.086), (-90, 0, 0))
    tube(m["brass"], (0.14, 0.24, 0.03), (0.27, 0.52, 0.05), 0.004, 0.002, 4)
    path_tube(m["dark"], [(-0.1, 0.24, 0), (-0.09, 0.285, 0), (0.09, 0.285, 0), (0.1, 0.24, 0)], 0.008, 5)
    m.write()

    # 革の椅子。正面は -Z
    m = model("armchair", "check")
    cushion(m["leather"], (0, 0.3, 0), (0.66, 0.24, 0.62), 0.35, 20, 8)
    cushion(m["leather"], (0, 0.46, -0.03), (0.5, 0.14, 0.52), 0.4, 18, 7)
    back = Mesh()
    cushion(back, (0, 0.33, 0), (0.62, 0.68, 0.16), 0.4, 18, 10)
    place(m["leather"], back, (0, 0.36, 0.27), (14, 0, 0))
    for s in (-1, 1):
        cushion(m["leather"], (s * 0.34, 0.47, 0.0), (0.13, 0.26, 0.6), 0.5, 14, 8)
        for z in (-0.24, 0.25):
            tube(m["wood"], (s * 0.28, 0.0, z), (s * 0.26, 0.2, z), 0.014, 0.022, 6)
    puff = Mesh()
    cushion(puff, (0, 0, 0), (0.34, 0.34, 0.13), 0.42, 16, 10)
    place(m["check"], puff, (0.05, 0.68, 0.1), (12, 0, 9))
    m.write()

    m = model("sacks", "sack")
    rng = random.Random(3)
    for x, z, r, h in ((0.0, 0.0, 12, 0.5), (0.42, 0.1, -14, 0.44)):
        body = Mesh()
        cushion(body, (0, h / 2, 0), (0.38, h, 0.3), 0.5, 18, 10)
        place(m["sack"], body, (x, 0, z), (0, r, 0))
        cushion(m["bean"], (x, h - 0.02, z), (0.27, 0.07, 0.21), 0.9, 12, 5)
        path_tube(m["rim"], [(x + math.cos(a) * 0.15, h - 0.01 + 0.012 * math.sin(a * 5), z + math.sin(a) * 0.12) for a in (2 * math.pi * i / 18 for i in range(19))], 0.022, 6)
    m.write()

    m = model("watering_can")
    lathe(m["tin"], (0, 0, 0), [(0.0, 0.0), (0.1, 0.0), (0.09, 0.2), (0.08, 0.2), (0.085, 0.02), (0.0, 0.02)], 14)
    tube(m["tin"], (0.085, 0.05, 0), (0.27, 0.24, 0), 0.02, 0.013, 7)
    rose = Mesh()
    lathe(rose, (0, 0, 0), [(0.014, 0.0), (0.045, 0.04), (0.0, 0.05)], 10)
    place(m["tin"], rose, (0.262, 0.232, 0), (0, 0, -52))
    path_tube(m["tin"], [(0.05, 0.19, 0), (0.0, 0.3, 0), (-0.1, 0.27, 0), (-0.13, 0.15, 0), (-0.095, 0.05, 0)], 0.009, 5)
    m.write()

    # 段になった鉢の台。正面は -Z
    m = model("plant_stand", "wood")
    for k in range(3):
        block(m["wood"], -0.75, 0.75, 0.26 + 0.27 * k, 0.29 + 0.27 * k, -0.42 + 0.28 * k, -0.14 + 0.28 * k)
        for x in (-0.72, 0.68):
            block(m["leg"], x, x + 0.04, 0.0, 0.26 + 0.27 * k, -0.4 + 0.28 * k, -0.36 + 0.28 * k)
    m.write()


# ------------------------------ 植物 ------------------------------

def build_plants():
    rng = random.Random(12)
    m = model("fiddle_tree")
    top = pot(m, 0.2, 0.36)
    for k, (dx, dz, h) in enumerate(((0.0, 0.0, 1.9), (0.06, -0.05, 1.5), (-0.07, 0.04, 1.2))):
        path_tube(m["bark"], [(dx, top, dz), (dx * 2, top + h * 0.5, dz * 2), (dx * 4, top + h, dz * 4)], 0.022, 7, 0.012)
        for i in range(round(h * 11)):
            t = 0.28 + 0.72 * i / (h * 11)
            a, size = 2.4 * i + k, rng.uniform(0.2, 0.32)
            p = (dx * (1 + 3 * t), top + h * t, dz * (1 + 3 * t))
            leaf(m["leaf" if i % 3 else "leaf_dark"], add(p, (math.cos(a) * 0.03, 0.02, math.sin(a) * 0.03)), add(p, (math.cos(a) * size, size * 0.5, math.sin(a) * size)), size * 0.72, size * 0.35, 0.15, 4)
    m.write()

    m = model("palm")
    top = pot(m, 0.19, 0.34)
    for k in range(4):
        a = 1.7 * k
        tube(m["stem"], (math.cos(a) * 0.05, top, math.sin(a) * 0.05), (math.cos(a) * 0.09, top + 0.5, math.sin(a) * 0.09), 0.018, 0.012, 6)
    fronds = Model(FOLDER, "fronds")
    fern(fronds, rng, 0.0, 1.05, 11, 0.15)
    for part, mesh in fronds.parts.items():
        place(m[part], mesh, (0, top + 0.45, 0), (0, 0, 0), (1.0, 1.7, 1.0))
    m.write()

    m = model("monstera")
    broad_plant(m, rng, pot(m, 0.17, 0.3), 0.95, 17, 0.28, 0.26, 0.45)
    m.write()
    m = model("fern_pot")
    fern(m, rng, pot(m, 0.095, 0.15), 0.36, 17, 0.45)
    m.write()
    m = model("snake_plant")
    blade_plant(m, rng, pot(m, 0.095, 0.17), 0.58, 12, 0.055, 0.14)
    m.write()

    # 小さい多肉の鉢
    m = model("succulent")
    top = pot(m, 0.055, 0.08)
    for ring, (count, r, rise) in enumerate(((8, 0.055, 0.012), (6, 0.04, 0.028), (4, 0.022, 0.038))):
        for k in range(count):
            a = 2 * math.pi * (k + ring * 0.5) / count
            leaf(m["leaf" if ring != 1 else "leaf_dark"], (0, top + 0.01 * ring, 0), (math.cos(a) * r, top + rise, math.sin(a) * r), 0.032, 0.0, 0.3, 2)
    m.write()
    m = model("cactus")
    top = pot(m, 0.06, 0.09)
    for x, h, r in ((0.0, 0.2, 0.034), (0.04, 0.11, 0.02), (-0.035, 0.08, 0.018)):
        lathe(m["leaf"], (x, top, 0), [(r * 0.8, -0.01), (r, h * 0.3), (r, h * 0.7), (r * 0.6, h * 0.94), (0.0, h)], 8, False)
    lathe(m["flower"], (0, top + 0.2, 0), [(0.004, -0.004), (0.02, 0.014), (0.0, 0.006)], 6, False)
    m.write()
    m = model("flower_pot")
    top = pot(m, 0.08, 0.13)
    for k in range(16):
        a, r, h = 2.4 * k, 0.018 * math.sqrt(k), rng.uniform(0.1, 0.18)
        tip = (math.cos(a) * r * 1.6, top + h, math.sin(a) * r * 1.6)
        tube(m["stem"], (math.cos(a) * r, top, math.sin(a) * r), tip, 0.003, 0.003, 4)
        leaf(m["leaf"], (math.cos(a) * r, top, math.sin(a) * r), (math.cos(a) * (r + 0.09), top + h * 0.6, math.sin(a) * (r + 0.09)), 0.045, 0.02, 0.2, 2)
        cushion(m["flower"], add(tip, (0, 0.008, 0)), (0.045, 0.03, 0.045), 0.95, 7, 4)
    m.write()

    def hang(m, top_of_rope, r=0.1):
        for k in range(3):
            a = 2 * math.pi * k / 3
            path_tube(m["rope"], [(math.cos(a) * r, 0.13, math.sin(a) * r), (0.0, 0.5, 0.0)], 0.0045, 4)
        tube(m["rope"], (0, 0.49, 0), (0, top_of_rope, 0), 0.006, 0.006, 4)
    m = model("hanging_pothos")
    top = pot(m, 0.1, 0.15, False)
    broad_plant(m, rng, top, 0.15, 11, 0.11, 0.085, 0.95)
    for a, length in ((0.5, 0.5), (1.6, 0.34), (2.8, 0.6), (4.0, 0.44), (5.2, 0.3)):
        x, z = math.cos(a), math.sin(a)
        vine(m, rng, [(x * 0.07, top, z * 0.07), (x * 0.125, top - 0.01, z * 0.125)] + [(x * 0.14 + 0.014 * math.sin(k * 1.7), top - 0.02 - length * k / 5, z * 0.14) for k in range(1, 6)], 0.075, 0.045)
    hang(m, 0.95)
    m.write()
    m = model("hanging_fern")
    fern(m, rng, pot(m, 0.1, 0.14, False), 0.4, 19, 0.75)
    hang(m, 0.95)
    m.write()
    # 玉の連なる多肉
    m = model("hanging_pearls")
    top = pot(m, 0.085, 0.12, False)
    for k in range(15):
        a = 2.4 * k
        length, x, z = rng.uniform(0.2, 0.55), math.cos(a) * 0.092, math.sin(a) * 0.092
        for i in range(round(length / 0.026)):
            lathe(m["leaf" if (i + k) % 3 else "leaf_dark"], (x + 0.008 * math.sin(i * 1.9 + k), top - i * 0.026, z + 0.008 * math.cos(i * 2.3)), [(0.0, -0.011), (0.011, 0.0), (0.0, 0.011)], 5, False)
    hang(m, 0.95, 0.085)
    m.write()

    # 梁と柱に絡むつる
    m = model("ivy")
    def garland(a, b, sag, size=0.07):
        n = 12
        points = [tuple(p + (q - p) * i / n + (0.03 * math.sin(i * 2.1) if axis != 1 else -sag * math.sin(math.pi * i / n) ** 0.5) for axis, (p, q) in enumerate(zip(a, b))) for i in range(n + 1)]
        vine(m, rng, points, size, 0.048, True)
    garland((-2.4, EAVE + 0.03, 2.9), (-2.4, EAVE + 0.03, -1.0), 0.05)
    garland((-3.5, EAVE + 0.02, 2.92), (0.4, EAVE + 0.02, 2.92), 0.06)
    garland((-3.55, SILL + 0.1, 2.9), (-3.5, EAVE, 2.9), 0.0)
    garland((-3.5, EAVE, -2.9), (-3.5, EAVE, 2.0), 0.07)
    garland((2.4, EAVE + 0.03, 2.9), (2.4, EAVE + 0.03, 0.6), 0.06)
    for x, z, length in ((-2.4, 1.9, 0.5), (-2.4, 0.4, 0.35), (-1.5, 2.9, 0.4), (-3.5, 0.2, 0.42), (2.4, 1.7, 0.45), (-3.5, -1.9, 0.5)):
        vine(m, rng, [(x + 0.012 * math.sin(k * 1.7), EAVE - length * k / 5, z) for k in range(6)], 0.065, 0.045, True)
    m.write()


# ------------------------------ 庭 ------------------------------

def clump(mesh, center, size, rng, far=False):
    """遠くの枝葉に使う、面の少ない塊。far は、もっと遠い物用"""
    piece = Mesh()
    profile = ((0.0, -0.7), (0.95, -0.1), (0.72, 0.5), (0.0, 0.85)) if far else ((0.0, -0.75), (0.8, -0.4), (0.98, 0.2), (0.55, 0.68), (0.0, 0.85))
    lathe(piece, (0, 0, 0), [(size * r * rng.uniform(0.88, 1.12), size * y) for r, y in profile], 6 if far else 7, False)
    place(mesh, piece, center, (rng.uniform(-15, 15), rng.uniform(0, 50), 0))


def build_garden():
    m, rng = model("garden", "lawn"), random.Random(19)
    m["lawn"].flat((-60, -0.09, 60), (60, -0.09, 60), (60, -0.09, -60), (-60, -0.09, -60))
    for k in range(9):
        wobble = lambda a, k=k: 0.85 + 0.25 * noise3(math.cos(a) + k * 3, 0.0, math.sin(a))
        disc(m["stone"], (0.35 * math.sin(k * 1.1), -0.07, -3.95 - k * 0.78), 0.36, 9, 0.8, wobble)
    for i in range(84):
        side = i % 4
        t = -14 + (i // 4) * 1.35
        x, z, r = ((t, 11.0, 0), (t, -13.0, 0), (-12.5, t * 0.9, 90), (12.5, t * 0.9, 90))[side]
        if side == 1 and abs(x) < 1.2:
            continue
        slat = Mesh()
        boards = [(-0.05, 0.05, -0.1, 1.0, -0.02)] + [(-0.68, 0.68, y, y + 0.07, 0.02) for y in (0.3, 0.7)] + [(dx - 0.045, dx + 0.045, 0.05, 0.92, -0.015) for dx in (-0.45, -0.225, 0.225, 0.45)]
        for x0, x1, y0, y1, depth in boards:
            corners = [(x1, y0, depth), (x0, y0, depth), (x0, y1, depth), (x1, y1, depth)]
            slat.flat(*corners)
            slat.flat(*reversed(corners))
        place(m["fence"], slat, (x, 0, z), (0, r, 0))
    m.write()

    # 温室のすぐ外の植え込み
    m = model("beds")
    for i in range(120):
        side = rng.choice((0, 0, 1, 1, 2, 3))
        t = rng.uniform(-1, 1)
        x, z = ((t * W, D + rng.uniform(0.35, 1.5)), (-W - rng.uniform(0.35, 1.5), t * D), (W + rng.uniform(0.35, 1.3), t * D), ((0.9 + abs(t) * 2.9) * (1 if t > 0 else -1), -D - rng.uniform(0.35, 1.1)))[side]
        size = rng.uniform(0.14, 0.34)
        clump(m[rng.choice(("bush", "bush", "bush_dark"))], (x, size * 0.6, z), size, rng)
        for k in range(rng.choice((0, 3, 5))):
            a = rng.uniform(0, 6.28)
            cushion(m[("flower_a", "flower_b", "flower_c")[i % 3]], (x + math.cos(a) * size * 0.7, size * rng.uniform(1.0, 1.45), z + math.sin(a) * size * 0.7), (0.095, 0.068, 0.095), 0.9, 4, 2)
    m.write()

    m = model("far_trees")
    def crown(x, y, z, size, count, far=False):
        """小さい塊を球の形に集めた枝葉。上ほど明るい"""
        for k in range(count):
            up = 1 - 2 * (k + 0.5) / count
            a, flat = 2.4 * k + x, math.sqrt(1 - up * up)
            part = "leaf_light" if up > 0.45 else "leaf" if up > -0.3 else "leaf_dark"
            clump(m[part], (x + math.cos(a) * flat * size, y + up * size * 0.8, z + math.sin(a) * flat * size), size * rng.uniform(0.36, 0.52), rng, far)
    for i in range(34):
        a, r = 2 * math.pi * i / 34 + rng.uniform(-0.05, 0.05), rng.uniform(17, 27)
        x, z, size = math.cos(a) * r, math.sin(a) * r, rng.uniform(1.6, 2.7)
        tube(m["bark"], (x, -0.2, z), (x, size * 1.7, z), 0.2, 0.13, 6)
        crown(x, size * 1.95, z, size, 17, True)
    # 柵の向こうの生け垣
    for i in range(96):
        a = 2 * math.pi * i / 96
        r = 15.2 + 0.5 * math.sin(i * 2.3)
        clump(m["leaf_dark" if i % 3 else "leaf"], (math.cos(a) * r, 0.5, math.sin(a) * r), rng.uniform(0.75, 1.1), rng, True)
    m.write()
    m = model("trees")
    # 近くの 2 本。枝が温室に掛かる
    for x, z, size in ((-6.4, 4.8, 1.5), (4.8, 6.2, 1.7), (-7.4, -2.6, 1.4)):
        path_tube(m["bark"], [(x, -0.2, z), (x + 0.2, size, z), (x, size * 1.9, z)], 0.17, 7, 0.1)
        crown(x, size * 2.3, z, size * 1.1, 34)
    m.write()

    for side in (1, -1):
        m = model(f"butterfly_wing_{'lr'[side < 0]}")
        outline = [(0.0, 0.012), (0.035, 0.04), (0.052, 0.032), (0.046, 0.006), (0.038, -0.006), (0.042, -0.026), (0.022, -0.036), (0.0, -0.012)]
        points = [(side * x, 0.0, z) for x, z in outline]
        inner = [(side * (x * 0.78 + 0.004), 0.0, z * 0.78) for x, z in outline]
        faces = [("wing", inner)] + [("edge", [points[i], points[i + 1], inner[i + 1], inner[i]]) for i in range(len(points) - 1)]
        for part, corners in faces:
            m[part].flat(*corners)
            m[part].flat(*reversed(corners))
        m.write()
    m = model("butterfly_body")
    tube(m["edge"], (0, 0, -0.03), (0, 0, 0.03), 0.0035, 0.005, 5)
    m.write()


# ------------------------------ 空とパーティクル ------------------------------

SUN = tuple(-c for c in direction_to(SUN_PITCH, SUN_YAW))


def sky_color(d):
    """白い雲の浮く、午後の青空"""
    x, y, z = d
    t = min(max(y, 0.0), 1.0) ** 0.6
    color = [a + (b - a) * t for a, b in zip((0.74, 0.78, 0.68), (0.09, 0.3, 0.64))]
    if y > 0.02:
        k = 1.0 / (y + 0.35)
        cloud = noise3(x * k * 1.5 + 8, 2.0, z * k * 1.5) * 0.6 + noise3(x * k * 3.6, 6.0, z * k * 3.6) * 0.28 + noise3(x * k * 8, 1.0, z * k * 8) * 0.12
        cover = min(max((cloud - 0.54) * 9.0, 0.0), 1.0)
        shade = min(max((cloud - 0.6) * 4.0, 0.0), 1.0)
        lit = [a + (b - a) * shade for a, b in zip((1.0, 0.94, 0.82), (0.72, 0.7, 0.68))]
        color = [c + (v - c) * cover * 0.9 for c, v in zip(color, lit)]
    near = max(dot(d, SUN), 0.0)
    return [c + g * near ** 14 * 0.35 for c, g in zip(color, (1.0, 0.85, 0.55))]


def build_effects():
    write_json(RESOURCES / "Materials" / "PixelArtBeam.mat.json", {"Shader": "PBR", "Values": {"roughness": 1.0, "color": [0.0, 0.0, 0.0, 1.0], "enableLighting": 0}, "Textures": {}, "Blend": "Add", "Cull": "None", "DepthWrite": False, "Queue": 3100})
    write_particle_texture(f"{FOLDER}/steam", 48, 48, lambda x, y: smoke_alpha(x, y) * 0.07)
    write_particle_texture(f"{FOLDER}/dust", 8, 8, lambda x, y: max(0.0, 1.0 - math.hypot(x, y)) * 0.6)
    write_particles("PixelArtCafeSteam", type=0, radius=0.02, particleCount=1, frequency=0.14, scaleRangeX=[0.03, 0.045], scaleRangeY=[0.03, 0.045], velRangeX=[-0.0004, 0.0005], velRangeY=[0.0012, 0.002], velRangeZ=[-0.0004, 0.0004],
                    lifeTimeRange=[1.4, 2.2], useAlphaFade=True, useScaleFade=True, endScaleDefault=[0.12, 0.12, 0.12], texturePath=texture("steam"), startColor=[1.0, 0.97, 0.9, 1.0], endColor=[1.0, 0.97, 0.9, 1.0])
    write_particles("PixelArtCafeDust", type=1, boxSize=[6.4, 2.4, 5.4], boxRotation=[0, 0, 0], particleCount=2, frequency=0.12, scaleRangeX=[0.008, 0.015], scaleRangeY=[0.008, 0.015], velRangeX=[-0.0006, 0.001], velRangeY=[-0.0007, 0.0006],
                    velRangeZ=[-0.0008, 0.0006], lifeTimeRange=[6.0, 10.0], blendMode=0, texturePath=texture("dust"), startColor=[1.0, 0.85, 0.55, 1.0], endColor=[1.0, 0.85, 0.55, 1.0])


# ------------------------------ 配置 ------------------------------

VIEWS = (("Greenhouse", (2.85, 1.6, -2.55), (5, -37, 0)), ("Counter", (-0.2, 1.52, -0.5), (3, 1, 0)), ("Window Table", (-1.2, 1.38, -2.05), (16, -45, 0)))


def build_scene():
    scene = begin_scene(VIEWS, {"dotResolution": 512, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.12, 0.1, 0.06, 0.5], "highlightStrength": 1.0, "gridStep": 0.4},
                        f"{FOLDER}/sky.dds", 0.95, (SUN_PITCH, SUN_YAW, 0), (1.0, 0.82, 0.55), 2.9, 26.0, sun="Sun", effects="PixelArtChill", near=0.05, moveSpeed=1.7, strafeSpeed=0.15)

    def put(name, model_name, paint, position=(0, 0, 0), turn=0.0, parent=None, more=None, cast_shadow=True, rotate=None, size=1.0):
        return scene.actor(name, position, rotate or (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    wood = image(texture("wood"), (0.4, 0.8), roughness=0.55, sideways=True)
    walnut = surface((0.36, 0.22, 0.14), 0.5)
    iron, brass, steel, dark = surface((0.13, 0.2, 0.17), 0.5), surface((0.8, 0.6, 0.28), 0.3, metallic=0.6), surface((0.66, 0.65, 0.63), 0.25, metallic=0.6), surface((0.1, 0.09, 0.09), 0.5)
    china, cream, paper = surface((0.9, 0.86, 0.78), 0.3), surface((0.94, 0.88, 0.76), 0.6), surface((0.88, 0.83, 0.72))
    jar_glass = surface((0.72, 0.8, 0.78), 0.12)
    latte = image(texture("latte"), (0.09, 0.09), roughness=0.4)
    foods = {"sponge": surface((0.9, 0.72, 0.42)), "cream": cream, "choco": surface((0.3, 0.17, 0.11), 0.6), "berry": surface((0.78, 0.14, 0.16), 0.35), "blue": surface((0.22, 0.24, 0.48), 0.4), "crust": surface((0.72, 0.47, 0.23), 0.8), "lemon": surface((0.95, 0.77, 0.26), 0.4), "paper": paper, "china": china}
    green = {"leaf": surface((0.27, 0.48, 0.2), 0.65), "leaf_dark": surface((0.15, 0.34, 0.18), 0.65), "stem": surface((0.36, 0.42, 0.18)), "bark": surface((0.42, 0.32, 0.22)), "soil": surface((0.2, 0.13, 0.1)), "rope": surface((0.8, 0.7, 0.52))}
    lime = green | {"leaf": surface((0.46, 0.6, 0.22), 0.65), "leaf_dark": surface((0.28, 0.45, 0.2), 0.65)}
    blue_green = green | {"leaf": surface((0.33, 0.5, 0.38), 0.6), "leaf_dark": surface((0.22, 0.4, 0.33), 0.6)}
    terracotta, white_pot, sage_pot = {"pot": surface((0.72, 0.36, 0.22), 0.85)}, {"pot": surface((0.88, 0.83, 0.74), 0.5)}, {"pot": surface((0.45, 0.56, 0.48), 0.5)}

    house = scene.actor("Greenhouse")
    put("Shell", "shell", {"floor": image(texture("floor"), (0.6, 0.6), roughness=0.4), "brick": image(texture("brick"), (0.66, 0.4)), "sill": surface((0.6, 0.45, 0.3), 0.6)}, parent=house)
    put("Frame", "frame", {"iron": iron}, parent=house)
    put("Glass", "glass", {"pane": {"material": "PixelArtGlass"} | image(texture("sheen"), (1.7, 1.7), color=(0.95, 1.0, 0.95), roughness=0.3)}, parent=house, cast_shadow=False)
    beams = scene.actor("Light Beams", parent=house)
    beam = {"material": "PixelArtBeam", "color": [0.0, 0.0, 0.0, 0.17], "enableLighting": 0, "emissiveColor": [1.0, 0.8, 0.48], "emissiveIntensity": 1.0, "uvTransform": [1, 0, 0, 0, 0, 1 / 4.4, 0, 0, 0, 0, 1, 0, 0.5, 1.0, 0, 1], "textures": {"gTexture": texture("beam")}}
    for i, (x, z, width) in enumerate(((-2.9, 2.0, 0.5), (-2.1, 2.3, 0.34), (-1.4, 1.8, 0.55), (-0.5, 2.2, 0.4), (0.3, 1.9, 0.5), (-3.2, 0.7, 0.45)), 1):
        scene.actor(f"Beam {i}", (x, roof(z) - 0.08, z), (90 - SUN_PITCH, SUN_YAW + 180, 0), (width, 1.0, 1.0), beams, components=Model.written["beam"].components({"light": beam}, False))
    fan = put("Fan Rod", "rod", {"metal": brass}, (0.75, 3.05, 0), parent=house)
    put("Fan", "fan", {"metal": brass, "wood": walnut}, parent=fan, more={"Spinner": script("Spinner", speed=1.7)})
    for i, x in enumerate((-1.97, -1.34, 0.15, 0.78), 1):
        lamp = put(f"Pendant {i}", "pendant", {"wire": dark, "rattan": surface((0.78, 0.58, 0.32)), "glow": glow((1.0, 0.76, 0.42), 2.6)}, (x, 2.0, 1.42), parent=house, more={"Sway": script("Sway", angle=0.03, period=4.2, phase=0.3 * i)})
        scene.actor("Light", (0, -0.12, 0), parent=lamp, components={"LightComponent": light("Point", WARM, 0.7, 2.2)})
    scene.actor("Dust", (-0.3, 1.5, 0.0), parent=house, components={"ParticleSystemComponent": particles("PixelArtCafeDust")})

    counter = put("Counter", "counter", {"slats": image(texture("slats"), (0.8, 0.8), roughness=0.7), "wood": wood, "plinth": dark, "trim": surface((0.36, 0.46, 0.38), 0.6), "brass": brass})
    top = COUNTER[4]
    bench = put("Back Bench", "bench", {"wood": wood, "body": surface((0.3, 0.4, 0.34), 0.7), "door": surface((0.38, 0.49, 0.41), 0.65), "brass": brass, "iron": iron})
    put("Espresso Machine", "espresso", {"steel": steel, "grate": dark, "enamel": surface((0.7, 0.28, 0.18), 0.3), "brass": brass, "handle": walnut, "dial": cream, "china": china}, (-1.2, BENCH[4], 2.68), 0, bench)
    jars = {"jar": jar_glass, "cork": surface((0.7, 0.5, 0.32)), "bean": surface((0.26, 0.14, 0.09), 0.6), "bean_light": surface((0.5, 0.3, 0.16), 0.6), "tea": surface((0.4, 0.46, 0.22)), "cookie": surface((0.78, 0.55, 0.3)), "honey": surface((0.92, 0.6, 0.14), 0.2), "jam": surface((0.62, 0.12, 0.14), 0.25)}
    put("Grinder", "grinder", {"body": surface((0.22, 0.3, 0.28), 0.35), "steel": steel, "bean": jars["bean"], "jar": jar_glass}, (-0.7, BENCH[4], 2.68), 0, bench)
    put("Jars", "jars", jars, (0.35, BENCH[4], 2.7), 0, bench)
    put("Kettle", "kettle", {"steel": steel, "handle": walnut}, (0.75, BENCH[4], 2.62), 200, bench)
    cups = {"cup_a": surface((0.72, 0.4, 0.27), 0.4), "cup_b": surface((0.4, 0.54, 0.46), 0.4), "cup_c": surface((0.86, 0.68, 0.36), 0.4), "china": china}
    put("Shelf Cups", "shelf_cups", cups, (-1.85, 1.63, 2.79), 0, bench)
    put("Shelf Bottles", "bottles", {"green": surface((0.24, 0.42, 0.28), 0.15), "amber": surface((0.62, 0.35, 0.12), 0.15), "clear": surface((0.76, 0.84, 0.82), 0.12), "cork": jars["cork"], "label": paper}, (-0.88, 1.63, 2.79), 0, bench)
    put("Shelf Jars", "jars", jars, (0.35, 1.63, 2.79), 0, bench, size=0.85)
    put("Shelf Succulent", "succulent", blue_green | white_pot, (0.62, 1.63, 2.79), 0, bench)
    put("Shelf Flower", "flower_pot", green | terracotta | {"flower": surface((0.92, 0.7, 0.3))}, (1.0, 1.63, 2.79), 0, bench, size=0.85)
    put("Bench Pothos", "succulent", lime | terracotta, (1.25, BENCH[4], 2.66), 0, bench, size=1.5)
    put("Menu Board", "menu", {"wood": surface((0.55, 0.38, 0.24), 0.6), "menu": image(texture("menu"), (1.5, 0.696), glow=0.62), "iron": iron}, (-0.86, 2.36, 2.35), 0, bench)

    put("Dripper", "dripper", {"wood": walnut, "glass": jar_glass, "coffee": surface((0.24, 0.11, 0.05), 0.15), "china": china, "paper": cream}, (-0.62, top, 1.42), 0, counter)
    scene.actor("Drip Steam", (-0.62, top + 0.34, 1.42), parent=counter, components={"ParticleSystemComponent": particles("PixelArtCafeSteam")})
    put("Counter Cups", "counter_props", {"china": china, "latte": latte, "jar": jar_glass, "coin": brass, "card": paper, "brass": brass}, (-0.22, top, 1.33), 0, counter)
    case = put("Cake Case", "cake_case", {"wood": walnut, "brass": brass, "shelf": jar_glass}, (0.93, top, 1.45), 0, counter)
    put("Cakes", "cakes", foods, parent=case, cast_shadow=False)
    put("Case Glass", "case_glass", {"pane": {"material": "PixelArtGlass"} | image(texture("sheen"), (0.8, 0.8), roughness=0.3)}, parent=case, cast_shadow=False)
    scene.actor("Case Light", (0, 0.36, -0.1), parent=case, components={"LightComponent": light("Point", (1.0, 0.82, 0.55), 0.55, 0.8)})
    put("Counter Fern", "fern_pot", green | sage_pot, (-1.8, top, 1.45), 0, counter, size=0.8)
    put("Counter Flower", "flower_pot", green | white_pot | {"flower": surface((0.9, 0.52, 0.42))}, (-1.25, top, 1.36), 0, counter, size=0.8)
    for i, (x, z, r) in enumerate(((-1.55, 0.72, 10), (-0.85, 0.66, 40), (-0.1, 0.74, 75)), 1):
        put(f"Stool {i}", "stool", {"seat": surface((0.62, 0.42, 0.25), 0.5), "iron": iron}, (x, 0, z), r)

    chair = {"wood": surface((0.48, 0.28, 0.16), 0.45), "check": image(texture("check"), (0.12, 0.12))}
    table = {"marble": surface((0.88, 0.85, 0.8), 0.25), "iron": iron}
    window = scene.actor("Window Seat", (-2.42, 0, -0.85))
    put("Rug", "rug", {"rug": image(texture("rug"), (2.3, 2.3)), "edge": surface((0.66, 0.4, 0.28))}, (0.1, 0, 0), 0, window)
    first = put("Table", "table", table, (0, 0, 0), 0, window)
    put("On Table", "table_a", foods | {"latte": latte, "page": image(texture("page"), (0.28, 0.2), (-0.03, 0.14)), "cover": surface((0.3, 0.42, 0.4)), "brass": brass, "vase": surface((0.5, 0.62, 0.66), 0.25), "stem": green["stem"], "petal": cream}, (0, 0.738, 0), 38, first)
    scene.actor("Latte Steam", (-0.156, 0.82, -0.005), parent=first, components={"ParticleSystemComponent": particles("PixelArtCafeSteam")})
    put("Chair 1", "chair", chair, (0.32, 0, 0.6), 24, window)
    put("Chair 2", "chair", chair, (-0.28, 0, -0.68), 205, window)
    put("Radio", "radio", {"wood": surface((0.5, 0.29, 0.16), 0.35), "cloth": surface((0.72, 0.6, 0.42)), "brass": brass, "glow": glow((1.0, 0.72, 0.36), 1.3), "dark": dark}, (-W + 0.16, SILL + 0.045, -0.3), -82)

    second = put("Table 2", "table", table, (0.95, 0, -0.75))
    put("On Table 2", "table_b", foods | {"book_a": surface((0.3, 0.44, 0.42)), "book_b": surface((0.76, 0.52, 0.26)), "book_c": surface((0.62, 0.28, 0.2)), "soda": surface((0.3, 0.72, 0.42), 0.15), "jar": jar_glass, "straw": surface((0.85, 0.35, 0.28))}, (0, 0.738, 0), -20, second)
    put("Chair 3", "chair", chair, (0.3, 0, -0.55), -62)
    put("Chair 4", "chair", chair, (1.42, 0, -0.28), 48)
    put("Armchair", "armchair", {"leather": surface((0.56, 0.3, 0.16), 0.4), "wood": walnut, "check": image(texture("check"), (0.14, 0.14))}, (2.75, 0, 1.55), 128, size=1.05)
    put("Coffee Sacks", "sacks", {"sack": image(texture("sack"), (0.34, 0.46), (0.0, 0.24)), "bean": jars["bean"], "rim": surface((0.66, 0.52, 0.35))}, (1.92, 0, 2.3), 0)
    put("A Sign", "a_sign", {"wood": surface((0.55, 0.38, 0.24), 0.6), "art": image(texture("sign"), (0.4, 0.68), (0, 0.46), glow=0.6)}, (1.95, 0, 1.0), -14)

    plants = scene.actor("Plants")
    put("Fiddle Tree", "fiddle_tree", green | white_pot, (-3.05, 0, 1.75), 0, plants)
    put("Palm", "palm", lime | terracotta, (-3.0, 0, -2.4), 40, plants)
    put("Palm 2", "palm", green | sage_pot, (3.05, 0, 2.5), 100, plants, size=0.95)
    put("Monstera", "monstera", green | terracotta, (-2.5, 0, 2.55), 0, plants)
    put("Snake Plant", "snake_plant", blue_green | white_pot, (-1.7, 0, -2.6), 0, plants, size=1.25)
    stand = put("Plant Stand", "plant_stand", {"wood": wood, "leg": walnut}, (3.02, 0, -0.35), 90, plants)
    for i, (name, paint, x, k, size) in enumerate((("fern_pot", green | terracotta, -0.5, 0, 0.8), ("cactus", blue_green | white_pot | {"flower": surface((0.92, 0.4, 0.45))}, -0.12, 0, 1.0), ("succulent", lime | terracotta, 0.1, 0, 1.2), ("flower_pot", green | sage_pot | {"flower": surface((0.95, 0.9, 0.82))}, 0.42, 0, 0.9),
                                                   ("snake_plant", green | terracotta, -0.55, 1, 0.85), ("flower_pot", green | white_pot | {"flower": surface((0.9, 0.5, 0.36))}, -0.15, 1, 1.0), ("succulent", blue_green | terracotta, 0.12, 1, 1.4), ("cactus", green | sage_pot | {"flower": surface((0.95, 0.75, 0.3))}, 0.5, 1, 1.2),
                                                   ("fern_pot", lime | white_pot, -0.35, 2, 1.0), ("snake_plant", blue_green | sage_pot, 0.4, 2, 1.0)), 1):
        put(f"Pot {i}", name, paint, (x, 0.29 + 0.27 * k, -0.28 + 0.28 * k), 40 * i, stand, size=size)
    for i, (name, paint, z, size) in enumerate((("cactus", green | terracotta | {"flower": surface((0.92, 0.4, 0.45))}, -1.75, 1.0), ("succulent", blue_green | white_pot, -1.45, 1.3), ("flower_pot", green | terracotta | {"flower": surface((0.95, 0.9, 0.82))}, -1.1, 0.9),
                                                ("fern_pot", lime | white_pot, 0.3, 0.75), ("succulent", lime | terracotta, 0.72, 1.3), ("cactus", blue_green | sage_pot | {"flower": surface((0.95, 0.75, 0.3))}, 0.98, 0.9)), 1):
        put(f"Sill Pot {i}", name, paint, (-W + 0.15, SILL + 0.045, z), 50 * i, plants, size=size)
    put("Watering Can", "watering_can", {"tin": surface((0.4, 0.55, 0.55), 0.35, metallic=0.3)}, (-3.1, 0, 0.9), 40, plants)
    for i, (name, paint, x, y, z) in enumerate((("hanging_pothos", green | white_pot, -2.4, 1.7, 0.55), ("hanging_fern", lime | terracotta, -2.4, 1.75, -1.9), ("hanging_pearls", blue_green | sage_pot, -1.2, 1.9, -0.75), ("hanging_pothos", lime | terracotta, 2.4, 1.7, 0.7), ("hanging_fern", green | white_pot, 0.0, 1.8, -1.9), ("hanging_pearls", lime | white_pot, 3.2, 2.2, 1.0)), 1):
        put(f"Hanging Pot {i}", name, paint, (x, y, z), 60 * i, plants, {"Sway": script("Sway", angle=0.035, period=4.0 + 0.3 * i, phase=0.17 * i)})
    put("Ivy", "ivy", green, parent=plants)

    outside = scene.actor("Garden")
    put("Lawn", "garden", {"lawn": image(texture("lawn"), (1.3, 1.3)), "stone": surface((0.66, 0.62, 0.55)), "fence": surface((0.86, 0.82, 0.74))}, parent=outside, cast_shadow=False)
    put("Flower Beds", "beds", {"bush": surface((0.32, 0.5, 0.22)), "bush_dark": surface((0.2, 0.38, 0.2)), "flower_a": surface((0.92, 0.55, 0.45), cast=False), "flower_b": surface((0.95, 0.85, 0.6), cast=False), "flower_c": surface((0.66, 0.52, 0.8), cast=False)}, parent=outside)
    tree = {"bark": green["bark"], "leaf": surface((0.36, 0.52, 0.24)), "leaf_dark": surface((0.25, 0.43, 0.25)), "leaf_light": surface((0.5, 0.62, 0.28))}
    put("Trees", "trees", tree, parent=outside)
    put("Far Trees", "far_trees", tree, parent=outside, cast_shadow=False)
    for i, (x, y, z, radius, speed, color) in enumerate(((-1.9, 1.35, 0.1, 0.55, 0.55, (0.97, 0.8, 0.3)), (1.7, 1.25, 0.2, 0.7, -0.45, (0.55, 0.75, 0.92))), 1):
        circle = scene.actor(f"Butterfly {i}", (x, y, z), components={"Spinner": script("Spinner", speed=speed)})
        body = put("Body", "butterfly_body", {"edge": dark}, (radius, 0, 0), 180 if speed > 0 else 0, circle, {"Bob": script("Bob", move=[0.12, 0.16, 0.0], period=3.1, phase=0.3 * i)}, False, size=1.3)
        for part, s in (("l", 1), ("r", -1)):
            put(f"Wing {part.upper()}", f"butterfly_wing_{part}", {"edge": dark, "wing": surface(color, 0.6, emissiveColor=list(color), emissiveIntensity=0.25)}, parent=body, rotate=(0, 0, s * 28), cast_shadow=False, more={"Bob": script("Bob", turn=[0.0, 0.0, s * 0.8], period=0.34)})
    scene.write("PixelArtCafe")
    return len(scene.actors)


if __name__ == "__main__":
    build_textures()
    build_house()
    build_counter()
    build_seats()
    build_plants()
    build_garden()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", sky_color)
    build_effects()
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
