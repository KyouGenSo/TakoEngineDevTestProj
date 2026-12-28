"""PixelArtDemo シーンのモデル・マテリアル・パーティクル・シーンのファイルを作る。

python tools/make_pixel_art_demo.py

石の形と並べ方は texel-splatting のデモ（https://github.com/dylanebert/texel-splatting の demo/scene.ts）から移した。
  MIT License  Copyright (c) 2026 Dylan Ebert
シーンのファイルも上書きするので、エディタで直した物を残したいときは流さない。
"""
import json
import math
import pathlib
import random
import struct
import zlib

RESOURCES = pathlib.Path(__file__).resolve().parent.parent / "GameProject" / "resources"
MODELS = RESOURCES / "Model" / "PixelArtDemo"
SCENE = "PixelArtDemo"


# ------------------------------ 計算 ------------------------------

def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def normalize(a):
    length = math.sqrt(dot(a, a))
    return mul(a, 1.0 / length) if length > 1e-9 else (0.0, 1.0, 0.0)


# ------------------------------ メッシュ ------------------------------

class Mesh:
    """頂点（位置・法線）と三角形。三角形は、X を右・Z を手前に見て、外から反時計回り"""

    has_uv = False  # True なら、write が UV も書く

    def __init__(self):
        self.positions, self.normals, self.triangles = [], [], []

    def vertex(self, position, normal):
        self.positions.append(position)
        self.normals.append(normal)
        return len(self.positions) - 1

    def flat(self, *corners):
        """平らな面（凸の多角形）を足す"""
        normal = normalize(cross(sub(corners[1], corners[0]), sub(corners[2], corners[0])))
        ids = [self.vertex(p, normal) for p in corners]
        self.triangles += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]

    def uv(self, index):
        """面の正面から見て右が +u、下が +v。長さはメートルのままで、画像の大きさには材質の uvTransform で合わせる"""
        (x, y, z), n = self.positions[index], self.normals[index]
        axis = max(range(3), key=lambda i: abs(n[i]))
        if axis == 0:
            return (z if n[0] > 0 else -z, -y)
        return (x, -z if n[1] > 0 else z) if axis == 1 else (x if n[2] < 0 else -x, -y)

    def write(self, name, folder=MODELS):
        """エンジンは OBJ を読むときに X を反転するので、先に反転しておく（ここでの位置が、そのままワールドの位置になる）"""
        lines = [f"mtllib {name}.mtl", f"o {name}", "usemtl white"]
        normals, ids = {}, []
        for n in self.normals:
            key = "%.3f %.3f %.3f" % (-n[0], n[1], n[2])
            ids.append(normals.setdefault(key, len(normals) + 1))
        lines += ["v %.4f %.4f %.4f" % (-x, y, z) for x, y, z in self.positions]
        lines += [f"vn {key}" for key in normals]
        coordinates, uv_ids = {}, [""] * len(ids)
        if self.has_uv:
            # エンジンは v を 1 - v にして読む
            uv_ids = [coordinates.setdefault("%.4f %.4f" % (u, 1 - v), len(coordinates) + 1) for u, v in map(self.uv, range(len(ids)))]
            lines += [f"vt {key}" for key in coordinates]
        lines += ["f " + " ".join(f"{i + 1}/{uv_ids[i]}/{ids[i]}" for i in reversed(t)) for t in self.triangles]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.obj").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        (folder / f"{name}.mtl").write_text("newmtl white\nKd 1 1 1\n", encoding="utf-8", newline="\n")


def noise3(x, y, z):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    ux, uy, uz = ((v * v * (3 - 2 * v)) for v in (x - ix, y - iy, z - iz))

    def h(a, b, c):
        v = math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5
        return v - math.floor(v)

    def mix(a, b, t): return a + (b - a) * t

    return mix(*(mix(mix(h(ix, iy, k), h(ix + 1, iy, k), ux), mix(h(ix, iy + 1, k), h(ix + 1, iy + 1, k), ux), uy) for k in (iz, iz + 1)), uz)


