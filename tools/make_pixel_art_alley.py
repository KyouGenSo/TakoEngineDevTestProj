"""PixelArtAlley シーン（雨の夜の路地裏）のモデル・空・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_alley.py

シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
"""
import math
import random
import sys

sys.dont_write_bytecode = True
from make_pixel_art_demo import RESOURCES, add, blob, noise3, smoke_alpha, tube, write_particle_texture
from pixel_art_scene import Model, begin_scene, block, direction_to, disc, glow, light, particles, script, surface, write_particles, write_sky

FOLDER = "PixelArtAlley"
HALF = 2.7                        # 道の幅の半分
SLOPE = 0.045                     # 坂の傾き
STAIRS_Z, STEPS, STEP_DEPTH, STEP_HEIGHT = 21.0, 11, 0.32, 0.17
PLAZA_Z = STAIRS_Z + STEPS * STEP_DEPTH
PLAZA_Y = SLOPE * STAIRS_Z + STEPS * STEP_HEIGHT
FLOOR = 2.7                       # 2 階から上の、1 階分の高さ
SHOP = 3.1                        # 1 階の高さ
MOON = (38, -28, 0)               # 月の光の向き


def ground(z):
    """道の高さ"""
    return SLOPE * max(z, 0.0) if z < STAIRS_Z else PLAZA_Y


def model(name):
    return Model(FOLDER, name)


# ------------------------------ 看板の文字 ------------------------------

GLYPHS = {
    "ラ": (".#####.", ".......", "#######", "......#", ".....#.", "....#..", ".###..."),
    "ー": (".......", ".......", ".......", "#######", ".......", ".......", "......."),
    "｜": ("...#...", "...#...", "...#...", "...#...", "...#...", "...#...", "...#..."),
    "メ": ("......#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#......"),
    "ン": ("##....#", "..#...#", "......#", ".....#.", "....#..", "..##...", "##....."),
    "ホ": ("...#...", "#######", "...#...", ".#.#.#.", ".#.#.#.", "#..#..#", "..##..."),
    "テ": (".#####.", ".......", "#######", "...#...", "...#...", "..#....", ".#....."),
    "ル": (".#.#...", ".#.#...", ".#.#...", ".#.#...", ".#.#..#", "#..#.#.", "#..##.."),
    "カ": ("...#...", "...#...", "#######", "...#..#", "..#...#", "..#...#", ".#..##."),
    "オ": ("....#..", "#######", "....#..", "...##..", "..#.#..", ".#..#..", "#..##.."),
    "ケ": (".#.....", ".######", ".#...#.", "#....#.", ".....#.", "....#..", "..##..."),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
}


def text(mesh, string, center, cell, vertical=False, back=False, depth=0.015):
    """文字を、横に続くマスごとの箱で作る。正面は -Z、back なら +Z から読める向き"""
    x0, y0, z = center
    sizes = [len(GLYPHS[c][0]) for c in string]
    width = 7 if vertical else sum(sizes) + len(string) - 1
    height = 8 * len(string) - 1 if vertical else 7
    column = 0
    for i, c in enumerate(string):
        left, top = (0, 8 * i) if vertical else (column, 0)
        column += sizes[i] + 1
        for row, line in enumerate(GLYPHS[c]):
            start = None
            for k, mark in enumerate(line + "."):
                if mark == "#" and start is None:
                    start = k
                elif mark != "#" and start is not None:
                    a, b = ((left + v - width / 2) * cell for v in (start, k))
                    if back:
                        a, b = -b, -a
                    y = y0 + (height / 2 - top - row) * cell
                    block(mesh, x0 + a, x0 + b, y - cell, y, *((z, z + depth) if back else (z - depth, z)))
                    start = None


# ------------------------------ 建物 ------------------------------

def window(m, x, y, w, h, light_part):
    """壁の面（z = 0）に付ける窓。x は真ん中、y は下の端"""
    f = 0.08
    block(m["glass"] if light_part is None else m[light_part], x - w / 2, x + w / 2, y, y + h, -0.02, 0.05)
    block(m["trim"], x - w / 2 - f, x + w / 2 + f, y + h, y + h + f, -0.1, 0.0)
    block(m["trim"], x - w / 2 - f - 0.06, x + w / 2 + f + 0.06, y - f, y, -0.16, 0.0)
    for side in (x - w / 2 - f, x + w / 2):
        block(m["trim"], side, side + f, y, y + h, -0.1, 0.0)
    block(m["trim"], x - 0.03, x + 0.03, y, y + h, -0.06, 0.0)


def air_conditioner(m, x, y, z=0.0):
    """壁に掛けた室外機。x は真ん中、y は下の端"""
    block(m["metal"], x - 0.42, x + 0.42, y, y + 0.62, z - 0.4, z - 0.05)
    block(m["dark"], x - 0.34, x + 0.12, y + 0.08, y + 0.54, z - 0.43, z - 0.4)
    block(m["metal"], x - 0.13, x - 0.09, y + 0.08, y + 0.54, z - 0.45, z - 0.43)
    block(m["metal"], x - 0.34, x + 0.12, y + 0.29, y + 0.33, z - 0.45, z - 0.43)
    for side in (x - 0.36, x + 0.3):
        block(m["dark"], side, side + 0.06, y - 0.22, y, z - 0.4, z)


def balcony(m, x, y, w):
    block(m["trim"], x - w / 2, x + w / 2, y - 0.12, y, -0.75, 0.0)
    block(m["metal"], x - w / 2, x + w / 2, y + 0.82, y + 0.9, -0.75, -0.68)
    for i in range(int(w / 0.2) + 1):
        left = x - w / 2 + i * (w - 0.05) / int(w / 0.2)
        block(m["metal"], left, left + 0.05, y, y + 0.82, -0.74, -0.69)
    for side in (x - w / 2, x + w / 2 - 0.07):
        block(m["metal"], side, side + 0.07, y, y + 0.9, -0.75, 0.0)


def building(name, w, floors, seed, shop, balconies=False):
    """正面が -Z を向く建物。左下の角が原点で、坂に埋まるよう下へ 1.2 m 延ばす。shop(m, w) が 1 階を作る"""
    m, rng = model(name), random.Random(seed)
    h = SHOP + (floors - 1) * FLOOR + 0.5
    block(m["wall"], 0.0, w, -1.2, h, 0.0, 5.0)
    block(m["trim"], -0.05, w + 0.05, h - 0.22, h + 0.2, -0.16, 5.05)
    shop(m, w)
    count = max(2, round(w / 2.0))
    for floor in range(1, floors):
        y = SHOP + (floor - 1) * FLOOR
        block(m["trim"], 0.0, w, y - 0.08, y + 0.06, -0.08, 0.0)
        for i in range(count):
            x = w * (i + 0.5) / count
            lit = rng.choice(("window", "window", "cool", None, None, None))
            if balconies and i % 2 == floor % 2:
                window(m, x, y + 0.12, 1.3, 1.95, lit)
                balcony(m, x, y + 0.1, 1.8)
            else:
                window(m, x, y + 0.85, 1.05, 1.2, lit)
                if rng.random() < 0.45 and (floor > 1 or shop is not shop_ramen):  # 店の看板の前には置かない
                    air_conditioner(m, x + 0.05, y + 0.1)
    # 雨どいと、屋上の水槽とアンテナ
    x = w - 0.25
    tube(m["metal"], (x, -0.5, -0.1), (x, h, -0.1), 0.06, 0.06, 6)
    x, z = w * rng.uniform(0.3, 0.6), 1.6
    tube(m["metal"], (x, h + 0.5, z), (x, h + 1.7, z), 0.7, 0.7, 10)
    block(m["dark"], x - 0.6, x + 0.6, h, h + 0.5, z - 0.6, z + 0.6)
    tube(m["dark"], (w * 0.85, h, 0.8), (w * 0.85, h + 1.9, 0.8), 0.045, 0.045, 4)
    for i in range(3):
        block(m["dark"], w * 0.85 - 0.45 + 0.1 * i, w * 0.85 + 0.45 - 0.1 * i, h + 1.2 + 0.28 * i, h + 1.26 + 0.28 * i, 0.77, 0.83)
    m.write()


