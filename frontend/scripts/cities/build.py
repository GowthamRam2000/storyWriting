"""
Models every empire's capital, works out how daylight and lamplight fall on it, and writes public/models/cities/<id>.city.

    blender -b --python scripts/cities/build.py -- [empire-id ...] [--fast]

Each is a type of building its age and region is known for, not a survey of the real town.
"""

from __future__ import annotations

import gzip
import json
import math
import struct
import sys
import time
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from kit import *  # noqa: E402, F403
from places import raise_town  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PLANS = json.loads((ROOT / "components/world/cities.json").read_text())
OUT = ROOT / "public/models/cities"
SUN = np.array([-0.55, 0.62, 0.56]) / np.linalg.norm([-0.55, 0.62, 0.56])
SPAN = 8.0
"""Everything stands within this far of the middle; positions are stored as sixteen-bit shares of it."""


def linear(hexed: str) -> tuple[float, float, float]:
    c = [int(hexed[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def colours(plan: dict) -> dict[int, str]:
    """Only for the light that bounces between things; what the reader sees is coloured in city.ts."""
    return {
        STONE: plan["stone"], TRIM: plan["trim"], ROOF: plan["roof"], DARK: "#3A2420", GOLD: "#E0A030", WOOD: "#6B452E", TILE: "#B8623F",
        PLASTER: "#EBD9BC", LEAF: "#4F8B4E", TRUNK: "#8A6A48", CLOTH_A: "#C23B2E", CLOTH_B: "#E09A2B", CLOTH_C: "#2F6E8E", GLOW: "#5A3A24",
        SKIN: "#8A5A3C", ROCK: "#8E7C6C", GROUND: "#D9B98A", WATER: "#2B8FA6", JALI: plan["trim"], FRIEZE: plan["stone"], MARBLE: "#F4EDE0", PLASTER_B: "#D9A982",
    }  # fmt: skip


def scene(plan: dict, town: Town) -> bpy.types.Object:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    v = np.concatenate(town.v)
    mesh = bpy.data.meshes.new("town")
    mesh.from_pydata(np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]).tolist(), [], town.f)
    paint = colours(plan)
    for i in range(22):
        mat = bpy.data.materials.new(str(i))
        mat.use_nodes = True
        tree = mat.node_tree
        tree.nodes.clear()
        out = tree.nodes.new("ShaderNodeOutputMaterial")
        shade = tree.nodes.new("ShaderNodeBsdfDiffuse")
        shade.inputs[0].default_value = (*linear(paint[i]), 1)
        tree.links.new(shade.outputs[0], out.inputs[0])
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", town.mat)
    tone = mesh.attributes.new("tone", "INT", "FACE")
    tone.data.foreach_set("value", town.tone)
    own = mesh.attributes.new("own", "FLOAT_VECTOR", "POINT")
    given = np.zeros((len(v), 3), np.float32)
    for i, n in town.normal.items():
        given[i] = (n[0], -n[2], n[1])
    own.data.foreach_set("vector", given.ravel())
    leaf = mesh.attributes.new("leaf", "INT", "POINT")
    cut = np.zeros(len(v), np.int32)
    cut[list(town.leaf)] = list(town.leaf.values())
    leaf.data.foreach_set("value", cut)

    # Light is worked out at the corners, so a broad face needs corners in its middle too.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    broad = [f for f in bm.faces if max((e.calc_length() for e in f.edges), default=0) > 0.36]
    for axis in range(3):
        for at in np.arange(-6, 6, 0.2):
            no = [0.0, 0.0, 0.0]
            no[axis] = 1.0
            co = [0.0, 0.0, 0.0]
            co[axis] = float(at)
            broad = [f for f in broad if f.is_valid]
            near = [f for f in broad if min(x.co[axis] for x in f.verts) < at < max(x.co[axis] for x in f.verts)]
            if not near:
                continue
            geom = near + list({e for f in near for e in f.edges}) + list({x for f in near for x in f.verts})
            cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
            broad = list({*broad, *(g for g in cut["geom"] if isinstance(g, bmesh.types.BMFace))})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], ngon_method="EAR_CLIP")
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate()
    mesh.set_sharp_from_angle(angle=math.radians(34))
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    ob = bpy.data.objects.new("town", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def corner_normals(mesh) -> np.ndarray:
    n = np.zeros(len(mesh.loops) * 3, np.float32)
    mesh.corner_normals.foreach_get("vector", n)
    n = n.reshape(-1, 3)
    own = np.zeros(len(mesh.vertices) * 3, np.float32)
    mesh.attributes["own"].data.foreach_get("vector", own)
    own = own.reshape(-1, 3)
    at = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", at)
    has = np.linalg.norm(own[at], axis=1) > 0.1
    n[has] = own[at][has]
    return n / np.maximum(1e-6, np.linalg.norm(n, axis=1, keepdims=True))


def lamp(kind: str, power: float, colour, at=(0, 0, 0), towards=(0, 0, -1), **kw) -> bpy.types.Object:
    from mathutils import Vector

    data = bpy.data.lights.new(kind, kind)
    data.energy = power
    data.color = colour
    for k, val in kw.items():
        setattr(data, k, val)
    ob = bpy.data.objects.new(kind, data)
    ob.location = at
    ob.rotation_euler = Vector(towards).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake(ob, name: str, direct: bool, indirect: bool, samples: int) -> np.ndarray:
    mesh = ob.data
    layer = mesh.color_attributes.new(name, "FLOAT_COLOR", "CORNER")
    mesh.color_attributes.active_color = layer
    sc = bpy.context.scene
    sc.cycles.samples = samples
    kinds = {k for k, on in (("DIRECT", direct), ("INDIRECT", indirect)) if on}
    bpy.ops.object.bake(type="DIFFUSE", pass_filter=kinds, target="VERTEX_COLORS")
    out = np.zeros(len(mesh.loops) * 4, np.float32)
    mesh.color_attributes[name].data.foreach_get("color", out)
    return out.reshape(-1, 4)[:, :3]


def light(ob, town: Town, fast: bool) -> tuple[np.ndarray, np.ndarray]:
    """Skylight and bounce by day, without the sun itself; and every lamp by night."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 3
    sc.cycles.use_denoising = False
    sc.cycles.sample_clamp_indirect = 4
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    world = bpy.data.worlds.new("sky")
    sc.world = world
    world.use_nodes = True
    ground = world.node_tree.nodes["Background"]
    n = 24 if fast else 96

    ground.inputs[0].default_value = (0.62, 0.78, 1.0, 1)
    ground.inputs[1].default_value = 1.0
    sky = bake(ob, "sky", True, False, n)
    sun = lamp("SUN", 4.2, (1.0, 0.9, 0.74), towards=(-SUN[0], SUN[2], -SUN[1]), angle=0.02)
    bounce = bake(ob, "bounce", False, True, n)
    bpy.data.objects.remove(sun)

    ground.inputs[0].default_value = (0.2, 0.3, 0.75, 1)
    ground.inputs[1].default_value = 0.10
    for x, y, z in town.lamps:
        lamp("POINT", 0.24, (1.0, 0.52, 0.18), (x, -z, y), shadow_soft_size=0.02)
    for at, to, power in town.floods:
        d = np.array(to) - np.array(at)
        lamp("SPOT", power, (1.0, 0.6, 0.27), (at[0], -at[2], at[1]), (d[0], -d[2], d[1]), spot_size=1.7, spot_blend=1.0, shadow_soft_size=0.12)
    night = bake(ob, "night", True, True, n * 2)
    return sky + bounce, night


def tinted(c: np.ndarray) -> list[np.ndarray]:
    """Brightness in fine steps and its tint in coarse ones, as square roots of light up to 3."""
    r, g, b = np.sqrt(np.clip(c, 0, 3) / 3).T
    out = []
    for v, n in (((r + 2 * g + b) / 4, 63), (r - b, 60), (g - (r + b) / 2, 60)):
        out += steps(np.round(v * n), 1)
    return out


def steps_back(index: np.ndarray) -> list[np.ndarray]:
    """How far back each corner was first used, 0 for a new one."""
    high = np.maximum.accumulate(np.concatenate([[-1], index[:-1].astype(np.int64)])) + 1
    back = high - index
    return [((back >> (8 * i)) & 255).astype(np.uint8) for i in range(3)]


def steps(column: np.ndarray, width: int) -> list[np.ndarray]:
    """A column as the change from one row to the next, split into planes of bytes. It packs to about half the size."""
    c = column.astype(np.int64)
    d = np.diff(c, prepend=0) & ((1 << (8 * width)) - 1)
    return [((d >> (8 * i)) & 255).astype(np.uint8) for i in range(width)]


def healed(c: np.ndarray, index: np.ndarray) -> np.ndarray:
    """A corner buried in the next stone sees no light at all, and would drag a black stain across its face."""
    c = c.copy()
    tri = index.reshape(-1, 3).astype(np.int64)
    for _ in range(4):
        blind = c.sum(1) < 0.05
        if not blind.any():
            break
        total, seen = np.zeros_like(c), np.zeros(len(c))
        for a in range(3):
            for b in range(3):
                ok = ~blind[tri[:, b]]
                np.add.at(total, tri[ok, a], c[tri[ok, b]])
                np.add.at(seen, tri[ok, a], 1)
        fix = blind & (seen > 0)
        c[fix] = total[fix] / seen[fix][:, None] * 0.75
    # What is left of the sampling noise is evened out along each unbroken surface.
    total, seen = np.zeros_like(c), np.zeros(len(c))
    for a in range(3):
        for b in range(3):
            if a != b:
                np.add.at(total, tri[:, a], c[tri[:, b]])
                np.add.at(seen, tri[:, a], 1)
    return c * 0.5 + total / np.maximum(seen, 1)[:, None] * 0.5


def write(name: str, ob, town: Town, day: np.ndarray, night: np.ndarray) -> str:
    mesh = ob.data
    count = len(mesh.loops)
    at = np.zeros(count, np.int32)
    mesh.loops.foreach_get("vertex_index", at)
    v = np.zeros(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)[at][:, [0, 2, 1]] * [1, 1, -1]
    n = corner_normals(mesh)[:, [0, 2, 1]] * [1, 1, -1]
    mats = np.zeros(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("material_index", mats)
    tone = np.zeros(len(mesh.polygons), np.int32)
    mesh.attributes["tone"].data.foreach_get("value", tone)
    start = np.zeros(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("loop_start", start)
    total = np.zeros(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("loop_total", total)
    tri = np.nonzero(total == 3)[0]
    face = np.repeat(np.arange(len(total)), total)

    leaf = np.zeros(len(mesh.vertices), np.int32)
    mesh.attributes["leaf"].data.foreach_get("value", leaf)
    pos = (np.round(np.clip(v / SPAN, -1, 1) * 16383) * 2).astype(np.int16)
    nor = (np.round(n * 42) * 3).astype(np.int8)
    key = np.column_stack([pos.astype(np.int32), nor.astype(np.int32), mats[face], tone[face], leaf[at]])
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    back = back.ravel()
    k = len(first)
    share = np.bincount(back, minlength=k)[:, None]
    mean = [np.stack([np.bincount(back, c[:, i], k) for i in range(3)], 1) / share for c in (day, night)]
    index = back[(start[tri][:, None] + np.arange(3)).ravel()]
    # Numbered in the order they are drawn, which packs smaller and draws faster.
    seen, order = np.unique(index, return_index=True)
    rank = np.empty(k, np.int64)
    used = seen[np.argsort(order)]
    rank[used] = np.arange(len(used))
    index = rank[index].astype(np.uint32)
    first = first[used]
    lamps = np.array(town.lamps, np.float32).reshape(-1, 3)
    light_ = [healed(mean[i][used], index) for i in (0, 1)]
    parts = [
        *(c for i in range(3) for c in steps(pos[first][:, i], 2)),
        *steps(leaf[at][first], 2),
        *(c for i in range(3) for c in steps(nor[first][:, i], 1)),
        *tinted(light_[0]),
        *steps(mats[face][first], 1),
        *tinted(light_[1]),
        *steps(tone[face][first], 1),
        *steps_back(index),
        lamps.astype("<f4"),
    ]
    raw = struct.pack("<4sIII", b"CITY", len(first), len(index), len(lamps)) + b"".join(p.tobytes() for p in parts)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.city"
    path.write_bytes(gzip.compress(raw, 9, mtime=0))
    return f"{len(first)} corners, {len(index) // 3} faces, {path.stat().st_size / 1e6:.2f} MB"


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    fast = "--fast" in args
    for name in [a for a in args if not a.startswith("--")] or list(PLANS):
        t = time.time()
        plan = PLANS[name]
        town = Town(zlib.crc32(name.encode()) % 100000)
        raise_town(town, name, plan)
        ob = scene(plan, town)
        a = time.time()
        day, night = light(ob, town, fast)
        print(f"CITY {name}: {write(name, ob, town, day, night)}; built {a - t:.0f}s, lit {time.time() - a:.0f}s", flush=True)


if __name__ == "__main__":
    main()