def stone(seed, subdivisions=8):
    """1 辺 1 の箱を、上を細くしてから凸凹にした石"""
    mesh = Mesh()
    faces = [((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
             ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (0, 0, -1), (1, 0, 0))]
    offset = (seed * 17.3, seed * 31.7, seed * 53.1)
    for normal, right, up in faces:
        base = len(mesh.positions)
        for j in range(subdivisions + 1):
            for i in range(subdivisions + 1):
                p = add(mul(normal, 0.5), add(mul(right, i / subdivisions - 0.5), mul(up, j / subdivisions - 0.5)))
                taper = 1 - 0.15 * min(max(p[1] + 0.5, 0.0), 1.0) ** 1.5
                p = (p[0] * taper, p[1], p[2] * taper)
                wobble = sum((noise3(*add(mul(p, f), offset)) - 0.5) * a for f, a in ((3.0, 0.12), (7.0, 0.04)))
                mesh.vertex(add(p, mul(normalize(p), wobble)), (0.0, 0.0, 0.0))
        for j in range(subdivisions):
            for i in range(subdivisions):
                a = base + j * (subdivisions + 1) + i
                c = a + subdivisions + 1
                mesh.triangles += [(a, a + 1, c + 1), (a, c + 1, c)]
    for t in mesh.triangles:
        p = [mesh.positions[i] for i in t]
        n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
        for i in t:
            mesh.normals[i] = add(mesh.normals[i], n)
    mesh.normals = [normalize(n) for n in mesh.normals]
    return mesh


def tube(mesh, a, b, radius_a, radius_b, sides):
    """a から b への、先の細い角柱（底は閉じない）"""
    axis = normalize(sub(b, a))
    right = normalize(cross(axis, (0.0, 0.0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0.0, 0.0)))
    up = cross(axis, right)
    def ring(center, radius):
        return [add(center, add(mul(right, radius * math.cos(2 * math.pi * i / sides)), mul(up, radius * math.sin(2 * math.pi * i / sides)))) for i in range(sides)]
    lower, upper = ring(a, radius_a), ring(b, radius_b)
    for i in range(sides):
        k = (i + 1) % sides
        mesh.flat(lower[i], lower[k], upper[k], upper[i])
    mesh.flat(*upper)


def blob(mesh, center, radius, rng):
    """でこぼこの、面の平らな球"""
    t = (1 + math.sqrt(5)) / 2
    points = [normalize(p) for p in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    middles = {}
    def middle(a, b):
        key = (min(a, b), max(a, b))
        if key not in middles:
            points.append(normalize(add(points[a], points[b])))
            middles[key] = len(points) - 1
        return middles[key]
    split = []
    for a, b, c in faces:
        ab, bc, ca = middle(a, b), middle(b, c), middle(c, a)
        split += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    moved = [add(center, mul((p[0], p[1] * 0.8, p[2]), radius * rng.uniform(0.85, 1.12))) for p in points]
    for face in split:
        mesh.flat(*(moved[i] for i in face))


def box(mesh, center, size):
    x, y, z = (s / 2 for s in size)
    corner = lambda sx, sy, sz: add(center, (sx * x, sy * y, sz * z))
    for face in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)],
                 [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)],
                 [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]):
        mesh.flat(*(corner(*c) for c in face))


# ------------------------------ 配置 ------------------------------

PATH_DIRECTION = (0.8, 0.6)
POND, POND_RADIUS = (-7.5, 0.0), 2.2
CAMPFIRE = (2.0, 4.6)
GRASS_TILE, GRASS_TILES = 10.0, 4


def path_offset(t):
    """小道の真ん中の、向きに直角なずれ"""
    return 0.5 * math.sin(t * 0.35) + 0.25 * math.sin(t * 0.9 + 1.0)


def path_half_width(t, side):
    return 0.85 + 0.25 * (noise3(t * 1.7, side * 9.1, 0.0) - 0.5) * 2.0


def on_path(x, z, margin):
    t = x * PATH_DIRECTION[0] + z * PATH_DIRECTION[1]
    s = -x * PATH_DIRECTION[1] + z * PATH_DIRECTION[0]
    return abs(s - path_offset(t)) < path_half_width(t, 1 if s > path_offset(t) else -1) + margin


