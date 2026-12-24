"""
Paints every empire's picture from its own capital: public/images/capitals/<id>.jpg, and <id>-tall.webp for phones.

    blender -b --python scripts/cities/portrait.py -- [empire-id ...] [--tall] [--fast] [--out <folder>]

One hand made them all: the same stone, air and lens, and an hour of the day for each empire. Nothing here comes from
outside this repository.
"""

from __future__ import annotations

import json
import math
import sys
import time
import zlib
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).parent))
from build import PLANS, colours, lamp, linear, scene  # noqa: E402
from kit import *  # noqa: E402, F403
from places import raise_town  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "public/images/capitals"

# Sky high up, sky low down, haze, sunlight, sun strength, sun height in degrees, sun bearing (0 is behind the reader's left shoulder).
HOURS = {
    "dawn": ("#2F62B5", "#FFD0A6", "#F2C3AE", "#FFD9B0", 6.0, 17, -58),
    "morning": ("#1565C0", "#BFE3F0", "#BFDDE8", "#FFEFD6", 6.4, 36, -46),
    "noon": ("#0E63B8", "#C6EAF2", "#C3E3EC", "#FFF4E2", 6.6, 47, -35),
    "gold": ("#2E78B8", "#FFE0A0", "#F2D3A0", "#FFDCA0", 6.6, 22, 52),
    "ember": ("#3B3F94", "#FFA05A", "#EDA07C", "#FFC48C", 6.4, 15, 60),
    "rose": ("#4150AE", "#FFB9B4", "#E5B2C0", "#FFD2B4", 6.0, 17, -64),
    "rain": ("#2A7C94", "#D3EFDC", "#BEDCD2", "#FFF4D8", 5.6, 34, 48),
}
HOUR = {
    "pandya-dynasty": "morning", "mahajanapadas": "dawn", "maurya-empire": "gold", "chola-empire": "ember", "chera-dynasty": "rain",
    "satavahana-empire": "morning", "kushan-empire": "morning", "pallava-empire": "rose", "gupta-empire": "dawn", "chalukya-empire": "ember",
    "rajput-mewar": "gold", "pala-empire": "rain", "rashtrakuta-empire": "ember", "hoysala-empire": "morning", "amber-jaipur": "rose",
    "kakatiya-dynasty": "gold", "delhi-sultanate": "ember", "ahom-kingdom": "rain", "vijayanagara-empire": "gold", "mughal-empire": "rose",
    "maratha-empire": "rain", "mysore-kingdom": "gold", "sikh-empire": "noon",
}  # fmt: skip
SNOW = {"kushan-empire"}