def shop_ramen(m, w):
    """格子の引き戸から明かりがもれる店。ひさしとのれんを付ける"""
    block(m["wood"], 0.0, w, -0.2, SHOP - 0.1, -0.06, 0.0)
    block(m["window"], 0.5, w - 0.5, 0.75, 2.2, -0.08, -0.06)
    block(m["window"], w / 2 - 0.85, w / 2 + 0.85, 0.1, 2.2, -0.08, -0.06)
    for i in range(int((w - 1.0) / 0.32) + 1):
        x = 0.5 + i * (w - 1.0) / int((w - 1.0) / 0.32)
        block(m["wood"], x - 0.03, x + 0.03, 0.1 if abs(x - w / 2) < 0.9 else 0.75, 2.2, -0.13, -0.08)
    for y in (0.72, 1.45, 2.2):
        block(m["wood"], 0.45, w - 0.45, y - 0.04, y + 0.04, -0.14, -0.08)
    # のれん
    for i in range(5):
        x = w / 2 - 1.2 + i * 0.49
        block(m["cloth"], x, x + 0.44, 1.55, 2.12, -0.34, -0.3)
    block(m["wood"], w / 2 - 1.35, w / 2 + 1.4, 2.12, 2.18, -0.36, -0.28)
    # ひさし
    m["cloth"].flat((0.1, 2.32, -1.1), (w - 0.1, 2.32, -1.1), (w - 0.1, 2.75, 0.0), (0.1, 2.75, 0.0))
    m["cloth"].flat((0.1, 2.3, 0.0), (w - 0.1, 2.3, 0.0), (w - 0.1, 2.3, -1.1), (0.1, 2.3, -1.1))
    block(m["trim"], 0.1, w - 0.1, 2.2, 2.34, -1.13, -1.09)
    # 店の名前
    block(m["wood"], 0.5, w - 0.5, 2.85, 3.95, -0.3, 0.0)
    block(m["trim"], 0.42, w - 0.42, 3.95, 4.03, -0.36, 0.0)
    text(m["sign"], "ラーメン", (w / 2, 3.4, -0.3), 0.115)


def shop_shutter(m, w):
    """閉まったシャッターと、勝手口"""
    block(m["trim"], 0.3, w - 1.6, 2.35, 2.75, -0.2, 0.0)
    for i in range(10):
        y = 0.02 + i * 0.234
        block(m["shutter"], 0.4, w - 1.7, y, y + 0.17, -0.06, 0.0)
        block(m["dark"], 0.4, w - 1.7, y + 0.17, y + 0.234, -0.05, 0.0)
    block(m["dark"], w - 1.3, w - 0.4, 0.05, 2.1, -0.05, 0.0)
    block(m["trim"], w - 1.4, w - 0.3, 2.1, 2.2, -0.35, 0.0)
    block(m["window"], w - 1.05, w - 0.65, 1.45, 1.75, -0.07, -0.05)


def shop_bar(m, w):
    """レンガの壁に、小さな丸窓の扉とネオン"""
    rng = random.Random(4)
    for row in range(18):
        for column in range(int(w / 0.5) + 1):
            x = column * 0.5 + (0.25 if row % 2 else 0.0)
            if x + 0.44 < w and rng.random() < 0.55 and not w / 2 - 0.8 < x + 0.2 < w / 2 + 0.8:
                block(m["brick"], x, x + 0.44, 0.1 + row * 0.16, 0.22 + row * 0.16, -0.03, 0.0)
    block(m["trim"], w / 2 - 0.65, w / 2 + 0.65, -0.1, 2.35, -0.12, 0.0)
    block(m["wood"], w / 2 - 0.5, w / 2 + 0.5, 0.05, 2.2, -0.16, -0.1)
    block(m["window"], w / 2 - 0.18, w / 2 + 0.18, 1.35, 1.75, -0.18, -0.16)
    block(m["metal"], w / 2 + 0.32, w / 2 + 0.4, 0.95, 1.2, -0.22, -0.16)
    text(m["neon"], "BAR", (w / 2, 2.8, -0.12), 0.09)
    for y in (2.42, 3.16):
        block(m["neon"], w / 2 - 1.0, w / 2 + 1.0, y, y + 0.05, -0.17, -0.12)


def shop_hotel(m, w):
    """青い光の、ガラスの入口"""
    block(m["trim"], 0.0, w, -0.2, 0.3, -0.12, 0.0)
    block(m["cool"], w / 2 - 1.2, w / 2 + 1.2, 0.1, 2.35, -0.06, -0.02)
    for x in (-1.25, -0.63, -0.03, 0.57, 1.17):
        block(m["metal"], w / 2 + x, w / 2 + x + 0.07, 0.05, 2.4, -0.12, 0.0)
    block(m["trim"], w / 2 - 1.7, w / 2 + 1.7, 2.45, 2.75, -1.1, 0.0)
    block(m["neon"], w / 2 - 1.7, w / 2 + 1.7, 2.56, 2.63, -1.14, -1.1)
    for x in (0.9, w - 0.9):
        block(m["trim"], x - 0.4, x + 0.4, 0.3, 0.75, -0.5, 0.0)
        for i in range(5):
            tube(m["leaf"], (x - 0.3 + i * 0.15, 0.7, -0.28), (x - 0.36 + i * 0.18, 1.25 + 0.12 * (i % 2), -0.3), 0.1, 0.02, 4)


def shop_flat(m, w):
    """蛍光灯の付いた、アパートの入口と郵便受け"""
    block(m["dark"], 0.6, 1.9, 0.0, 2.3, -0.02, 0.05)
    block(m["cool"], 0.95, 1.55, 2.12, 2.2, -0.12, -0.02)
    for i in range(4):
        block(m["trim"], 0.62, 1.88, 0.05 + i * 0.3, 0.16 + i * 0.3, -0.04, 0.0)
    for row in range(3):
        for column in range(3):
            x, y = 2.3 + column * 0.42, 1.0 + row * 0.3
            block(m["metal"], x, x + 0.37, y, y + 0.25, -0.12, 0.0)
            block(m["dark"], x + 0.05, x + 0.32, y + 0.16, y + 0.2, -0.14, -0.12)
    window(m, w - 1.0, 1.0, 1.0, 1.1, "window")