def build_models():
    stone(0).write("stone_a")
    stone(1).write("stone_b")

    ground = Mesh()
    ground.flat((-60, 0, 60), (60, 0, 60), (60, 0, -60), (-60, 0, -60))
    ground.write("ground")

    path = Mesh()
    dx, dz = PATH_DIRECTION
    rows = []
    for i in range(121):
        t = -30 + i * 0.5
        point = lambda s: (dx * t - dz * s, 0.02, dz * t + dx * s)
        rows.append([path.vertex(point(path_offset(t) + side * path_half_width(t, side)), (0.0, 1.0, 0.0)) for side in (-1, 1)])
    for (a, b), (c, d) in zip(rows, rows[1:]):
        path.triangles += [(a, b, d), (a, d, c)]
    path.write("path")

    rng = random.Random(7)
    for row in range(GRASS_TILES):
        for column in range(GRASS_TILES):
            grass = Mesh()
            for _ in range(520):
                x, z = rng.uniform(-0.5, 0.5) * GRASS_TILE, rng.uniform(-0.5, 0.5) * GRASS_TILE
                wx, wz = x + tile_center(column), z + tile_center(row)
                if on_path(wx, wz, 0.1) or math.dist((wx, wz), POND) < POND_RADIUS + 0.2 or math.dist((wx, wz), CAMPFIRE) < 1.5:
                    continue
                # 葉は、ノイズの濃い所にまとまって高く生える
                density = noise3(wx * 0.45, 0.0, wz * 0.45)
                if rng.random() > 0.25 + density:
                    continue
                height, width, turn = 0.16 + 0.42 * density * rng.uniform(0.7, 1.2), rng.uniform(0.05, 0.09), rng.uniform(0, 2 * math.pi)
                side, lean = (math.cos(turn) * width, 0.0, math.sin(turn) * width), rng.uniform(-0.12, 0.12)
                ids = [grass.vertex(p, (0.0, 1.0, 0.0)) for p in (sub((x, 0.0, z), side), add((x, 0.0, z), side), (x + lean, height, z + lean * 0.5))]
                grass.triangles.append(tuple(ids))
            grass.write(f"grass_{row}{column}")

    trunk, leaves = Mesh(), Mesh()
    rng = random.Random(3)
    knots = [(0.0, 0.0, 0.0), (0.08, 1.1, 0.05), (-0.05, 2.1, 0.1), (0.1, 3.0, 0.0)]
    for i, (a, b) in enumerate(zip(knots, knots[1:])):
        tube(trunk, a, b, 0.3 - 0.07 * i, 0.23 - 0.07 * i, 7)
    for tip in ((0.9, 2.7, 0.3), (-0.8, 2.6, -0.4), (0.1, 2.8, -0.9)):
        tube(trunk, knots[2], tip, 0.09, 0.05, 5)
    for center, radius in (((0.1, 3.7, 0.0), 1.15), ((1.0, 3.1, 0.35), 0.8), ((-0.9, 3.05, -0.4), 0.85), ((0.1, 3.0, -1.0), 0.75), ((-0.2, 3.1, 0.95), 0.7)):
        blob(leaves, center, radius, rng)
    trunk.write("tree_trunk")
    leaves.write("tree_leaves")

    bare = Mesh()
    rng = random.Random(11)
    def grow(start, direction, length, radius, depth):
        end = add(start, mul(direction, length))
        tube(bare, start, end, radius, radius * 0.7, 6 if depth > 2 else 4)
        if depth == 0:
            return
        for _ in range(3 if depth > 2 else 2):
            spread = (rng.uniform(-1, 1), rng.uniform(-0.1, 0.6), rng.uniform(-1, 1))
            grow(end, normalize(add(direction, mul(spread, 0.85))), length * rng.uniform(0.62, 0.8), radius * 0.62, depth - 1)
    grow((0.0, 0.0, 0.0), normalize((0.05, 1.0, 0.03)), 1.5, 0.2, 4)
    bare.write("tree_bare")

    logs = Mesh()
    for i in range(5):
        turn = 2 * math.pi * i / 5 + 0.3
        tube(logs, (math.cos(turn) * 0.55, 0.05, math.sin(turn) * 0.55), (math.cos(turn + 0.4) * 0.08, 0.5, math.sin(turn + 0.4) * 0.08), 0.08, 0.06, 6)
    logs.write("campfire_logs")

    ring = Mesh()
    rng = random.Random(5)
    for i in range(10):
        turn = 2 * math.pi * i / 10
        blob(ring, (math.cos(turn) * 0.85, 0.08, math.sin(turn) * 0.85), rng.uniform(0.18, 0.25), rng)
    ring.write("campfire_stones")

    panel, frame = Mesh(), Mesh()
    box(panel, (0.0, 0.0, 0.0), (0.9, 0.9, 0.9))
    for a in (-0.45, 0.45):
        for b in (-0.45, 0.45):
            box(frame, (a, 0.0, b), (0.14, 1.04, 0.14))
            box(frame, (0.0, a, b), (0.76, 0.14, 0.14))
            box(frame, (a, b, 0.0), (0.14, 0.14, 0.76))
    panel.write("crate_panel")
    frame.write("crate_frame")

    water = Mesh()
    rim = [(math.cos(a) * r, 0.0, -math.sin(a) * r) for a, r in ((2 * math.pi * i / 24, POND_RADIUS * (0.9 + 0.2 * noise3(i * 0.7, 3.0, 0.0))) for i in range(24))]
    water.flat(*rim)
    water.write("pond")


