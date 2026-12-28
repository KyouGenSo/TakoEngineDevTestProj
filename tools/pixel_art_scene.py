"""Pixel Art のシーンを作る道具。make_pixel_art_*.py が使う（PixelArtDemo シーンの make_pixel_art_demo.py を除く）"""
import json
import math
import random
import struct

from make_pixel_art_demo import RESOURCES, Mesh, Scene, add, box, cross, dot, mul, normalize, sub, write_json, write_png


# ------------------------------ モデル ------------------------------

def surface(color, roughness=0.95, **values):
    """ライトで照らされる材質の値"""
    return {"color": [*color, 1.0], "roughness": roughness, **values}


def glow(color, intensity):
    """自分で光る材質の値。1 を超えた明るさは Bloom で広がる"""
    return {"color": [0.0, 0.0, 0.0, 1.0], "emissiveColor": list(color), "emissiveIntensity": intensity}


def image(path, size, center=(0.0, 0.0), color=(1.0, 1.0, 1.0), roughness=0.95, glow=0.0, sideways=False, **values):
    """画像を貼る材質の値。size は画像 1 枚の幅と高さ（m）、center は画像の真ん中が来るモデルの位置（面の右と上、床なら X と Z）。glow を付けると、画像の色で光る。sideways は縦横を入れ替える（木目を横に流すとき）"""
    (w, h), (x, y) = size, center
    values["uvTransform"] = [0, 1 / h, 0, 0, 1 / w, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] if sideways else [1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, 1, 0, round(0.5 - x / w, 5), round(0.5 + y / h, 5), 0, 1]
    if glow:
        return {"color": [0.0, 0.0, 0.0, 1.0], "emissiveColor": list(color), "emissiveIntensity": glow, "roughness": roughness, "textures": {"gEmissiveTexture": path}, **values}
    return surface(color, roughness, textures={"gTexture": path}, **values)


class Model:
    """色ごとに分けたメッシュの組。Actor には、色の数だけ Mesh コンポーネントを付ける（色は Inspector で変えられる）"""

    written = {}  # 名前 → 書き出したモデル

    def __init__(self, folder, name, mapped=()):
        """mapped は、画像を貼る色の名前"""
        self.folder, self.name, self.parts, self.mapped = folder, name, {}, mapped

    def __getitem__(self, part):
        if part not in self.parts:
            self.parts[part] = Mesh()
            self.parts[part].has_uv = part in self.mapped
        return self.parts[part]

    def write(self):
        for part, mesh in self.parts.items():
            mesh.write(f"{self.name}_{part}", RESOURCES / "Model" / self.folder)
        Model.written[self.name] = self

    def components(self, paint, cast_shadow=True):
        """paint は {色の名前: 材質の値}。値のうち、material はマテリアルの名前、textures は貼る画像、cast は影を落とすか"""
        def settings(values):
            values = dict(values)
            cast = values.pop("cast", cast_shadow)
            textures = {"Textures": values.pop("textures")} if "textures" in values else {}
            return {"Material": values.pop("material", "PixelArtDemo"), "Values": values, **textures} | ({} if cast else {"CastShadow": False})
        return {part.title().replace("_", ""): ("MeshComponent", {"model": f"{self.folder}/{self.name}_{part}.obj", "renderSettings": settings(paint[part]), "visible": True}) for part in self.parts}


def block(mesh, x0, x1, y0, y1, z0, z1):
    box(mesh, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))


def turn_y(p, degrees):
    """Actor の rotate.y と同じ向きに回す"""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def merge(target, source, position, degrees=0.0, scale=1.0):
    """source を置いた形で target に足す"""
    base = len(target.positions)
    target.positions += [add(turn_y((p[0] * scale, p[1] * scale, p[2] * scale), degrees), position) for p in source.positions]
    target.normals += [turn_y(n, degrees) for n in source.normals]
    target.triangles += [tuple(i + base for i in t) for t in source.triangles]


def disc(mesh, center, radius, sides=12, stretch=1.0, wobble=None):
    """上を向いた、平らな円。wobble は、角度を受けて半径に掛ける数を返す関数"""
    points = []
    for i in range(sides):
        turn = 2 * math.pi * i / sides
        r = radius * (wobble(turn) if wobble else 1.0)
        points.append(add(center, (math.cos(turn) * r, 0.0, -math.sin(turn) * r * stretch)))
    mesh.flat(*points)