# ------------------------------ 道と広場 ------------------------------

def build_ground():
    m = model("ground")
    slices = [(-12.0, 0.0), (0.0, STAIRS_Z)]
    def strip(mesh, x0, x1, lift, z0, z1):
        for a, b in slices:
            a, b = max(a, z0), min(b, z1)
            if a < b:
                mesh.flat((x0, SLOPE * max(a, 0) + lift, a), (x0, SLOPE * max(b, 0) + lift, b), (x1, SLOPE * max(b, 0) + lift, b), (x1, SLOPE * max(a, 0) + lift, a))
    strip(m["asphalt"], -HALF + 0.45, HALF - 0.45, 0.0, -12.0, STAIRS_Z)
    m["asphalt"].flat((-15, -0.01, -14.5), (-15, -0.01, -8), (15, -0.01, -8), (15, -0.01, -14.5))
    # つぎはぎの舗装
    rng = random.Random(12)
    for i in range(9):
        x, z, w, d = rng.uniform(-1.9, 0.9), -4 + i * 2.7, rng.uniform(0.7, 1.4), rng.uniform(0.8, 2.0)
        strip(m["patch"], x, min(x + w, HALF - 0.5), 0.012, z, min(z + d, STAIRS_Z))
    for side in (-1, 1):
        a, b = sorted((side * HALF, side * (HALF - 0.45)))
        strip(m["gutter"], a, b, 0.05, -12.0, STAIRS_Z)
        inner = side * (HALF - 0.45)
        for (z0, z1) in slices:
            y0, y1 = SLOPE * max(z0, 0), SLOPE * max(z1, 0)
            edge = [(inner, y0, z0), (inner, y1, z1), (inner, y1 + 0.05, z1), (inner, y0 + 0.05, z0)]
            m["gutter"].flat(*(edge if side < 0 else reversed(edge)))
        for i in range(55):
            z = -11.6 + i * 0.6
            if z < STAIRS_Z - 0.1:
                strip(m["groove"], a + 0.04, b - 0.04, 0.055, z, z + 0.05)

    for i in range(STEPS):
        z, y = STAIRS_Z + i * STEP_DEPTH, SLOPE * STAIRS_Z + i * STEP_HEIGHT
        block(m["stone"], -HALF, HALF, y - 0.3, y + STEP_HEIGHT, z, z + STEP_DEPTH + 0.3)
        block(m["edge"], -HALF, HALF, y + STEP_HEIGHT - 0.03, y + STEP_HEIGHT + 0.012, z - 0.03, z + 0.06)
    # 手すり
    for z, y in ((STAIRS_Z + 0.2, SLOPE * STAIRS_Z), (STAIRS_Z + 1.8, SLOPE * STAIRS_Z + 5 * STEP_HEIGHT), (PLAZA_Z - 0.1, PLAZA_Y - STEP_HEIGHT)):
        tube(m["rail"], (0.0, y, z), (0.0, y + 1.05, z), 0.045, 0.045, 6)
    tube(m["rail"], (0.0, SLOPE * STAIRS_Z + 1.05, STAIRS_Z + 0.2), (0.0, PLAZA_Y - STEP_HEIGHT + 1.05, PLAZA_Z - 0.1), 0.05, 0.05, 6)

    # 広場は、石畳のすき間が見えるように、下の面と石を分ける
    y, z1 = PLAZA_Y, PLAZA_Z + 14
    m["joint"].flat((-9, y - 0.015, PLAZA_Z), (-9, y - 0.015, z1), (9, y - 0.015, z1), (9, y - 0.015, PLAZA_Z))
    rng = random.Random(8)
    for row in range(14):
        x = -9 + (0.45 if row % 2 else 0.0)
        while x < 8.9:
            w = rng.choice((0.9, 0.9, 1.35))
            z = PLAZA_Z + row
            part = m["stone"] if rng.random() < 0.75 else m["edge"]
            right = min(x + w - 0.06, 9.0)
            part.flat((x, y, z), (x, y, z + 0.94), (right, y, z + 0.94), (right, y, z))
            x += w
    # 広場の石垣。道の両脇は、建物の裏まで続く
    for x0, x1, z0, z in ((-9.6, -9.0, PLAZA_Z - 0.6, z1), (9.0, 9.6, PLAZA_Z - 0.6, z1), (-9.6, 9.6, z1, z1 + 0.6), (-9.6, -HALF, PLAZA_Z - 0.6, PLAZA_Z), (HALF, 9.6, PLAZA_Z - 0.6, PLAZA_Z)):
        block(m["wall"], x0, x1, -1.0, y + (0.9 if z0 < z1 else 1.6), z0, z)
    m.write()

    # 水たまり。道の傾きに合わせて少し浮かせる
    puddle = model("puddle")
    for i, (x, z, radius) in enumerate(((-0.85, -4.9, 0.7), (0.5, 1.6, 0.75), (-1.0, 3.9, 0.85), (1.2, 6.6, 0.9), (-0.7, 9.4, 0.75), (0.9, 12.4, 0.8), (-0.9, 15.6, 0.7), (0.4, -1.6, 0.8), (0.6, 18.6, 0.6))):
        flat = puddle["water"]
        start = len(flat.positions)
        disc(flat, (x, 0.0, z), radius, 20, 1.5, lambda a, i=i: 0.62 + 0.75 * noise3(math.cos(a) * 1.3 + i * 7, math.sin(a) * 1.3, i * 3.1))
        flat.positions[start:] = [(px, ground(pz) + 0.02, pz) for px, _, pz in flat.positions[start:]]
    puddle.write()