def tile_center(index):
    return (index - (GRASS_TILES - 1) / 2) * GRASS_TILE


# ------------------------------ マテリアルとパーティクル ------------------------------

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def write_particle_texture(name, width, height, alpha_of):
    """白い画像。alpha_of(x, y) は、-1〜1 の位置（y は下が正）での不透明度"""
    write_png(name, width, height, lambda x, y: (255, 255, 255, round(255 * alpha_of((x + 0.5) / width * 2 - 1, (y + 0.5) / height * 2 - 1))))


def write_png(name, width, height, pixel_of):
    """pixel_of(x, y) は、左上から数えた画素の (R, G, B, A)。0〜255"""
    rows = b"".join(b"\0" + b"".join(bytes(pixel_of(x, y)) for x in range(width)) for y in range(height))
    chunk = lambda tag, body: struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    path = RESOURCES / "Texture" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def smoke_alpha(x, y):
    """真ん中が濃く、縁へ透けていく丸"""
    return max(0.0, 1.0 - math.hypot(x, y)) ** 0.7


def build_materials():
    materials = RESOURCES / "Materials"
    write_json(materials / "PixelArtDemo.mat.json", {"Shader": "PBR", "Values": {"roughness": 0.95}, "Textures": {}})
    write_json(materials / "PixelArtDemoGrass.mat.json", {"Shader": "PBR", "Values": {"roughness": 1.0}, "Textures": {}, "Cull": "None"})
    write_json(materials / "PixelArtDemoWater.mat.json", {"Shader": "PBR", "Values": {"roughness": 0.12, "color": [0.06, 0.22, 0.26, 0.7]}, "Textures": {}, "Blend": "Alpha", "DepthWrite": False, "Queue": 3000})

    # 速さは、1/60 秒に進む距離
    def particles(**changes):
        value = {
            "type": 0, "position": [0, 0, 0], "radius": 0.25, "particleCount": 6, "frequency": 0.04, "scaleRangeX": [0.3, 0.5], "scaleRangeY": [0.3, 0.5],
            "velRangeX": [-0.004, 0.004], "velRangeY": [0.015, 0.032], "velRangeZ": [-0.004, 0.004], "lifeTimeRange": [0.5, 0.9], "randomFlags": 0, "damping": 0.99,
            "startColor": [1.0, 0.45, 0.1, 0.6], "endColor": [0.8, 0.08, 0.0, 0.0], "useAlphaFade": True, "useScaleFade": True, "endScaleDefault": [0.05, 0.05, 0.05],
            "isActive": True, "isEmitting": True, "isNormalize": False, "blendMode": 0, "billboard": True, "texturePath": "EngineResources/Texture/circle.dds",
        }
        return value | changes

    presets = RESOURCES / "Json" / "ParticlePresets" / "Presets"
    write_json(presets / "PixelArtDemoFire.json", particles())
    write_json(presets / "PixelArtDemoSmoke.json", particles(
        particleCount=1, frequency=0.12, radius=0.15, blendMode=2, scaleRangeX=[0.4, 0.6], scaleRangeY=[0.4, 0.6], velRangeY=[0.012, 0.02], lifeTimeRange=[1.8, 2.6],
        texturePath="PixelArtDemo/smoke.png",
        startColor=[0.55, 0.53, 0.52, 0.14], endColor=[0.7, 0.7, 0.7, 0.0], endScaleDefault=[1.1, 1.1, 1.1]))