def turn(p, rotate):
    """度で、X・Y・Z の順に回す（Actor の rotate と同じ）"""
    (x, y, z), (rx, ry, rz) = p, map(math.radians, rotate)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    return (x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz), z)


def place(target, source, position, rotate=(0, 0, 0), scale=(1, 1, 1)):
    """source を、伸ばして回して置いた形で target に足す"""
    base = len(target.positions)
    target.positions += [add(turn((p[0] * scale[0], p[1] * scale[1], p[2] * scale[2]), rotate), position) for p in source.positions]
    target.normals += [turn(normalize((n[0] / scale[0], n[1] / scale[1], n[2] / scale[2])), rotate) for n in source.normals]
    target.triangles += [tuple(i + base for i in t) for t in source.triangles]


def put_model(target, source, position, rotate=(0, 0, 0), scale=(1, 1, 1)):
    """モデルを丸ごと、色を保って target に足す"""
    for part, mesh in source.parts.items():
        place(target[part], mesh, position, rotate, scale)


def lathe(mesh, center, profile, sides=12, smooth=True):
    """(半径, 高さ) の並びを縦の軸で 1 周させた形。下から上へ並べると、外が表になる"""
    rings = [[add(center, (math.cos(a) * r, y, -math.sin(a) * r)) for a in (2 * math.pi * i / sides for i in range(sides))] for r, y in profile]
    for (r0, y0), (r1, y1), lower, upper in zip(profile, profile[1:], rings, rings[1:]):
        slope = normalize((y1 - y0, r0 - r1, 0.0))
        for i in range(sides):
            k = (i + 1) % sides
            corners = [lower[i], lower[k], upper[k], upper[i]]
            if r0 < 1e-6:
                corners = [lower[i], upper[k], upper[i]]
            elif r1 < 1e-6:
                corners = corners[:3]
            if not smooth:
                mesh.flat(*corners)
                continue
            base = len(mesh.positions)
            for p in corners:
                a = math.atan2(-(p[2] - center[2]), p[0] - center[0]) if math.hypot(p[0] - center[0], p[2] - center[2]) > 1e-6 else 2 * math.pi * (i + 0.5) / sides
                mesh.vertex(p, (math.cos(a) * slope[0], slope[1], -math.sin(a) * slope[0]))
            mesh.triangles += [(base, base + j, base + j + 1) for j in range(1, len(corners) - 1)]


def sheet(mesh, point_of, columns, rows, both_sides=False):
    """point_of(u, v)（0〜1）の点をつないだ、なめらかな面。表は cross(u の増える向き, v の増える向き) の側（床なら u を +Z、v を +X にする）"""
    points = [[point_of(i / columns, j / rows) for i in range(columns + 1)] for j in range(rows + 1)]
    normals = [[normalize(cross(sub(points[j][min(i + 1, columns)], points[j][max(i - 1, 0)]), sub(points[min(j + 1, rows)][i], points[max(j - 1, 0)][i]))) for i in range(columns + 1)] for j in range(rows + 1)]
    for side in (1, -1) if both_sides else (1,):
        start = len(mesh.positions)
        for row, normal_row in zip(points, normals):
            for p, n in zip(row, normal_row):
                mesh.vertex(p, mul(n, side))
        for j in range(rows):
            for i in range(columns):
                a = start + j * (columns + 1) + i
                b, c, d = a + 1, a + columns + 2, a + columns + 1
                mesh.triangles += [(a, b, c), (a, c, d)] if side > 0 else [(a, c, b), (a, d, c)]