def build_plaza():
    """鳥居・石灯籠・ほこら・広場の木"""
    torii = model("torii")
    for side in (-1, 1):
        tube(torii["red"], (side * 1.75, 0.0, 0.0), (side * 1.6, 3.9, 0.0), 0.2, 0.17, 10)
        tube(torii["dark"], (side * 1.75, 0.0, 0.0), (side * 1.74, 0.4, 0.0), 0.25, 0.24, 10)
    block(torii["red"], -2.2, 2.2, 2.95, 3.2, -0.11, 0.11)
    block(torii["red"], -0.14, 0.14, 3.2, 3.75, -0.09, 0.09)
    for x0, x1, y in ((-2.75, -1.6, 0.14), (-1.6, 1.6, 0.0), (1.6, 2.75, 0.14)):
        block(torii["red"], x0, x1, 3.75 + y, 4.0 + y, -0.17, 0.17)
        block(torii["dark"], x0 - 0.05, x1 + 0.05, 4.0 + y, 4.16 + y, -0.23, 0.23)
    # しめ縄と紙垂
    tube(torii["rope"], (-1.6, 2.72, -0.05), (0.0, 2.55, -0.05), 0.07, 0.1, 6)
    tube(torii["rope"], (1.6, 2.72, -0.05), (0.0, 2.55, -0.05), 0.07, 0.1, 6)
    for x in (-1.0, -0.35, 0.35, 1.0):
        for i in range(3):
            block(torii["paper"], x - 0.1 + 0.05 * i, x + 0.06 + 0.05 * i, 2.32 - 0.14 * i, 2.46 - 0.14 * i, -0.08, -0.05)
    torii.write()

    lantern = model("stone_lantern")
    tube(lantern["stone"], (0, 0, 0), (0, 0.22, 0), 0.38, 0.34, 6)
    tube(lantern["stone"], (0, 0.22, 0), (0, 1.1, 0), 0.14, 0.13, 8)
    tube(lantern["stone"], (0, 1.1, 0), (0, 1.28, 0), 0.2, 0.34, 6)
    block(lantern["glow"], -0.17, 0.17, 1.28, 1.62, -0.17, 0.17)
    for x in (-0.2, 0.14):
        for z in (-0.2, 0.14):
            block(lantern["stone"], x, x + 0.06, 1.28, 1.64, z, z + 0.06)
    tube(lantern["stone"], (0, 1.62, 0), (0, 1.95, 0), 0.48, 0.12, 6)
    tube(lantern["stone"], (0, 1.95, 0), (0, 2.12, 0), 0.09, 0.03, 6)
    lantern.write()

    shrine = model("shrine")
    block(shrine["stone"], -1.7, 1.7, 0.0, 0.45, -1.3, 1.3)
    block(shrine["stone"], -0.8, 0.8, 0.0, 0.22, -1.7, -1.3)
    block(shrine["wood"], -1.2, 1.2, 0.45, 2.3, -0.3, 1.0)
    block(shrine["glow"], -0.75, 0.75, 0.85, 2.0, -0.33, -0.3)
    for i in range(7):
        x = -0.78 + i * 0.25
        block(shrine["dark"], x, x + 0.06, 0.8, 2.05, -0.38, -0.33)
    for y in (0.8, 1.4, 2.0):
        block(shrine["dark"], -0.8, 0.8, y - 0.04, y + 0.04, -0.38, -0.33)
    for x in (-1.3, 1.18):
        block(shrine["wood"], x, x + 0.12, 0.45, 2.3, -1.0, -0.88)
    for side in (-1, 1):
        roof = [(side * 2.2, 2.2, -1.5), (0.0, 3.5, -1.5), (0.0, 3.5, 1.5), (side * 2.2, 2.2, 1.5)]
        shrine["dark"].flat(*(roof if side < 0 else reversed(roof)))
        under = [(p[0], p[1] - 0.16, p[2]) for p in roof]
        shrine["dark"].flat(*(reversed(under) if side < 0 else under))
        for z, order in ((-1.5, 1), (1.5, -1)):
            face = [(side * 2.2, 2.04, z), (0.0, 3.34, z), (0.0, 3.5, z), (side * 2.2, 2.2, z)]
            shrine["wood"].flat(*(face if side * order > 0 else reversed(face)))
    block(shrine["wood"], -0.12, 0.12, 3.42, 3.62, -1.65, 1.65)
    shrine["wood"].flat((1.9, 2.3, -0.9), (-1.9, 2.3, -0.9), (0.0, 3.4, -0.9))
    shrine["wood"].flat((-1.9, 2.3, -0.9), (1.9, 2.3, -0.9), (0.0, 3.4, -0.9))
    shrine.write()

    tree = model("tree")
    rng = random.Random(21)
    tube(tree["bark"], (0, 0, 0), (0.25, 1.9, 0.1), 0.34, 0.24, 8)
    tube(tree["bark"], (0.25, 1.9, 0.1), (0.05, 3.6, 0.0), 0.24, 0.15, 7)
    for tip in ((1.5, 3.4, 0.4), (-1.3, 3.5, -0.3), (0.2, 3.7, -1.2)):
        tube(tree["bark"], (0.2, 1.9, 0.1), tip, 0.13, 0.07, 5)
    for center, radius in (((0.0, 4.7, 0.0), 1.55), ((1.6, 4.0, 0.4), 1.15), ((-1.5, 4.1, -0.3), 1.2), ((0.3, 4.1, -1.4), 1.05), ((-0.2, 4.0, 1.3), 1.0)):
        blob(tree["leaf"], center, radius, rng)
    tree.write()


# ------------------------------ 小物 ------------------------------