# ------------------------------ シーン ------------------------------

class Scene:
    def __init__(self):
        self.actors = []

    def actor(self, name, translate=(0, 0, 0), rotate=(0, 0, 0), scale=(1, 1, 1), parent=None, active=True, components=None):
        """rotate は度。components は {名前: (型, 欄)}"""
        actor = {
            "id": len(self.actors) + 1, "type": "Actor",
            "properties": {"active": active, "name": name, "tags": [], "transform": {
                "rotate": [round(math.radians(r), 5) for r in rotate], "scale": list(scale), "translate": [round(t, 4) for t in translate]}},
            "components": {key: {"type": type_name, "order": i, "properties": values} for i, (key, (type_name, values)) in enumerate((components or {}).items())},
        }
        if parent:
            actor["parent"] = parent
        self.actors.append(actor)
        return actor["id"]

    def write(self, name=SCENE):
        folder = RESOURCES / "Json" / "Scenes" / f"{name}.scene"
        write_json(folder.with_name(f"{name}.scene.json"), {"format": 2})
        for actor in self.actors:
            write_json(folder / f"{actor['id']}.json", actor)
        (folder / "order.txt").write_text("".join(f"{a['id']}\n" for a in self.actors), encoding="utf-8", newline="\n")


def mesh(model, color, material="PixelArtDemo", **values):
    return ("MeshComponent", {"model": f"PixelArtDemo/{model}.obj", "renderSettings": {"Material": material, "Values": {"color": [*color, 1.0], **values}}, "visible": True})


def fallen_rotation(y, z):
    """参考の「Z の後に Y」の回転を、エンジンの X → Y → Z の順の角度（度）に直す"""
    cy, sy, cz, sz = math.cos(math.radians(y)), math.sin(math.radians(y)), math.cos(math.radians(z)), math.sin(math.radians(z))
    # 列ベクトルの行列 Ry * Rz の成分から、Rz * Ry * Rx の角度を引く
    m00, m10, m20, m21, m22 = cy * cz, sz, -sy * cz, sy * sz, cy
    return tuple(math.degrees(a) for a in (math.atan2(m21, m22), math.asin(-m20), math.atan2(m10, m00)))


