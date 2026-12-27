"""PixelArtAlley と PixelArtVillage のシーンを作る道具。make_pixel_art_alley.py と make_pixel_art_village.py が使う"""
import math
import struct

from make_pixel_art_demo import RESOURCES, Mesh, Scene, add, box, write_json


# ------------------------------ モデル ------------------------------

def surface(color, roughness=0.95, **values):
    """ライトで照らされる材質の値"""
    return {"color": [*color, 1.0], "roughness": roughness, **values}


def glow(color, intensity):
    """自分で光る材質の値。1 を超えた明るさは Bloom で広がる"""
    return {"color": [0.0, 0.0, 0.0, 1.0], "emissiveColor": list(color), "emissiveIntensity": intensity}


class Model:
    """色ごとに分けたメッシュの組。Actor には、色の数だけ Mesh コンポーネントを付ける（色は Inspector で変えられる）"""

    written = {}  # 名前 → 書き出したモデル

    def __init__(self, folder, name):
        self.folder, self.name, self.parts = folder, name, {}

    def __getitem__(self, part):
        return self.parts.setdefault(part, Mesh())

    def write(self):
        for part, mesh in self.parts.items():
            mesh.write(f"{self.name}_{part}", RESOURCES / "Model" / self.folder)
        Model.written[self.name] = self

    def components(self, paint, cast_shadow=True):
        """paint は {色の名前: 材質の値}"""
        flags = {} if cast_shadow else {"CastShadow": False}
        return {part.title().replace("_", ""): ("MeshComponent", {"model": f"{self.folder}/{self.name}_{part}.obj", "renderSettings": {
            "Material": "PixelArtDemo", "Values": paint[part], **flags}, "visible": True}) for part in self.parts}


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


def begin_scene(views, pixel_art, sky, sky_light, moon_rotate, moon_color, moon_intensity, shadow_distance):
    """カメラ・Pixel Art・操作・空・月・Bloom を置く。views は (名前, 位置, 向き) を 3 つ"""
    scene = Scene()
    camera = scene.actor("Main Camera", views[0][1], views[0][2], components={"CameraComponent": ("CameraComponent", {"fovY": 1.0471976, "nearClip": 0.1, "farClip": 200.0, "priority": 0})})
    pixels = scene.actor("Pixel Art", components={"PixelArtComponent": ("PixelArtComponent", pixel_art)})
    control = scene.actor("PixelArtDemoControl")
    points = [scene.actor(f"View {i} {name}", position, rotate) for i, (name, position, rotate) in enumerate(views, 3)]
    scene.actors[control - 1]["components"] = {"PixelArtDemoControl": {"type": "ScriptComponent", "order": 0, "properties": {
        "script": "PixelArtDemoControl", "camera": {"actor": camera}, "pixelArt": {"actor": pixels}, "viewpoints": [{"actor": p} for p in points]}}}
    scene.actor("Bloom", components={"PostProcessComponent": ("PostProcessComponent", {"profile": "Bloom"})})
    scene.actor("Sky Box", components={"SkyBoxComponent": ("SkyBoxComponent", {"texture": sky, "skyLightIntensity": sky_light})})
    scene.actor("Moon", rotate=moon_rotate, components={"LightComponent": ("LightComponent", {"type": "Directional", "color": [*moon_color, 1.0], "intensity": moon_intensity, "shadowDistance": shadow_distance})})
    return scene