def build_props():
    vending = model("vending")
    block(vending["body"], -0.52, 0.52, 0.08, 1.9, 0.0, 0.7)
    block(vending["dark"], -0.48, 0.48, 0.0, 0.08, 0.05, 0.65)
    block(vending["panel"], -0.44, 0.44, 0.95, 1.8, -0.02, 0.0)
    rng = random.Random(2)
    for row in range(3):
        block(vending["dark"], -0.44, 0.44, 0.95 + row * 0.28, 0.98 + row * 0.28, -0.06, -0.02)
        for column in range(7):
            x = -0.4 + column * 0.118
            block(vending[rng.choice(("can_red", "can_blue", "can_green"))], x, x + 0.08, 0.98 + row * 0.28, 1.17 + row * 0.28, -0.06, -0.02)
    block(vending["dark"], -0.34, 0.2, 0.25, 0.5, -0.02, 0.0)
    block(vending["button"], 0.3, 0.4, 0.62, 0.86, -0.03, 0.0)
    vending.write()

    lamp = model("street_lamp")
    tube(lamp["metal"], (0, 0, 0), (0, 0.5, 0), 0.12, 0.1, 8)
    tube(lamp["metal"], (0, 0.5, 0), (0, 4.4, 0), 0.07, 0.055, 8)
    tube(lamp["metal"], (0, 4.35, 0), (0, 4.6, -1.0), 0.055, 0.05, 6)
    tube(lamp["metal"], (0, 4.72, -1.1), (0, 4.5, -1.1), 0.1, 0.36, 8)
    tube(lamp["glow"], (0, 4.5, -1.1), (0, 4.38, -1.1), 0.2, 0.14, 8)
    lamp.write()

    pole = model("utility_pole")
    tube(pole["concrete"], (0, 0, 0), (0, 8.6, 0), 0.17, 0.12, 8)
    for y, half in ((8.1, 1.0), (7.3, 0.75)):
        block(pole["metal"], -half, half, y, y + 0.1, -0.2, -0.1)
        for x in (-half + 0.08, 0.0, half - 0.08):
            tube(pole["insulator"], (x, y + 0.1, -0.15), (x, y + 0.28, -0.15), 0.06, 0.05, 6)
    tube(pole["metal"], (0.42, 5.9, 0.0), (0.42, 6.9, 0.0), 0.28, 0.28, 10)
    block(pole["metal"], 0.0, 0.42, 6.2, 6.3, -0.05, 0.05)
    for i in range(5):
        block(pole["metal"], -0.3, 0.3, 2.2 + i * 0.6, 2.26 + i * 0.6, -0.03, 0.03)
    block(pole["plate"], -0.16, 0.16, 1.4, 2.0, -0.2, -0.17)
    pole.write()

    bucket = model("bucket")
    tube(bucket["body"], (0, 0, 0), (0, 0.62, 0), 0.24, 0.3, 12)
    tube(bucket["body"], (0, 0.62, 0), (0, 0.7, 0), 0.34, 0.31, 12)
    tube(bucket["body"], (0, 0.7, 0), (0, 0.76, 0), 0.08, 0.08, 6)
    bucket.write()

    bags = model("garbage_bags")
    rng = random.Random(31)
    for x, z, r in ((0.0, 0.0, 0.36), (0.55, 0.1, 0.3), (0.25, 0.42, 0.32), (0.28, 0.12, 0.27)):
        y = r * 0.65 + (0.42 if r < 0.28 else 0.0)
        blob(bags["bag"], (x, y, z), r, rng)
        tube(bags["bag"], (x, y + r * 0.7, z), (x + 0.03, y + r * 1.15, z), 0.05, 0.09, 5)
    bags.write()

    crates = model("beer_crates")
    for x, y, z, part in ((0.0, 0.0, 0.0, "yellow"), (0.02, 0.36, 0.03, "red"), (-0.02, 0.72, 0.0, "yellow"), (0.56, 0.0, 0.05, "red"), (0.55, 0.36, 0.02, "yellow")):
        for y0, y1 in ((0.0, 0.1), (0.24, 0.34)):
            block(crates[part], x - 0.25, x + 0.25, y + y0, y + y1, z - 0.2, z + 0.2)
        for cx in (-0.25, -0.03, 0.19):
            for cz in (-0.2, 0.14):
                block(crates[part], x + cx, x + cx + 0.06, y + 0.1, y + 0.24, z + cz, z + cz + 0.06)
        block(crates["dark"], x - 0.2, x + 0.2, y + 0.05, y + 0.3, z - 0.15, z + 0.15)
    crates.write()

    stand = model("umbrella_stand")
    for y in (0.08, 0.5):
        for x0, x1, z0, z1 in ((-0.3, 0.3, -0.15, -0.11), (-0.3, 0.3, 0.11, 0.15), (-0.3, -0.26, -0.15, 0.15), (0.26, 0.3, -0.15, 0.15)):
            block(stand["metal"], x0, x1, y, y + 0.05, z0, z1)
    for x in (-0.3, 0.25):
        for z in (-0.15, 0.1):
            block(stand["metal"], x, x + 0.05, 0.0, 0.55, z, z + 0.05)
    for x, lean, part in ((-0.17, -0.08, "red"), (0.0, 0.05, "clear"), (0.16, 0.1, "blue")):
        tube(stand[part], (x, 0.05, 0.0), (x + lean, 0.78, 0.03), 0.03, 0.085, 6)
        tube(stand["metal"], (x + lean, 0.78, 0.03), (x + lean * 1.25, 1.0, 0.03), 0.025, 0.025, 5)
    stand.write()

    # つり下げる物は、支点を原点にする
    paper = model("paper_lantern")
    tube(paper["dark"], (0, -0.12, 0), (0, 0.0, 0), 0.02, 0.02, 4)
    tube(paper["dark"], (0, -0.18, 0), (0, -0.12, 0), 0.13, 0.13, 10)
    for y0, y1, r0, r1 in ((-0.28, -0.18, 0.21, 0.13), (-0.5, -0.28, 0.21, 0.21), (-0.6, -0.5, 0.13, 0.21)):
        tube(paper["glow"], (0, y0, 0), (0, y1, 0), r0, r1, 10)
    tube(paper["dark"], (0, -0.66, 0), (0, -0.6, 0), 0.13, 0.13, 10)
    paper.write()

    for name, string in (("sign_hotel", "ホテル"), ("sign_karaoke", "カラオケ"), ("sign_ramen", "ラ｜メン")):
        cell = 0.1
        half = (8 * len(string) - 1) * cell / 2 + 0.16
        board, lit = model(name), model(name + "_lit")
        block(board["board"], -0.5, 0.5, -half, half, -0.09, 0.09)
        for y in (-half * 0.6, half * 0.6):
            block(board["board"], 0.5, 0.8, y - 0.04, y + 0.04, -0.04, 0.04)
        for front in (True, False):
            z = -0.09 if front else 0.09
            text(lit["letter"], string, (0.0, 0.0, z), cell, vertical=True, back=not front)
            a, b = (z - 0.05, z) if front else (z, z + 0.05)
            for y in (-half + 0.02, half - 0.07):
                block(lit["border"], -0.48, 0.48, y, y + 0.05, a, b)
            for x in (-0.48, 0.43):
                block(lit["border"], x, x + 0.05, -half + 0.07, half - 0.07, a, b)
        board.write()
        lit.write()

    stand_sign = model("stand_sign")
    block(stand_sign["board"], -0.32, 0.32, 0.12, 1.15, -0.12, 0.12)
    block(stand_sign["board"], -0.38, 0.38, 0.0, 0.12, -0.2, 0.2)
    block(stand_sign["panel"], -0.27, 0.27, 0.2, 1.08, -0.14, 0.14)
    text(stand_sign["letter"], "OPEN", (0.0, 0.85, -0.14), 0.021, depth=0.02)
    for i in range(4):
        block(stand_sign["letter"], -0.18, 0.18 - 0.07 * (i % 2), 0.62 - 0.1 * i, 0.65 - 0.1 * i, -0.16, -0.14)
    stand_sign.write()

    manhole = model("manhole")
    disc(manhole["iron"], (0.0, 0.0, 0.0), 0.42, 20)
    for i in range(-2, 3):
        block(manhole["groove"], -0.26, 0.26, 0.0, 0.012, i * 0.12 - 0.02, i * 0.12 + 0.02)
    manhole.write()

    cat = model("cat")
    block(cat["fur"], -0.09, 0.09, 0.0, 0.26, -0.05, 0.14)
    block(cat["fur"], -0.1, 0.1, 0.24, 0.41, -0.14, 0.05)
    for x in (-0.1, 0.04):
        cat["fur"].flat((x, 0.41, -0.08), (x + 0.06, 0.41, -0.08), (x + 0.03, 0.49, -0.06))
        cat["fur"].flat((x + 0.06, 0.41, -0.06), (x, 0.41, -0.06), (x + 0.03, 0.49, -0.06))
        block(cat["eye"], x + 0.01, x + 0.05, 0.32, 0.36, -0.155, -0.14)
    tube(cat["fur"], (0.08, 0.03, 0.12), (0.24, 0.05, 0.0), 0.04, 0.03, 5)
    cat.write()


POLES = ((-2.35, 5.2), (2.35, 14.2))


def build_wires():
    """電柱の間と、電柱から建物への電線。位置はワールドのまま"""
    m = model("wires")
    def wire(a, b, sag):
        points = [add(tuple(p + (q - p) * i / 10 for p, q in zip(a, b)), (0.0, -sag * 4 * (i / 10) * (1 - i / 10), 0.0)) for i in range(11)]
        for p, q in zip(points, points[1:]):
            tube(m["wire"], p, q, 0.028, 0.028, 4)
    tops = [[(x + dx, ground(z) + y, z - 0.15) for y, dx in ((8.35, -0.92), (8.35, 0.0), (8.35, 0.92), (7.55, -0.6), (7.55, 0.6))] for x, z in POLES]
    for a, b in zip(*tops):
        wire(a, b, 0.55)
    for a in tops[0]:
        wire((a[0] + 0.6, a[1] - 0.2, -9.0), a, 0.5)
    for b in tops[1]:
        wire(b, (b[0] - 1.2, b[1] + 1.2, 25.5), 0.4)
    wire(tops[0][3], (HALF + 0.2, 6.0, 3.0), 0.35)
    wire(tops[1][4], (-HALF - 0.2, 6.5, 11.5), 0.35)
    m.write()