def cushion(mesh, center, size, squareness=0.45, columns=14, rows=8):
    """角の丸い塊（クッション・布団・猫の体など）。squareness は 1 で楕円体、0 に近いほど箱"""
    bend = lambda v: math.copysign(abs(v) ** squareness, v)
    def point(u, v):
        a, b = 2 * math.pi * u, math.pi * (v - 0.5)
        return add(center, (bend(math.cos(a)) * bend(math.cos(b)) * size[0] / 2, bend(math.sin(b)) * size[1] / 2, -bend(math.sin(a)) * bend(math.cos(b)) * size[2] / 2))
    grid = [[point(i / columns, j / rows) for i in range(columns)] for j in range(rows + 1)]
    for j in range(rows):
        for i in range(columns):
            k = (i + 1) % columns
            corners = [grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]]
            mesh.flat(*(corners[1:] if j == 0 else corners[:3] if j == rows - 1 else corners))


def path_tube(mesh, points, radius, sides=6, end_radius=None):
    """折れ線に沿った管（枝・コード・尻尾など）"""
    last = len(points) - 1
    size = lambda i: radius if end_radius is None else radius + (end_radius - radius) * i / last
    rings, right = [], None
    for i, p in enumerate(points):
        axis = normalize(sub(points[min(i + 1, last)], points[max(i - 1, 0)]))
        # 前の輪の向きを引き継いで、ねじれないようにする
        right = normalize(sub(right, mul(axis, dot(right, axis)))) if right else normalize(cross(axis, (0.0, 0.0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0.0, 0.0)))
        up = cross(axis, right)
        rings.append([add(p, add(mul(right, size(i) * math.cos(2 * math.pi * k / sides)), mul(up, size(i) * math.sin(2 * math.pi * k / sides)))) for k in range(sides)])
    for lower, upper in zip(rings, rings[1:]):
        for k in range(sides):
            n = (k + 1) % sides
            mesh.flat(lower[k], lower[n], upper[n], upper[k])
    mesh.flat(*rings[-1])
    mesh.flat(*reversed(rings[0]))


def leaf(mesh, base, tip, width, droop=0.0, fold=0.25, segments=3):
    """真ん中で折れた葉。両面から見える。droop は先の垂れ、fold は折れの深さ（幅に対する割合）"""
    axis = sub(tip, base)
    side = normalize(cross((0.0, 1.0, 0.0), axis)) if abs(axis[0]) + abs(axis[2]) > 1e-6 else (1.0, 0.0, 0.0)
    up = normalize(cross(axis, side))
    rows = []
    for i in range(segments + 1):
        t = i / segments
        half = width / 2 * math.sin(math.pi * min(0.12 + 0.88 * t, 1.0)) ** 0.8 if i < segments else 0.0
        middle = add(add(base, mul(axis, t)), (0.0, -droop * t * t, 0.0))
        lift = add(middle, mul(up, half * fold * 2))
        rows.append((add(lift, mul(side, -half)), middle, add(lift, mul(side, half))))
    for (a0, b0, c0), (a1, b1, c1) in zip(rows, rows[1:]):
        for quad in ((a0, b0, b1, a1), (b0, c0, c1, b1)):
            corners = [p for i, p in enumerate(quad) if p not in quad[:i]]
            if len(corners) > 2:
                mesh.flat(*corners)
                mesh.flat(*reversed(corners))


def thin_leaf(mesh, base, tip, width, droop=0.0):
    """折れ目の無い、ひし形の葉。両面から見える。三角形は 4 つで、leaf の 5 分の 1〜3 分の 1（数の多い葉と、遠くの葉に使う）"""
    axis = sub(tip, base)
    side = normalize(cross((0.0, 1.0, 0.0), axis)) if abs(axis[0]) + abs(axis[2]) > 1e-6 else (1.0, 0.0, 0.0)
    middle = add(base, mul(axis, 0.45))
    corners = [base, add(middle, mul(side, -width / 2)), add(tip, (0.0, -droop, 0.0)), add(middle, mul(side, width / 2))]
    mesh.flat(*corners)
    mesh.flat(*reversed(corners))


# ------------------------------ 植物 ------------------------------
# 色の名前は leaf・leaf_dark（奥の葉）・stem・pot・soil

def pot(m, radius, height, rim=True):
    """植木鉢。土の高さを返す"""
    top = [(radius * 1.12, height * 0.8), (radius * 1.12, height), (radius * 0.94, height), (radius * 0.94, height * 0.9)] if rim else [(radius, height), (radius * 0.88, height), (radius * 0.88, height * 0.9)]
    lathe(m["pot"], (0, 0, 0), [(0.0, 0.0), (radius * 0.72, 0.0), (radius, height * 0.8), *top], 12)
    lathe(m["soil"], (0, 0, 0), [(radius * 0.94, height * 0.9), (0.0, height * 0.91)], 12)
    return height * 0.9