class Nodes:
    """A shorter way to wire a material."""

    def __init__(self, tree):
        self.tree = tree

    def __call__(self, kind: str, inputs: dict | None = None, **settings):
        node = self.tree.nodes.new(f"ShaderNode{kind}")
        for k, v in settings.items():
            setattr(node, k, v)
        for k, v in (inputs or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                self.tree.links.new(v, node.inputs[k])
            else:
                node.inputs[k].default_value = v
        return node

    def maths(self, op: str, a, b=0.0, clamp=False):
        return self("Math", {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]

    def mix(self, k, a, b, blend="MIX"):
        node = self("Mix", {0: k}, data_type="RGBA", blend_type=blend)
        for socket, v in ((node.inputs[6], a), (node.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.tree.links.new(v, socket)
            else:
                socket.default_value = (*v, 1) if len(v) == 3 else v
        return node.outputs[2]

    def ramp(self, value, *stops):
        node = self("ValToRGB", {0: value})
        for i, (at, c) in enumerate(stops):
            e = node.color_ramp.elements[i] if i < 2 else node.color_ramp.elements.new(at)
            e.position = at
            e.color = (*c, 1) if len(c) == 3 else c
        return node.outputs[0]


def dress(ob, plan: dict, hour: tuple) -> None:
    """The same surfaces the page draws: cut stone, plaster, tiles, leaves and water."""
    paint = colours(plan)
    haze = linear(hour[2])
    for i, mat in enumerate(ob.data.materials):
        tree = mat.node_tree
        tree.nodes.clear()
        n = Nodes(tree)
        at = n("TexCoord").outputs["Object"]
        base = linear(paint[i])
        tone = n("Attribute", attribute_name="tone").outputs["Fac"]
        shade = n.maths("ADD", n.maths("MULTIPLY", tone, 0.0036), 0.54)
        worn = n("TexNoise", {"Vector": at, "Scale": 2.6, "Detail": 9.0, "Roughness": 0.62}).outputs[0]
        fine = n("TexNoise", {"Vector": at, "Scale": 46.0, "Detail": 6.0, "Roughness": 0.65}).outputs[0]
        colour = n.mix(1.0, base, n("CombineColor", {0: shade, 1: shade, 2: shade}).outputs[0], "MULTIPLY")
        bump, rough, metal = fine, 0.86, 0.0
        strength = 0.25
        if i in (STONE, FRIEZE, TRIM, ROOF, JALI, MARBLE, PLASTER, PLASTER_B):
            stained = n.mix(n.ramp(worn, (0.42, (0, 0, 0)), (0.68, (0.75, 0.75, 0.75))), colour, tuple(c * k for c, k in zip(base, (0.62, 0.54, 0.50))))
            colour = n.mix(n.ramp(fine, (0.35, (0.35, 0.35, 0.35)), (0.7, (0, 0, 0))), stained, tuple(c * 0.55 for c in base))
            if i in (STONE, FRIEZE):
                # Courses of cut blocks, seen on whichever side the wall faces.
                sep = n("SeparateXYZ", {0: at})
                along = n.maths("ADD", sep.outputs[0], sep.outputs[1])
                wall = n("CombineXYZ", {0: along, 1: sep.outputs[2]}).outputs[0]
                brick = n("TexBrick", {"Vector": wall, "Scale": 9.0, "Mortar Size": 0.012, "Mortar Smooth": 0.4, "Color1": (1, 1, 1, 1), "Color2": (0.78, 0.78, 0.78, 1), "Mortar": (0.34, 0.34, 0.34, 1)})
                colour = n.mix(0.62, colour, brick.outputs[0], "MULTIPLY")
                bump = n.maths("SUBTRACT", fine, brick.outputs[1])
                strength = 0.4
            if i == MARBLE:
                rough = 0.42
        elif i == GOLD:
            rough, metal, colour, strength = 0.24, 1.0, (0.95, 0.60, 0.17), 0.05
        elif i == ROCK:
            colour = n.mix(worn, tuple(c * 0.45 for c in base), base)
            strength = 0.8
        elif i == TILE:
            colour = n.mix(fine, colour, tuple(c * 0.5 for c in base))
        elif i == LEAF:
            colour = n.mix(tone and n.maths("MULTIPLY", tone, 0.0039), (0.055, 0.13, 0.025), (0.24, 0.33, 0.06))
        relief = n("Bump", {"Strength": strength, "Distance": 0.02, "Height": bump}).outputs[0]
        if i == WATER:
            ripple = n("TexNoise", {"Vector": n("Mapping", {0: at, "Scale": (1.0, 5.0, 1.0)}).outputs[0], "Scale": 7.0, "Detail": 3.0}).outputs[0]
            relief = n("Bump", {"Strength": 0.10, "Distance": 0.02, "Height": ripple}).outputs[0]
            surface = n("BsdfPrincipled", {"Base Color": (0.012, 0.085, 0.10, 1), "Roughness": 0.05, "IOR": 1.33, "Normal": relief}).outputs[0]
        elif i == GLOW:
            surface = n("Emission", {0: (1.0, 0.50, 0.16, 1), 1: 0.9}).outputs[0]
        else:
            body = n("BsdfPrincipled", {"Roughness": rough, "Metallic": metal, "Normal": relief})
            if isinstance(colour, tuple):
                body.inputs["Base Color"].default_value = (*colour, 1)
            else:
                tree.links.new(colour, body.inputs["Base Color"])
            surface = body.outputs[0]
        if i == LEAF:
            through = n("BsdfTranslucent", {0: (0.30, 0.42, 0.05, 1)}).outputs[0]
            surface = n("MixShader", {0: 0.35, 1: surface, 2: through}).outputs[0]
        surface = airy(n, surface, haze)
        if i == LEAF:
            surface = cut_out(n, surface)
        tree.links.new(surface, n("OutputMaterial").inputs[0])


def cut_out(n: Nodes, surface):
    """The outline of a leaf spray or a palm blade, cut from its card as cityShaders.ts does."""
    sep = n("SeparateXYZ", {0: n("Attribute", attribute_name="leafat").outputs["Vector"]})
    x, y = sep.outputs[0], sep.outputs[1]
    px, py = (n.maths("SUBTRACT", n.maths("MULTIPLY", v, 2.0), 1.0) for v in (x, y))
    r = n.maths("SQRT", n.maths("ADD", n.maths("MULTIPLY", px, px), n.maths("MULTIPLY", py, py)))
    a = n.maths("ARCTAN2", py, px)
    lobes = n.maths("POWER", n.maths("ABSOLUTE", n.maths("COSINE", n.maths("ADD", n.maths("MULTIPLY", a, 3.5), n.maths("MULTIPLY", r, 0.8)))), 0.8)
    spray = n.maths("GREATER_THAN", r, n.maths("ADD", n.maths("MULTIPLY", lobes, 0.56), 0.42))
    comb = n.maths("GREATER_THAN", n.maths("FRACT", n.maths("ADD", n.maths("MULTIPLY", x, 90.0), n.maths("MULTIPLY", y, 2.0))), 0.6)
    comb = n.maths("MULTIPLY", comb, n.maths("GREATER_THAN", y, 0.04))
    palm = n.maths("GREATER_THAN", x, 1.1)
    solid = n.maths("LESS_THAN", x, -0.005)
    gone = n.maths("ADD", n.maths("MULTIPLY", palm, comb), n.maths("MULTIPLY", n.maths("SUBTRACT", 1.0, palm), spray))
    gone = n.maths("MULTIPLY", gone, n.maths("SUBTRACT", 1.0, solid), clamp=True)
    return n("MixShader", {0: gone, 1: surface, 2: n("BsdfTransparent").outputs[0]}).outputs[0]


def airy(n: Nodes, surface, haze, near=15.0, deep=85.0):
    """Air between the reader and what is far off."""
    away = n("CameraData").outputs["View Distance"]
    k = n.maths("SUBTRACT", 1.0, n.maths("EXPONENT", n.maths("DIVIDE", n.maths("MULTIPLY", n.maths("MAXIMUM", n.maths("SUBTRACT", away, near), 0.0), -1.0), deep)))
    k = n.maths("MULTIPLY", k, n("LightPath").outputs["Is Camera Ray"])
    return n("MixShader", {0: k, 1: surface, 2: n("Emission", {0: (*haze, 1), 1: 0.95}).outputs[0]}).outputs[0]


def heavens(hour: tuple, seed: int) -> None:
    high, low, haze, sunlight, _, _, _ = hour
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    tree.nodes.clear()
    n = Nodes(tree)
    d = n("TexCoord").outputs["Generated"]
    sep = n("SeparateXYZ", {0: d})
    up = sep.outputs[2]
    blue = n.ramp(up, (0.0, linear(low)), (0.55, linear(high)), (0.12, tuple((a + b) / 2 for a, b in zip(linear(low), linear(haze)))))
    # Clouds lie on a flat sheet overhead, so they draw together towards the horizon.
    lift = n.maths("ADD", n.maths("MAXIMUM", up, 0.0), 0.16)
    sheet = n("CombineXYZ", {0: n.maths("DIVIDE", sep.outputs[0], lift), 1: n.maths("DIVIDE", sep.outputs[1], lift), 2: float(seed % 97)}).outputs[0]
    puff = n("TexNoise", {"Vector": sheet, "Scale": 1.05, "Detail": 12.0, "Roughness": 0.56, "Distortion": 0.35}).outputs[0]
    lit = n("TexNoise", {"Vector": n("VectorMath", {0: sheet, 1: (0.10, -0.12, 0.0)}, operation="ADD").outputs[0], "Scale": 1.05, "Detail": 12.0, "Roughness": 0.56, "Distortion": 0.35}).outputs[0]
    cover = n.ramp(puff, (0.49, (0, 0, 0)), (0.66, (1, 1, 1)))
    cover = n.maths("MULTIPLY", cover, n.ramp(up, (0.01, (0, 0, 0)), (0.10, (0.92, 0.92, 0.92))))
    edge = n.maths("ADD", n.maths("MULTIPLY", n.maths("SUBTRACT", puff, lit), 5.0), 0.58, clamp=True)
    white = n.mix(edge, tuple(a * 0.45 + b * 0.4 for a, b in zip(linear(high), linear(haze))), tuple(min(1.0, c * 0.55 + 0.48) for c in linear(sunlight)))
    sky = n.mix(cover, blue, white)
    seen = n("Background", {0: sky, 1: 1.0}).outputs[0]
    fill = n("Background", {0: sky, 1: 0.95}).outputs[0]
    tree.links.new(n("MixShader", {0: n("LightPath").outputs["Is Camera Ray"], 1: fill, 2: seen}).outputs[0], n("OutputWorld").inputs[0])


def country(name: str, plan: dict, hour: tuple, seed: int) -> None:
    """Fields to the skyline, woods, and hills behind, so that no edge of the town shows."""
    n_side = 300
    reach = 62.0
    g = np.sign(np.linspace(-1, 1, n_side)) * np.abs(np.linspace(-1, 1, n_side)) ** 1.9 * reach
    snow = name in SNOW
    verts = []
    for y in g:
        for x in g:
            r = math.hypot(x, y)
            rim = max(0.0, min(1.0, (r - 6.1) / 3.0))
            roll = noise.fractal(Vector((x * 0.13 + seed % 50, y * 0.13, 0.0)), 1.0, 2.0, 5) * 0.55 * rim
            back = max(0.0, min(1.0, (y - 13.0) / 24.0)) + 0.55 * max(0.0, min(1.0, (abs(x) - 17.0) / 26.0)) * max(0.0, min(1.0, (y + 8.0) / 14.0))
            ridge = noise.ridged_multi_fractal(Vector((x * 0.045 + seed % 31, y * 0.045, 3.0)), 1.0, 2.1, 7, 1.0, 2.0)
            verts.append((x, y, roll + back * ridge * (5.2 if snow else 2.7)))
    faces = [(j * n_side + i, j * n_side + i + 1, (j + 1) * n_side + i + 1, (j + 1) * n_side + i) for j in range(n_side - 1) for i in range(n_side - 1)]
    mesh = bpy.data.meshes.new("country")
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mat = bpy.data.materials.new("country")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    n = Nodes(mat.node_tree)
    at = n("TexCoord").outputs["Object"]
    broad = n("TexNoise", {"Vector": at, "Scale": 0.55, "Detail": 8.0}).outputs[0]
    fine = n("TexNoise", {"Vector": at, "Scale": 14.0, "Detail": 8.0, "Roughness": 0.7}).outputs[0]
    plot = n("TexVoronoi", {"Vector": at, "Scale": 0.62, "Randomness": 0.7}).outputs["Color"]
    crop = n.ramp(n("SeparateColor", {0: plot}).outputs[0], (0.0, (0.12, 0.21, 0.04)), (0.75, (0.42, 0.36, 0.10)), (0.45, (0.23, 0.31, 0.06)))
    grass = n.mix(fine, n.mix(broad, (0.09, 0.16, 0.035), (0.30, 0.31, 0.09)), crop)
    sep = n("SeparateXYZ", {0: at})
    height = sep.outputs[2]
    # Trodden earth in the town and along the road out of its gate.
    earth = n.mix(fine, (0.30, 0.185, 0.095), (0.56, 0.39, 0.22))
    wander = n.maths("MULTIPLY", n.maths("SUBTRACT", broad, 0.5), 1.6)
    road = n.maths("SUBTRACT", n.maths("ABSOLUTE", n.maths("ADD", sep.outputs[0], n.maths("MULTIPLY", wander, 0.35))), 0.62)
    road = n.maths("MAXIMUM", road, sep.outputs[1])
    inside = n.maths("SUBTRACT", n("VectorMath", {0: at}, operation="LENGTH").outputs["Value"], 4.3)
    bare = n.maths("MINIMUM", road, inside)
    grass = n.mix(n.ramp(n.maths("ADD", n.maths("ADD", bare, wander), n.maths("MULTIPLY", fine, 0.5)), (0.12, (0, 0, 0)), (0.62, (1, 1, 1))), earth, grass)
    rock = n.mix(fine, (0.13, 0.12, 0.10), (0.36, 0.30, 0.23))
    colour = n.mix(n.ramp(n.maths("ADD", n.maths("MULTIPLY", height, 0.16), n.maths("MULTIPLY", broad, 0.2)), (0.24, (0, 0, 0)), (0.5, (1, 1, 1))), grass, rock)
    if snow:
        colour = n.mix(n.ramp(n.maths("ADD", n.maths("MULTIPLY", height, 0.13), n.maths("MULTIPLY", broad, 0.45)), (0.46, (0, 0, 0)), (0.62, (1, 1, 1))), colour, (0.86, 0.90, 0.97))
    bump = n("Bump", {"Strength": 0.7, "Distance": 0.08, "Height": fine}).outputs[0]
    body = n("BsdfPrincipled", {"Base Color": colour, "Roughness": 0.95, "Normal": bump}).outputs[0]
    mat.node_tree.links.new(airy(n, body, linear(hour[2]), deep=62.0), n("OutputMaterial").inputs[0])
    mesh.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("country", mesh))


def grove(town_ob, plan: dict, seed: int) -> None:
    """Woods round the walls: one tree and one palm of the town's own kind, planted many times over."""
    import random

    r = random.Random(seed)
    kinds = []
    for k in range(6):
        patch = Town(seed + k)
        patch.palm(0, 0, 1.0) if plan["trees"] == "palm" and k % 2 else patch.tree(0, 0, 1.0)
        v = np.concatenate(patch.v)
        mesh = bpy.data.meshes.new("tree")
        mesh.from_pydata(np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]).tolist(), [], patch.f)
        for mat in town_ob.data.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", patch.mat)
        mesh.attributes.new("tone", "INT", "FACE").data.foreach_set("value", patch.tone)
        leaf_places(mesh, patch.leaf)
        kinds.append(mesh)
    put = 0
    while put < 900:
        a, d = r.random() * math.tau, 5.9 + r.random() ** 1.7 * 26
        x, y = math.cos(a) * d, math.sin(a) * d
        if abs(x) < 0.75 + (0.5 if y < 0 else 0) and y < 0:
            continue
        # Nothing tall between the reader and the gate.
        if y < -5.4 and abs(x) < 2.4 + (-5.4 - y) * 0.5:
            continue
        if noise.noise(Vector((x * 0.22, y * 0.22, seed % 9))) < -0.08:
            continue
        ob = bpy.data.objects.new("tree", kinds[r.randrange(6)])
        ob.location = (x, y, -0.04 + noise.fractal(Vector((x * 0.13 + seed % 50, y * 0.13, 0.0)), 1.0, 2.0, 5) * 0.55 * max(0.0, min(1.0, (math.hypot(x, y) - 6.1) / 3.0)))
        ob.rotation_euler = (0, 0, r.random() * math.tau)
        ob.scale = [r.uniform(0.9, 1.75)] * 3
        bpy.context.scene.collection.objects.link(ob)
        put += 1


def leaf_places(mesh, leaf: dict[int, int] | None = None) -> None:
    """Unpacks where on its card each leaf corner is."""
    cut = np.zeros(len(mesh.vertices), np.int32)
    if leaf is None:
        mesh.attributes["leaf"].data.foreach_get("value", cut)
    else:
        cut[list(leaf)] = list(leaf.values())
    at = np.zeros((len(cut), 3), np.float32)
    at[:, 0] = (cut % 128 - 1) / 99.0
    at[:, 1] = (cut // 128 - 1) / 99.0
    mesh.attributes.new("leafat", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", at.ravel())


def shoot(path: Path, size: tuple[int, int], eye, top: float, half: float, at: tuple[float, float], samples: int) -> None:
    """Frames the capital so that its roof and its gate's foot fall at the same two heights (`at`, from the top) in every picture."""
    wide, high = size
    data = bpy.data.cameras.new("eye")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36
    eye = Vector(eye)
    cam = bpy.data.objects.new("eye", data)
    cam.location = eye
    cam.rotation_euler = (Vector((0.0, 0.0, top * 0.42)) - eye).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene
    sc.collection.objects.link(cam)
    sc.camera = cam
    turn = cam.rotation_euler.to_matrix().transposed()
    slope = lambda p: (lambda c: c[1] / -c[2])(turn @ (Vector(p) - eye))  # noqa: E731
    roof, foot = slope((0.0, 0.5, top)), slope((0.0, -3.4, 0.0))
    # As large as fits, both upward and across.
    zoom = min((at[1] - at[0]) * high / wide / (roof - foot), 0.5 * (eye - Vector((0.0, -2.0, 0.0))).length / half)
    data.lens = zoom * 36
    data.shift_y = zoom * roof - (0.5 - at[0]) * high / wide
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.cycles.samples = samples
    sc.render.image_settings.file_format = "WEBP" if path.suffix == ".webp" else "JPEG"
    sc.render.image_settings.quality = 82 if path.suffix == ".webp" else 90
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    fast = "--fast" in args
    out = Path(args[args.index("--out") + 1]) if "--out" in args else OUT
    tall_only = "--tall" in args
    names = [a for a in args if a in PLANS] or list(PLANS)
    for name in names:
        t = time.time()
        plan, hour = PLANS[name], HOURS[HOUR[name]]
        seed = zlib.crc32(name.encode()) % 100000
        town = Town(seed)
        raise_town(town, name, plan)
        keep = [k for k, m in enumerate(town.mat) if m != GROUND]
        town.f, town.mat, town.tone = ([row[k] for k in keep] for row in (town.f, town.mat, town.tone))
        ob = scene(plan, town)
        leaf_places(ob.data)
        dress(ob, plan, hour)
        heavens(hour, seed)
        country(name, plan, hour, seed)
        grove(ob, plan, seed)
        height, bearing = math.radians(hour[5]), math.radians(hour[6])
        towards = (-math.sin(bearing) * math.cos(height), math.cos(bearing) * math.cos(height), -math.sin(height))
        lamp("SUN", hour[4], linear(hour[3]), towards=towards, angle=0.018)

        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        sc.cycles.device = "GPU"
        sc.cycles.max_bounces = 6
        sc.cycles.transparent_max_bounces = 16
        sc.cycles.use_denoising = True
        sc.cycles.use_adaptive_sampling = True
        sc.view_settings.view_transform = "Khronos PBR Neutral"
        sc.view_settings.exposure = 0.12
        top = float(max(v[:, 1].max() for v in town.v))
        k = 0.5 if fast else 1.0
        samples = 32 if fast else 56
        # TALL in lib/empires.ts holds the same two heights: the phone home fits what is between them under the year.
        shoot(out / f"{name}-tall.webp", (int(1600 * k), int(2000 * k)), (1.9, -14.0, 3.2), top, 4.3, (0.34, 0.56), samples)
        if not tall_only:
            shoot(out / f"{name}.jpg", (int(1920 * k), int(1080 * k)), (4.2, -13.0, 2.9), top, 3.9, (0.19, 0.82), samples)
        print(f"PICTURE {name}: top {top:.2f}, {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