def build_skyline():
    """広場の向こうに見える、遠くの街"""
    m, rng = model("skyline"), random.Random(77)
    for i in range(26):
        x, z = -72 + i * 5.8 + rng.uniform(-1.5, 1.5), rng.uniform(72, 110)
        w, h = rng.uniform(5, 9), rng.uniform(14, 34) * (1.25 if 9 < i < 17 else 1.0)
        part = m["far"] if z > 90 else m["near"]
        block(part, x - w / 2, x + w / 2, -5, h, z, z + 6)
        for row in range(int(h / 2.2)):
            for column in range(int(w / 1.5)):
                if rng.random() < 0.3:
                    cx, cy = x - w / 2 + 0.7 + column * 1.5, 1.5 + row * 2.2
                    block(m[rng.choice(("window", "window", "cool"))], cx, cx + 0.8, cy, cy + 1.0, z - 0.1, z)
        if h > 30:
            block(m["beacon"], x - 0.4, x + 0.4, h, h + 0.8, z + 2, z + 2.8)
    m.write()


# ------------------------------ 空とパーティクル ------------------------------

def sky_color(d):
    """街の明かりを下から受ける、厚い雲"""
    x, y, z = d
    if y < -0.05:
        return (0.006, 0.006, 0.012)
    k = 1.0 / (max(y, 0.0) + 0.22)
    cloud = noise3(x * k * 1.3 + 5, 0.5, z * k * 1.3) * 0.6 + noise3(x * k * 3.1, 7.5, z * k * 3.1) * 0.3 + noise3(x * k * 7.0, 2.5, z * k * 7.0) * 0.1
    glow_near = max(0.0, 1.0 - max(y, 0.0) * 2.2) ** 2 * (0.65 + 0.35 * z)
    base = tuple(a + (b - a) * cloud for a, b in zip((0.004, 0.007, 0.02), (0.026, 0.03, 0.065)))
    return tuple(c + glow_near * g * (0.45 + 0.8 * cloud) for c, g in zip(base, (0.24, 0.085, 0.17)))


def build_particles():
    # 粒子の濃さは、プリセットの色の A ではなく、テクスチャの A で決まる
    write_particle_texture(f"{FOLDER}/rain", 4, 32, lambda x, y: 0.12 + 0.13 * y + 0.03)
    write_particle_texture(f"{FOLDER}/steam", 64, 64, lambda x, y: smoke_alpha(x, y) * 0.12)
    write_particles("PixelArtAlleyRain", type=1, boxSize=[7.0, 5.0, 34.0], boxRotation=[0, 0, 0], particleCount=22, frequency=0.016, scaleRangeX=[0.011, 0.016], scaleRangeY=[0.5, 0.9],
                    velRangeX=[-0.012, -0.006], velRangeY=[-0.26, -0.2], velRangeZ=[0.0, 0.0], lifeTimeRange=[0.55, 0.75], texturePath=f"{FOLDER}/rain.png", startColor=[0.7, 0.78, 1.0, 1.0], endColor=[0.7, 0.78, 1.0, 1.0])
    write_particles("PixelArtAlleySplash", type=1, boxSize=[4.4, 0.02, 11.0], boxRotation=[0, 0, 0], particleCount=2, frequency=0.03, scaleRangeX=[0.03, 0.05], scaleRangeY=[0.02, 0.04],
                    velRangeX=[-0.01, 0.01], velRangeY=[0.012, 0.025], velRangeZ=[-0.01, 0.01], lifeTimeRange=[0.08, 0.18], texturePath="EngineResources/Texture/white.dds",
                    startColor=[0.45, 0.5, 0.62, 1.0], endColor=[0.45, 0.5, 0.62, 1.0])
    write_particles("PixelArtAlleySteam", type=0, radius=0.25, particleCount=1, frequency=0.1, scaleRangeX=[0.35, 0.5], scaleRangeY=[0.35, 0.5],
                    velRangeX=[-0.004, 0.003], velRangeY=[0.01, 0.018], velRangeZ=[-0.003, 0.003], lifeTimeRange=[1.6, 2.6], damping=0.995, useAlphaFade=True, useScaleFade=True, endScaleDefault=[1.2, 1.2, 1.2],
                    texturePath=f"{FOLDER}/steam.png", startColor=[0.6, 0.62, 0.75, 1.0], endColor=[0.6, 0.62, 0.75, 1.0])


# ------------------------------ 配置 ------------------------------

WARM, COOL, PINK, CYAN, RED, GREEN = (1.0, 0.62, 0.28), (0.55, 0.8, 1.0), (1.0, 0.16, 0.55), (0.15, 0.75, 1.0), (1.0, 0.13, 0.06), (0.35, 1.0, 0.45)


def paint_building(wall, trim=(0.3, 0.29, 0.33), **values):
    return {"wall": surface(wall, 0.8), "trim": surface(trim, 0.7), "glass": surface((0.05, 0.07, 0.11), 0.15), "window": glow(WARM, 1.3), "cool": glow(COOL, 1.0),
            "metal": surface((0.4, 0.41, 0.45), 0.5), "dark": surface((0.09, 0.09, 0.12), 0.7), "wood": surface((0.3, 0.17, 0.1), 0.75), "cloth": surface((0.62, 0.09, 0.08), 0.8),
            "shutter": surface((0.36, 0.4, 0.42), 0.5), "brick": surface((0.42, 0.18, 0.15), 0.85), "leaf": surface((0.1, 0.27, 0.15), 0.8), "sign": glow((1.0, 0.5, 0.12), 2.4), "neon": glow(PINK, 2.6)} | values