def broad_plant(m, rng, base, height, count, length, width, spread=0.55):
    """長い茎の先に広い葉が 1 枚ずつ付く（モンステラ・ゴムの木など）"""
    for i in range(count):
        around, rise = 2.4 * i + rng.uniform(-0.3, 0.3), rng.uniform(0.45, 1.0)
        out = height * spread * rng.uniform(0.6, 1.1) * (1.15 - 0.5 * rise)
        tip = (math.cos(around) * out, base + height * rise, math.sin(around) * out)
        path_tube(m["stem"], [(math.cos(around) * 0.02, base, math.sin(around) * 0.02), (tip[0] * 0.35, base + height * rise * 0.6, tip[2] * 0.35), tip], 0.012 * height + 0.003, 5, 0.006)
        size = length * rng.uniform(0.75, 1.15)
        end = add(tip, (math.cos(around) * size * 0.85, size * 0.12, math.sin(around) * size * 0.85))
        leaf(m["leaf" if i % 3 else "leaf_dark"], tip, end, width * size / length, size * 0.5, 0.16, 4)


def blade_plant(m, rng, base, height, count, width, lean=0.18):
    """細長い葉がまっすぐ立つ（サンスベリアなど）"""
    for i in range(count):
        around, h = 2.4 * i, height * rng.uniform(0.6, 1.0)
        root = (math.cos(around) * width * 0.5 * (i % 4) / 2, base, math.sin(around) * width * 0.5 * (i % 4) / 2)
        leaf(m["leaf" if i % 3 else "leaf_dark"], root, add(root, (math.cos(around) * h * lean, h, math.sin(around) * h * lean)), width, 0.0, 0.3, 4)


def fern(m, rng, base, radius, count, drop=0.5):
    """弓なりの軸に、小さい葉が並ぶ"""
    for i in range(count):
        around, size = 2.4 * i, radius * rng.uniform(0.7, 1.1)
        at = lambda t: (math.cos(around) * size * t, base + size * (0.9 * t - (0.9 + drop) * t * t), math.sin(around) * size * t)
        path_tube(m["stem"], [at(k / 5) for k in range(6)], 0.006, 4, 0.002)
        side = (-math.sin(around), 0.0, math.cos(around))
        for k in range(2, 13):
            t = k / 12.5
            length = size * 0.26 * math.sin(math.pi * min(t * 0.8 + 0.18, 1.0))
            for s in (-1, 1):
                thin_leaf(m["leaf" if (i + k) % 4 else "leaf_dark"], at(t), add(at(t), (side[0] * s * length + math.cos(around) * length * 0.35, -length * 0.15, side[2] * s * length + math.sin(around) * length * 0.35)), length * 0.42)


def vine(m, rng, points, leaf_size, gap=0.05, simple=False):
    """points をつなぐつると、互い違いの葉（ポトス・アイビーなど）。simple は、離れて見るつる用の、折れ目の無い葉"""
    path_tube(m["stem"], points, 0.005, 4)
    k = 0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        for i in range(max(1, round(length / gap))):
            p, around, size = add(a, mul(sub(b, a), i * gap / length)), 2.4 * k + rng.uniform(-0.4, 0.4), leaf_size * rng.uniform(0.7, 1.15)
            tip, part = add(p, (math.cos(around) * size, -size * 0.25, math.sin(around) * size)), m["leaf" if k % 3 else "leaf_dark"]
            if simple:
                thin_leaf(part, p, tip, size * 0.8, size * 0.35)
            else:
                leaf(part, p, tip, size * 0.75, size * 0.35, 0.15, 3)
            k += 1


# ------------------------------ 画像 ------------------------------