def build_scene():
    scene = Scene()
    stone_color, ground_color, path_color = (0.42, 0.41, 0.35), (0.13, 0.2, 0.06), (0.36, 0.27, 0.16)
    wood, bark = (0.4, 0.24, 0.11), (0.2, 0.13, 0.08)

    camera = scene.actor("Main Camera", (5.0, 1.8, -7.0), (4, -14, 0), components={"CameraComponent": ("CameraComponent", {"fovY": 1.0471976, "nearClip": 0.1, "farClip": 200.0, "priority": 0})})
    pixel_art = scene.actor("Pixel Art", components={"PixelArtComponent": ("PixelArtComponent", {
        "dotResolution": 384, "colorBands": 32, "outlineStrength": 1.0, "highlightStrength": 1.0, "gridStep": 1.0})})
    control = scene.actor("PixelArtDemoControl")
    scene.actor("Sky Box", components={"SkyBoxComponent": ("SkyBoxComponent", {"texture": "EngineResources/Texture/my_skybox.dds", "skyLightIntensity": 0.7})})
    scene.actor("Sun", rotate=(34, 52, 0), components={"LightComponent": ("LightComponent", {"type": "Directional", "color": [1.0, 0.9, 0.74, 1.0], "intensity": 2.6, "shadowDistance": 60.0})})
    views = [scene.actor("View 3 Ruins", (5.0, 1.8, -7.0), (4, -14, 0)),
             scene.actor("View 4 Campfire", (5.4, 1.6, 1.0), (9, -43, 0)),
             scene.actor("View 5 Overview", (13.0, 8.0, -13.0), (24, -42, 0))]

    scene.actor("Ground", components={"MeshComponent": mesh("ground", ground_color)})
    scene.actor("Path", components={"MeshComponent": mesh("path", path_color)})
    grass = scene.actor("Grass")
    for row in range(GRASS_TILES):
        for column in range(GRASS_TILES):
            shade = 1.0 + 0.12 * ((row * 3 + column * 5) % 4 - 1.5) / 1.5
            scene.actor(f"Grass {row}{column}", (tile_center(column), 0, tile_center(row)), parent=grass,
                        components={"MeshComponent": mesh(f"grass_{row}{column}", [round(c * shade, 3) for c in (0.2, 0.34, 0.08)], "PixelArtDemoGrass")})

    stones = scene.actor("Stones")
    def put(name, kind, position, rotate, scale):
        scene.actor(name, position, rotate, scale, stones, components={"MeshComponent": mesh(f"stone_{kind}", stone_color)})
    for name, kinds, (x, z), turn, column, spacing, column_y, lintel, lintel_y in (
            ("Hero Arch", "aba", (9, 8), 30, (1.6, 4.5, 1.0), 1.85, 2.25, (5.3, 0.8, 1.1), 4.9),
            ("North Trilithon", "bab", (0, -15), 0, (1.8, 5.2, 1.2), 2.0, 2.6, (5.8, 0.9, 1.3), 5.6),
            ("West Trilithon", "bab", (-6.3, 9), 288, (1.5, 5.4, 1.2), 1.8, 2.7, (5.2, 0.9, 1.3), 5.8)):
        cx, cz = math.cos(math.radians(turn)) * spacing, -math.sin(math.radians(turn)) * spacing
        put(f"{name} Left", kinds[0], (x - cx, column_y, z - cz), (0, turn, 0), column)
        put(f"{name} Right", kinds[1], (x + cx, column_y, z + cz), (0, turn, 0), column)
        put(f"{name} Lintel", kinds[2], (x, lintel_y, z), (0, turn, 0), lintel)
    for i, (kind, position, turn, scale) in enumerate((("a", (7.6, 1.6, -2.5), 55, (1.2, 3.2, 0.9)), ("b", (-1, 1.75, 7), 205, (1.3, 3.5, 0.9)),
                                                       ("a", (-4, 1.3, 6.9), 260, (1.1, 2.6, 0.85)), ("b", (2.5, 1.5, -7.6), 340, (1.2, 3.0, 0.9))), 1):
        put(f"Standing Stone {i}", kind, position, (0, turn, 0), scale)
    put("Fallen Stone", "a", (11.3, 0.45, 7), fallen_rotation(60, 80), (1.4, 3.8, 0.9))
    put("Heel Stone", "b", (0, 1.4, -20), (0, 0, 0), (2.0, 2.8, 1.4))

    for i, (position, turn, size, leaf) in enumerate((((-11.5, 0, 3.5), 20, 1.25, (0.16, 0.3, 0.07)), ((14.5, 0, 0.5), 130, 1.1, (0.2, 0.32, 0.07)),
                                                      ((4.0, 0, 15.5), 250, 1.35, (0.34, 0.22, 0.05)), ((-10.0, 0, -9.0), 80, 1.0, (0.17, 0.3, 0.08))), 1):
        scene.actor(f"Tree {i}", position, (0, turn, 0), (size, size, size), components={"Trunk": mesh("tree_trunk", bark), "Leaves": mesh("tree_leaves", leaf)})
    scene.actor("Bare Tree", (-2.2, 0, 3.4), (0, 40, 0), components={"MeshComponent": mesh("tree_bare", bark)})

    fire = (CAMPFIRE[0], 0.0, CAMPFIRE[1])
    campfire = scene.actor("Campfire", fire, components={"Logs": mesh("campfire_logs", wood), "Stones": mesh("campfire_stones", (0.25, 0.24, 0.22))})
    scene.actor("Fire", (0, 0.45, 0), parent=campfire, components={
        "ParticleSystemComponent": ("ParticleSystemComponent", {"preset": "PixelArtDemoFire"}),
        "LightComponent": ("LightComponent", {"type": "Point", "color": [1.0, 0.5, 0.18, 1.0], "intensity": 4.0, "range": 7.0, "decay": 1.6, "castShadow": True})})
    scene.actor("Smoke", (0, 1.2, 0), parent=campfire, components={"ParticleSystemComponent": ("ParticleSystemComponent", {"preset": "PixelArtDemoSmoke"})})

    scene.actor("Pond", (POND[0], 0.03, POND[1]), components={"MeshComponent": ("MeshComponent", {"model": "PixelArtDemo/pond.obj", "renderSettings": {"Material": "PixelArtDemoWater", "Values": {}}, "visible": True})})
    crate = scene.actor("Crate", (6.2, 0.53, 0.8), (0, 25, 0), components={"Panel": mesh("crate_panel", wood), "Frame": mesh("crate_frame", (0.55, 0.36, 0.17))})
    scene.actor("Crate Small", (5.2, 0.32, 4.6), (0, 62, 0), (0.6, 0.6, 0.6), components={"Panel": mesh("crate_panel", wood), "Frame": mesh("crate_frame", (0.55, 0.36, 0.17))})

    orbs = scene.actor("Orbs", (0.5, 2.2, 0.0), components={"Spinner": ("ScriptComponent", {"script": "Spinner", "speed": 0.45, "axis": [0.0, 1.0, 0.0]})})
    for i, color in enumerate(((0.3, 0.65, 1.0), (1.0, 0.4, 0.75), (0.45, 1.0, 0.5))):
        turn = 2 * math.pi * i / 3
        scene.actor(f"Orb {i + 1}", (math.cos(turn) * 3.0, 0.5 * math.sin(turn * 2), math.sin(turn) * 3.0), scale=(0.35, 0.35, 0.35), parent=orbs, components={
            "MeshComponent": ("MeshComponent", {"model": "HalfToneDemo/smooth_sphere.obj", "renderSettings": {"Material": "PixelArtDemo", "Values": {
                "color": [0.0, 0.0, 0.0, 1.0], "emissiveColor": list(color), "emissiveIntensity": 2.0}}, "visible": True}),
            "LightComponent": ("LightComponent", {"type": "Point", "color": [*color, 1.0], "intensity": 2.0, "range": 5.0, "decay": 1.6})})

    scene.actors[control - 1]["components"] = {"PixelArtDemoControl": {"type": "ScriptComponent", "order": 0, "properties": {
        "script": "PixelArtDemoControl", "camera": {"actor": camera}, "pixelArt": {"actor": pixel_art}, "crate": {"actor": crate}, "viewpoints": [{"actor": v} for v in views]}}}
    scene.write()
    return len(scene.actors)


if __name__ == "__main__":
    # fallen_rotation の確認：Rz * Ry * Rx に戻すと、元の Ry * Rz になる
    rx, ry, rz = (math.radians(a) for a in fallen_rotation(60, 80))
    v = (0.3, -0.7, 0.5)
    rotate = lambda p, a, i, k: tuple(p[i] * math.cos(a) - p[k] * math.sin(a) if n == i else p[i] * math.sin(a) + p[k] * math.cos(a) if n == k else p[n] for n in range(3))
    engine = rotate(rotate(rotate(v, rx, 1, 2), ry, 2, 0), rz, 0, 1)
    source = rotate(rotate(v, math.radians(80), 0, 1), math.radians(60), 2, 0)
    assert all(abs(a - b) < 1e-6 for a, b in zip(engine, source)), (engine, source)

    build_models()
    write_particle_texture("PixelArtDemo/smoke", 64, 64, smoke_alpha)
    build_materials()
    print(f"{build_scene()} actors, {sum(f.stat().st_size for f in MODELS.iterdir()) // 1024} KB")