def build_scene():
    views = (("Alley", (0.5, 1.7, -7.4), (-4, -2, 0)), ("Plaza", (0.0, PLAZA_Y + 1.6, PLAZA_Z - 0.6), (-4, 0, 0)), ("Down the Stairs", (0.8, PLAZA_Y + 2.0, PLAZA_Z + 0.3), (13, 183, 0)))
    scene = begin_scene(views, {"dotResolution": 384, "colorBands": 32, "outlineStrength": 1.0, "outlineWidth": 1, "outlineColor": [0.03, 0.03, 0.09, 0.75], "highlightStrength": 1.0, "gridStep": 0.5},
                        "PixelArtAlley/sky.dds", 2.5, MOON, (0.5, 0.6, 1.0), 0.5, 45.0)
    def put(name, model_name, paint, position, turn=0.0, size=1.0, parent=None, more=None, cast_shadow=True):
        return scene.actor(name, position, (0, turn, 0), (size, size, size), parent, components=Model.written[model_name].components(paint, cast_shadow) | (more or {}))

    stone, dark, metal = surface((0.34, 0.34, 0.38), 0.55), surface((0.09, 0.09, 0.12), 0.7), surface((0.36, 0.37, 0.41), 0.5)
    put("Ground", "ground", {"asphalt": surface((0.14, 0.14, 0.18), 0.27), "patch": surface((0.11, 0.11, 0.15), 0.32), "gutter": surface((0.3, 0.3, 0.33), 0.5), "groove": dark, "stone": stone, "edge": surface((0.43, 0.42, 0.45), 0.5),
                              "joint": surface((0.12, 0.13, 0.14), 0.6), "rail": metal, "wall": surface((0.27, 0.28, 0.31), 0.7)}, (0, 0, 0))
    put("Puddles", "puddle", {"water": surface((0.04, 0.05, 0.085), 0.16)}, (0, 0, 0), cast_shadow=False)
    put("Skyline", "skyline", {"far": surface((0.1, 0.09, 0.16), 1.0, emissiveColor=[0.1, 0.06, 0.13], emissiveIntensity=0.35), "near": surface((0.07, 0.07, 0.12), 1.0, emissiveColor=[0.06, 0.04, 0.09], emissiveIntensity=0.35),
                                "window": glow((1.0, 0.7, 0.35), 0.75), "cool": glow(COOL, 0.6), "beacon": glow((1.0, 0.1, 0.05), 3.0)}, (0, 0, 0), cast_shadow=False)
    put("Wires", "wires", {"wire": surface((0.03, 0.03, 0.05), 0.8)}, (0, 0, 0), cast_shadow=False)

    # 建物。左は +X、右は -X を向く。z は手前の端で、建物は坂の低い側に合わせる
    houses = scene.actor("Buildings")
    left = (("Flat L", "flat", -9.2, (0.33, 0.32, 0.38), {}), ("Ramen", "ramen", -3.4, (0.42, 0.36, 0.3), {}), ("Bar", "bar", 3.4, (0.2, 0.15, 0.2), {}),
            ("Hotel", "hotel", 8.6, (0.24, 0.29, 0.38), {"neon": glow(CYAN, 2.4)}), ("Shutter L", "shutter", 15.3, (0.38, 0.33, 0.33), {}))
    right = (("Shutter R", "shutter", -7.6, (0.29, 0.34, 0.36), {}), ("Flat R1", "flat", -1.8, (0.38, 0.3, 0.29), {}), ("Bar R", "bar", 4.0, (0.17, 0.2, 0.25), {"neon": glow(GREEN, 2.0)}),
             ("Flat R2", "flat", 9.2, (0.31, 0.33, 0.29), {}), ("Shutter R2", "shutter", 15.2, (0.33, 0.29, 0.36), {}))
    for side, row in ((-1, left), (1, right)):
        for name, kind, z, wall, values in row:
            put(name, kind, paint_building(wall, **values), (side * HALF, ground(z), z if side < 0 else z + WIDTHS[kind]), side * 90, parent=houses)

    # 道の手前の突き当たり
    x = WIDTHS["hotel"] / 2
    for name, kind, right, wall, values in (("Opposite", "hotel", x, (0.27, 0.27, 0.34), {"neon": glow(GREEN, 2.0)}), ("Opposite L", "flat", x + 0.1 + WIDTHS["flat"], (0.33, 0.29, 0.3), {}), ("Opposite R", "shutter", -x - 0.1, (0.28, 0.32, 0.33), {})):
        put(name, kind, paint_building(wall, **values), (right, 0, -14.4), 180, parent=houses)

    # 光る看板。板は動かさず、光る所だけを子にして点滅させる
    signs = scene.actor("Signs")
    board = {"board": surface((0.1, 0.09, 0.13), 0.6)}
    for name, x, y, z, letter, border, flicker in (("sign_ramen", -1.85, 6.0, 3.1, (1.0, 0.75, 0.25), RED, None), ("sign_hotel", -1.85, 7.0, 8.9, (0.5, 0.9, 1.0), CYAN, None),
                                                   ("sign_karaoke", 1.85, 6.4, 8.6, (1.0, 0.85, 0.2), PINK, {"interval": 6.0, "blinks": 4}), ("sign_hotel", 1.85, 6.7, 17.0, (1.0, 0.4, 0.7), PINK, {"interval": 9.0, "blinks": 2})):
        title = name.split("_")[1].title()
        # 腕が +X に出るので、左の壁では裏返して壁の側へ向ける
        sign = put(f"Sign {title} {'L' if x < 0 else 'R'}", name, board, (x, y, z), 180 if x < 0 else 0, parent=signs, more={"Flicker": script("Flicker", **flicker)} if flicker else None)
        put("Lit", name + "_lit", {"letter": glow(letter, 2.2), "border": glow(border, 2.6)}, (0, 0, 0), parent=sign, more={"LightComponent": light("Point", border, 4.0, 7.0)}, cast_shadow=False)

    lamps = scene.actor("Street Lamps")
    for i, (x, z, turn) in enumerate(((2.3, -4.3, 90), (-2.3, 12.9, -90), (2.35, 20.3, 90)), 1):
        lamp = put(f"Street Lamp {i}", "street_lamp", {"metal": metal, "glow": glow((1.0, 0.85, 0.6), 3.0)}, (x, ground(z), z), turn, parent=lamps)
        scene.actor("Light", (0, 4.3, -1.1), (90, 0, 0), parent=lamp, components={"LightComponent": light("Spot", (1.0, 0.83, 0.58), 9.0, 9.0, 1.2, True, spotAngle=1.05)})

    for i, (x, z) in enumerate(POLES, 1):
        put(f"Utility Pole {i}", "utility_pole", {"concrete": surface((0.33, 0.33, 0.35), 0.8), "metal": surface((0.22, 0.23, 0.26), 0.6), "insulator": surface((0.6, 0.6, 0.62), 0.4), "plate": surface((0.6, 0.55, 0.12), 0.6)}, (x, ground(z) - 0.05, z))

    # 店先
    props = scene.actor("Props")
    cans = {"can_red": glow((1.0, 0.12, 0.08), 0.8), "can_blue": glow((0.12, 0.35, 1.0), 0.8), "can_green": glow((0.15, 0.8, 0.25), 0.8), "button": glow((0.3, 1.0, 0.4), 1.5), "dark": dark, "panel": glow((0.85, 0.95, 1.0), 1.4)}
    for i, (x, z, turn, body) in enumerate(((2.25, -0.9, 90, (0.62, 0.08, 0.08)), (2.25, -2.1, 90, (0.1, 0.22, 0.55)), (-2.25, 17.4, -90, (0.62, 0.62, 0.66))), 1):
        put(f"Vending Machine {i}", "vending", cans | {"body": surface(body, 0.4)}, (x - 0.1 * (1 if x > 0 else -1), ground(z) + 0.05, z), turn, parent=props,
            more={"LightComponent": light("Point", (0.75, 0.88, 1.0), 2.4, 4.5)})
    put("Stand Sign", "stand_sign", {"board": dark, "panel": glow((1.0, 0.75, 0.4), 1.2), "letter": surface((0.1, 0.04, 0.03))}, (-1.75, 0.05, -3.1), 8, parent=props)
    put("Umbrella Stand", "umbrella_stand", {"metal": metal, "red": surface((0.65, 0.08, 0.1), 0.4), "clear": surface((0.65, 0.72, 0.78), 0.3), "blue": surface((0.12, 0.2, 0.5), 0.4)}, (-2.35, 0.08, 2.3), 90, parent=props)
    crate = {"yellow": surface((0.7, 0.5, 0.08), 0.6), "red": surface((0.6, 0.1, 0.08), 0.6), "dark": dark}
    put("Beer Crates", "beer_crates", crate, (-2.3, ground(4.1) + 0.05, 4.1), 90, parent=props)
    put("Beer Crates 2", "beer_crates", crate, (2.3, ground(5.0) + 0.05, 5.0), -90, parent=props)
    for i, (x, z, color) in enumerate(((2.3, 2.9, (0.14, 0.26, 0.5)), (2.28, 3.55, (0.14, 0.26, 0.5)), (-2.3, 8.0, (0.18, 0.4, 0.3)), (2.3, 13.3, (0.14, 0.26, 0.5))), 1):
        put(f"Bucket {i}", "bucket", {"body": surface(color, 0.45)}, (x, ground(z) + 0.05, z), parent=props)
    bag = {"bag": surface((0.16, 0.17, 0.22), 0.3)}
    put("Garbage Bags", "garbage_bags", bag, (-2.4, ground(7.2) + 0.05, 7.0), parent=props)
    put("Garbage Bags 2", "garbage_bags", bag, (1.9, ground(11.0) + 0.05, 11.0), 40, parent=props)
    cat = {"fur": surface((0.06, 0.06, 0.08), 0.8), "eye": glow((0.9, 1.0, 0.3), 1.6)}
    put("Cat", "cat", cat, (-2.32, ground(4.1) + 1.11, 4.1), 40, parent=props)
    put("Cat 2", "cat", {**cat, "fur": surface((0.6, 0.45, 0.28), 0.8)}, (1.1, PLAZA_Y, PLAZA_Z + 6.0), 15, parent=props)

    lanterns = scene.actor("Paper Lanterns")
    for i in range(5):
        z = -2.75 + i * 1.3
        more = {"Sway": script("Sway", angle=0.09, period=2.6, phase=round(i * 0.17, 2))}
        if i % 2 == 0:
            more["LightComponent"] = light("Point", (1.0, 0.36, 0.12), 2.6, 4.5)
        put(f"Paper Lantern {i + 1}", "paper_lantern", {"glow": glow((1.0, 0.2, 0.07), 1.9), "dark": dark}, (-HALF + 1.05, 2.28, z), 90, parent=lanterns, more=more, cast_shadow=False)
    # 店の中からの明かり
    scene.actor("Ramen Light", (-1.7, 1.7, -0.2), components={"LightComponent": light("Point", WARM, 4.5, 6.5)})
    scene.actor("Bar Light", (-1.9, 2.7, 5.9), components={"LightComponent": light("Point", PINK, 4.5, 6.0)})
    scene.actor("Bar Light R", (1.9, 2.8, 6.5), components={"LightComponent": light("Point", GREEN, 2.6, 5.0)})
    scene.actor("Hotel Light", (-1.6, ground(12) + 2.0, 11.8), components={"LightComponent": light("Point", CYAN, 4.0, 6.0)})

    manhole = put("Manhole", "manhole", {"iron": surface((0.16, 0.16, 0.18), 0.35, metallic=0.6), "groove": dark}, (0.35, ground(4.6) + 0.02, 4.6), 20, cast_shadow=False)
    scene.actor("Steam", (0, 0.2, 0), parent=manhole, components={"ParticleSystemComponent": particles("PixelArtAlleySteam")})
    scene.actor("Rain", (0.0, 8.0, 10.0), components={"ParticleSystemComponent": particles("PixelArtAlleyRain")})
    for i, z in enumerate((-0.5, 9.0), 1):
        scene.actor(f"Splash {i}", (0.0, ground(z) + 0.1, z), components={"ParticleSystemComponent": particles("PixelArtAlleySplash")})

    plaza = scene.actor("Plaza", (0, PLAZA_Y, PLAZA_Z))
    red = {"red": surface((0.62, 0.1, 0.05), 0.6), "dark": dark, "rope": surface((0.6, 0.5, 0.28)), "paper": surface((0.85, 0.85, 0.88))}
    put("Torii", "torii", red, (0, 0, 2.2), parent=plaza)
    scene.actor("Torii Light", (0, 0.2, -1.6), (-38, 0, 0), parent=plaza, components={"LightComponent": light("Spot", (1.0, 0.75, 0.55), 4.0, 9.0, 1.0, spotAngle=0.95)})
    for i, x in enumerate((-2.5, 2.5), 1):
        put(f"Stone Lantern {i}", "stone_lantern", {"stone": surface((0.36, 0.37, 0.38), 0.8), "glow": glow((1.0, 0.55, 0.18), 2.4)}, (x, 0, 4.4), parent=plaza, more={
            "LightComponent": light("Point", (1.0, 0.52, 0.18), 5.0, 6.5)}, cast_shadow=False)
    put("Shrine", "shrine", {"stone": stone, "wood": surface((0.27, 0.16, 0.1), 0.8), "dark": surface((0.13, 0.14, 0.18), 0.6), "glow": glow((1.0, 0.6, 0.25), 1.5)}, (0, 0, 9.6), parent=plaza)
    scene.actor("Shrine Light", (0, 1.6, 7.6), parent=plaza, components={"LightComponent": light("Point", (1.0, 0.58, 0.25), 5.0, 8.0)})
    for i, (x, z, turn, size, leaf) in enumerate(((-6.2, 6.5, 20, 1.15, (0.09, 0.19, 0.14)), (6.4, 8.5, 140, 1.25, (0.1, 0.2, 0.13)), (-4.8, 12.2, 250, 1.0, (0.08, 0.17, 0.14)), (5.0, 3.0, 70, 0.9, (0.1, 0.21, 0.13))), 1):
        put(f"Tree {i}", "tree", {"bark": surface((0.17, 0.13, 0.12)), "leaf": surface(leaf, 0.8)}, (x, 0, z), turn, size, parent=plaza)
    scene.write("PixelArtAlley")
    return len(scene.actors)


WIDTHS = {"ramen": 6.8, "shutter": 5.8, "bar": 5.2, "hotel": 6.7, "flat": 5.8}


def build_models():
    building("ramen", WIDTHS["ramen"], 3, 1, shop_ramen)
    building("shutter", WIDTHS["shutter"], 4, 2, shop_shutter)
    building("bar", WIDTHS["bar"], 2, 3, shop_bar)
    building("hotel", WIDTHS["hotel"], 5, 4, shop_hotel)
    building("flat", WIDTHS["flat"], 4, 6, shop_flat, balconies=True)
    build_ground()
    build_plaza()
    build_props()
    build_wires()
    build_skyline()


if __name__ == "__main__":
    build_models()
    if "--no-sky" not in sys.argv:
        write_sky(RESOURCES / "Texture" / FOLDER / "sky.dds", sky_color)
    build_particles()
    folder = RESOURCES / "Model" / FOLDER
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in folder.iterdir()) // 1024} KB")