# 縦 5 画素の英数字。1 桁が 1 行で、2 進数の 3 桁が横の 3 画素
FONT = {
    "A": "25755", "B": "65656", "C": "34443", "D": "65556", "E": "74647", "F": "74644", "G": "34553", "H": "55755", "I": "72227", "J": "11152", "K": "55655", "L": "44447", "M": "57755",
    "N": "65555", "O": "25552", "P": "65644", "Q": "25563", "R": "65655", "S": "34216", "T": "72222", "U": "55557", "V": "55552", "W": "55775", "X": "55255", "Y": "55222", "Z": "71247",
    "0": "75557", "1": "26227", "2": "71747", "3": "71317", "4": "55711", "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717", ":": "02020", ".": "00002", "-": "00700", " ": "00000"}


class Canvas:
    """小さなドット絵。左上が原点で、色は sRGB の 0〜1。はみ出した所は描かない"""

    def __init__(self, width, height, color):
        self.width, self.height = width, height
        self.pixels = [tuple(color)] * (width * height)

    def dot(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y * self.width + x] = tuple(color)

    def rect(self, x, y, w, h, color):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, color)

    def disc(self, cx, cy, radius, color, inner=0.0):
        for j in range(math.floor(cy - radius), math.ceil(cy + radius) + 1):
            for i in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
                if inner <= math.hypot(i + 0.5 - cx, j + 0.5 - cy) <= radius:
                    self.dot(i, j, color)

    def line(self, x0, y0, x1, y1, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            self.dot(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), color)

    def stamp(self, x, y, rows, color, size=1):
        """"#" の所を塗る。rows は文字列の並び"""
        for j, row in enumerate(rows):
            for i, mark in enumerate(row):
                if mark == "#":
                    self.rect(x + i * size, y + j * size, size, size, color)

    def text(self, x, y, string, color, size=1):
        for k, c in enumerate(string):
            self.stamp(x + k * 4 * size, y, [f"{int(row):03b}".replace("1", "#") for row in FONT[c]], color, size)

    def shade(self, gain_of):
        """画素ごとに、gain_of(x, y) を明るさに掛ける"""
        self.pixels = [tuple(min(max(c * gain_of(i % self.width, i // self.width), 0.0), 1.0) for c in p[:3]) + tuple(p[3:]) for i, p in enumerate(self.pixels)]

    def write(self, name):
        def pixel(x, y):
            p = self.pixels[y * self.width + x]
            return tuple(round(255 * min(max(c, 0.0), 1.0)) for c in (*p, 1.0)[:4])
        write_png(name, self.width, self.height, pixel)


def planks(width, height, count, colors, seed=1, joint=(0.55, 1.0)):
    """横に count 枚並んだ板。木目は縦に流れ、上下左右につながる。joint は、継ぎ目の明るさと、板の途中の継ぎ目の割合"""
    rng, canvas = random.Random(seed), Canvas(width, height, colors[0])
    board = width // count
    for n in range(count):
        color, cut = rng.choice(colors), rng.randrange(height) if rng.random() < joint[1] else -1
        streaks = [rng.uniform(0.9, 1.06) for _ in range(board)]
        for y in range(height):
            for i in range(board):
                gain = streaks[i] * (1.0 + 0.07 * math.sin(2 * math.pi * (y / height * 2 + i * 0.13) + n * 1.7))
                if i == 0 or y == cut:
                    gain *= joint[0]
                canvas.dot(n * board + i, y, tuple(c * gain for c in color))
    return canvas


def write_normal(name, size, height_of):
    """height_of(x, y)（0〜1 の位置。端がつながる物）の凸凹から、法線の画像を作り、色の画像でないことを設定に書く"""
    heights = [[height_of(x / size, y / size) for x in range(size)] for y in range(size)]
    def pixel(x, y):
        dx = (heights[y][(x + 1) % size] - heights[y][x - 1]) * size / 2
        dy = (heights[(y + 1) % size][x] - heights[y - 1][x]) * size / 2
        n = normalize((-dx, dy, 1.0))
        return (round(128 + 127 * n[0]), round(128 + 127 * n[1]), round(128 + 127 * n[2]), 255)
    write_png(name, size, size, pixel)
    path = RESOURCES / "Json" / "TextureSettings.json"
    settings = json.loads(path.read_text(encoding="utf-8"))
    settings["Textures"][f"{name}.png"] = {"sRGB": False}
    path.write_text(json.dumps(settings, indent=4, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


# ------------------------------ 空 ------------------------------

def write_sky(path, color_of, size=256):
    """color_of(向き) が返すリニアの色で、キューブマップの空（8 bit の DDS）を作る"""
    header = struct.pack("<7I44x", 124, 0x100F, size, size, size * 4, 0, 1)
    header += struct.pack("<2I4s5I", 32, 0x41, b"", 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
    header += struct.pack("<5I", 0x1008, 0xFE00, 0, 0, 0)
    # 面の並びと向きは、CubeFace.hlsli の CubeDirection と同じ
    faces = (lambda u, v: (1, v, -u), lambda u, v: (-1, v, u), lambda u, v: (u, 1, -v), lambda u, v: (u, -1, v), lambda u, v: (u, v, 1), lambda u, v: (-u, v, -1))
    encode = lambda c: round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * min(c, 1.0) ** (1 / 2.4) - 0.055))
    body = bytearray()
    for face in faces:
        for y in range(size):
            for x in range(size):
                d = face((x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2)
                length = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
                body += bytes((*(encode(c) for c in color_of((d[0] / length, d[1] / length, d[2] / length))), 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"DDS " + header + body)


def direction_to(pitch, yaw):
    """Actor の rotate（度）が向く先"""
    p, y = math.radians(pitch), math.radians(yaw)
    return (math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))


# ------------------------------ シーン ------------------------------

def write_particles(name, **changes):
    """粒子のプリセット。速さは、1/60 秒に進む距離"""
    write_json(RESOURCES / "Json" / "ParticlePresets" / "Presets" / f"{name}.json", {
        "position": [0, 0, 0], "damping": 1.0, "randomFlags": 0, "useAlphaFade": False, "useScaleFade": False, "endScaleDefault": [0, 0, 0],
        "isActive": True, "isEmitting": True, "isNormalize": False, "useForceField": False, "blendMode": 2, "billboard": True, "texturePath": "EngineResources/Texture/circle.dds"} | changes)


def light(kind, color, intensity, reach, decay=1.6, shadow=False, **values):
    return ("LightComponent", {"type": kind, "color": [*color, 1.0], "intensity": intensity, "range": reach, "decay": decay, "castShadow": shadow, **values})


def particles(preset):
    return ("ParticleSystemComponent", {"preset": preset})


def script(name, **values):
    return ("ScriptComponent", {"script": name, **values})


def begin_scene(views, pixel_art, sky, sky_light, moon_rotate, moon_color, moon_intensity, shadow_distance, sun="Moon", effects="Bloom", near=0.1, far=200.0, **control_values):
    """カメラ・Pixel Art・操作・空・月（sun が名前）・ポストエフェクトを置く。views は (名前, 位置, 向き) を 3 つ。control_values は操作のスクリプトの欄"""
    scene = Scene()
    camera = scene.actor("Main Camera", views[0][1], views[0][2], components={"CameraComponent": ("CameraComponent", {"fovY": 1.0471976, "nearClip": near, "farClip": far, "priority": 0})})
    pixels = scene.actor("Pixel Art", components={"PixelArtComponent": ("PixelArtComponent", pixel_art)})
    control = scene.actor("PixelArtDemoControl")
    points = [scene.actor(f"View {i} {name}", position, rotate) for i, (name, position, rotate) in enumerate(views, 3)]
    scene.actors[control - 1]["components"] = {"PixelArtDemoControl": {"type": "ScriptComponent", "order": 0, "properties": {
        "script": "PixelArtDemoControl", "camera": {"actor": camera}, "pixelArt": {"actor": pixels}, "viewpoints": [{"actor": p} for p in points], **control_values}}}
    scene.actor(effects, components={"PostProcessComponent": ("PostProcessComponent", {"profile": effects})})
    scene.actor("Sky Box", components={"SkyBoxComponent": ("SkyBoxComponent", {"texture": sky, "skyLightIntensity": sky_light})})
    scene.actor(sun, rotate=moon_rotate, components={"LightComponent": ("LightComponent", {"type": "Directional", "color": [*moon_color, 1.0], "intensity": moon_intensity, "shadowDistance": shadow_distance})})
    return scene
