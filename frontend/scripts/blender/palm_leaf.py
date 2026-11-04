"""Procedural palm-leaf manuscript (olai chuvadi) for the site's brand imagery.

Usage:
    blender -b --factory-startup --python palm_leaf.py -- --mode hero --out hero.png
    blender -b --factory-startup --python palm_leaf.py -- --mode bundle --out bundle.png

Options (after `--`): --mode hero|bundle (or env PALM_MODE), --out PATH,
--width PX, --samples N, --seed N. Output is a transparent PNG.
"""

import argparse
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

LEAF_L = 0.40
LEAF_W = 0.040
LEAF_T = 0.0006
# Leaves are stacked a touch looser than their thickness so the gentle warp
# never pushes neighbours through each other.
LEAF_PITCH = 0.00078
HOLE_X = 0.10
HOLE_R = 0.0024
COVER_L = 0.412
COVER_W = 0.046
COVER_T = 0.008
CORD_R = 0.0011
N_LEAVES = 30
N_FAN = 8


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default=os.environ.get("PALM_MODE", "hero"), choices=["hero", "bundle"])
    p.add_argument("--out", default=None)
    p.add_argument("--width", type=int, default=None)
    p.add_argument("--samples", type=int, default=None)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--post-only", action="store_true", help="only re-run the alpha clean-up on --out")
    p.add_argument("--az", type=float, default=None)
    p.add_argument("--el", type=float, default=None)
    return p.parse_args(argv)


# ---------------------------------------------------------------- node helpers

class NodeBuilder:
    def __init__(self, mat):
        self.tree = mat.node_tree
        self.nodes = self.tree.nodes
        self.links = self.tree.links

    def node(self, kind, **props):
        n = self.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._feed(n.inputs[0], a)
        if b is not None:
            self._feed(n.inputs[1], b)
        return n.outputs[0]

    def maprange(self, v, f0, f1, t0=0.0, t1=1.0):
        n = self.node("ShaderNodeMapRange", clamp=True)
        self._feed(n.inputs["Value"], v)
        n.inputs["From Min"].default_value = f0
        n.inputs["From Max"].default_value = f1
        n.inputs["To Min"].default_value = t0
        n.inputs["To Max"].default_value = t1
        return n.outputs[0]

    def mix_rgb(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_result=True)
        self._feed(_socket(n.inputs, "Factor_Float"), fac)
        self._feed(_socket(n.inputs, "A_Color"), a)
        self._feed(_socket(n.inputs, "B_Color"), b)
        return _socket(n.outputs, "Result_Color")

    def _feed(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v

    def noise(self, vec, scale, detail=6.0, rough=0.6, dims="3D"):
        n = self.node("ShaderNodeTexNoise", noise_dimensions=dims)
        self.link(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        return n

    def mapping(self, vec, scale=(1, 1, 1), loc=(0, 0, 0)):
        n = self.node("ShaderNodeMapping")
        self.link(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Location"].default_value = loc
        return n.outputs[0]


def _socket(coll, identifier):
    for s in coll:
        if s.identifier == identifier:
            return s
    raise KeyError(identifier)


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ------------------------------------------------------------- writing texture

def make_writing_image(name, seed, w_px=6400, h_px=640):
    """Abstract incised marks: rows of small loops, hooks, ticks and dots.

    Deliberately not any real script. Margins are left around the cord holes
    and at the ends, as scribes did, so the texture lines up with the holes.
    """
    rng = np.random.default_rng(seed)
    px_per_m = w_px / LEAF_L
    acc = np.zeros((h_px, w_px), dtype=np.float32)
    pts = []

    def stroke(cx, cy, kind, s):
        t = np.linspace(0, 1, 40)
        if kind == "loop":
            a0 = rng.uniform(0, 2 * np.pi)
            ang = a0 + t * 2 * np.pi * rng.uniform(0.8, 1.05)
            r = s * rng.uniform(0.28, 0.42)
            xs, ys = cx + r * np.cos(ang), cy + r * np.sin(ang) * rng.uniform(0.8, 1.1)
        elif kind == "arc":
            a0 = rng.uniform(0, 2 * np.pi)
            ang = a0 + t * np.pi * rng.uniform(0.7, 1.3)
            r = s * rng.uniform(0.3, 0.5)
            xs, ys = cx + r * np.cos(ang), cy + r * np.sin(ang)
        elif kind == "hook":
            xs = cx + (t - 0.5) * s * 0.15
            ys = cy + (t - 0.5) * s * 0.9
            curl = t > 0.7
            xs = np.where(curl, xs + np.sin((t - 0.7) * 10) * s * 0.18, xs)
            ys = np.where(curl, ys - (t - 0.7) * s * 0.6, ys)
        elif kind == "dash":
            xs = cx + (t - 0.5) * s * rng.uniform(0.5, 1.0)
            ys = cy + (t - 0.5) * s * rng.uniform(-0.1, 0.1)
        else:
            xs, ys = np.full(6, cx), np.full(6, cy)
        pts.append(np.stack([xs, ys], 1))

    n_rows = 6
    row_span = 0.028
    row_h = row_span / n_rows
    holes = [LEAF_L / 2 - HOLE_X, LEAF_L / 2 + HOLE_X]
    for r in range(n_rows):
        y_m = -row_span / 2 + (r + 0.5) * row_h
        x = rng.uniform(0.020, 0.028)
        x_end = LEAF_L - rng.uniform(0.02, 0.06)
        if rng.random() < 0.25:
            x_end = rng.uniform(0.18, 0.34)
        while x < x_end:
            if any(abs(x - hx) < 0.011 for hx in holes):
                x += 0.004
                continue
            size = row_h * rng.uniform(0.55, 0.75)
            kinds = rng.choice(["loop", "arc", "hook", "dash", "dot"], size=rng.integers(1, 4),
                               p=[0.32, 0.3, 0.14, 0.14, 0.1])
            for k in kinds:
                stroke(x + rng.uniform(-0.2, 0.2) * size, y_m + rng.uniform(-0.15, 0.15) * size, k, size)
            x += size * rng.uniform(0.9, 1.3)
            if rng.random() < 0.12:
                x += size * rng.uniform(0.8, 1.6)

    allp = np.concatenate(pts)
    px = ((allp[:, 0]) * px_per_m).astype(np.int32)
    py = ((allp[:, 1] + LEAF_W / 2) * px_per_m).astype(np.int32)
    rad = 4
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            wgt = math.exp(-(dx * dx + dy * dy) / 5.0)
            xx = np.clip(px + dx, 0, w_px - 1)
            yy = np.clip(py + dy, 0, h_px - 1)
            np.add.at(acc, (yy, xx), wgt)
    ink = 1.0 - np.exp(-acc * 0.9)
    img = bpy.data.images.new(name, w_px, h_px, alpha=False, float_buffer=True)
    # Must precede the pixel write: changing colourspace regenerates a
    # generated image and silently discards its pixels.
    img.colorspace_settings.name = "Non-Color"
    rgba = np.zeros((h_px, w_px, 4), dtype=np.float32)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = ink
    rgba[..., 3] = 1.0
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    return img


# ------------------------------------------------------------------- materials

def leaf_material(name, writing_img=None):
    mat = bpy.data.materials.new(name)
    nb = NodeBuilder(mat)
    nodes = nb.nodes
    bsdf = nodes["Principled BSDF"]
    out = nodes["Material Output"]
    tc = nb.node("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    sep = nb.node("ShaderNodeSeparateXYZ")
    nb.link(obj, sep.inputs[0])
    x, y = sep.outputs[0], sep.outputs[1]
    info = nb.node("ShaderNodeObjectInfo")
    rnd = info.outputs["Random"]

    # Fibres: noise squashed along the leaf length gives long parallel streaks.
    seeded = nb.node("ShaderNodeVectorMath", operation="ADD")
    nb.link(obj, seeded.inputs[0])
    comb = nb.node("ShaderNodeCombineXYZ")
    nb.link(nb.math("MULTIPLY", rnd, 50.0), comb.inputs[0])
    nb.link(nb.math("MULTIPLY", rnd, 17.0), comb.inputs[2])
    nb.link(comb.outputs[0], seeded.inputs[1])
    sv = seeded.outputs[0]
    fib_coarse = nb.noise(nb.mapping(sv, (6, 260, 6)), 1.0, 4, 0.5).outputs["Fac"]
    fib_fine = nb.noise(nb.mapping(sv, (25, 2600, 25)), 1.0, 3, 0.6).outputs["Fac"]
    blotch = nb.noise(nb.mapping(sv, (14, 40, 14)), 1.0, 5, 0.55).outputs["Fac"]

    ramp = nb.node("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = hex_rgba("#B49A64")
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = hex_rgba("#DCCB9C")
    fib_mix = nb.math("ADD", nb.math("MULTIPLY", fib_coarse, 0.6), nb.math("MULTIPLY", fib_fine, 0.4))
    nb.link(fib_mix, ramp.inputs[0])
    base = ramp.outputs[0]

    hsv = nb.node("ShaderNodeHueSaturation")
    nb.link(base, hsv.inputs["Color"])
    nb.link(nb.math("ADD", nb.math("MULTIPLY", rnd, 0.03), 0.485), hsv.inputs["Hue"])
    nb.link(nb.math("ADD", nb.math("MULTIPLY", rnd, 0.16), 0.84), hsv.inputs["Value"])
    nb.link(nb.math("ADD", nb.math("MULTIPLY", rnd, 0.3), 0.9), hsv.inputs["Saturation"])
    col = hsv.outputs[0]
    col = nb.mix_rgb(nb.math("MULTIPLY", nb.maprange(blotch, 0.45, 0.75), 0.35), col, hex_rgba("#A88A55"))

    # Browned margins: attributes written per vertex (|across|, |along|).
    a_across = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="across").outputs["Fac"]
    a_along = nb.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="along").outputs["Fac"]
    jitter = nb.math("MULTIPLY", nb.math("SUBTRACT", blotch, 0.5), 0.25)
    e_side = nb.maprange(nb.math("ADD", a_across, jitter), 0.6, 1.0)
    e_end = nb.maprange(nb.math("ADD", a_along, jitter), 0.86, 1.0)
    edge = nb.math("MAXIMUM", nb.math("POWER", e_side, 1.6), e_end)
    col = nb.mix_rgb(nb.math("MULTIPLY", edge, 0.9), col, hex_rgba("#7E5C30"))
    col = nb.mix_rgb(nb.math("MULTIPLY", nb.maprange(edge, 0.8, 1.0), 0.7), col, hex_rgba("#4A321A"))

    # Hole: transparent core with a dark crushed rim.
    def hole_dist(cx):
        v = nb.node("ShaderNodeCombineXYZ")
        nb.link(nb.math("SUBTRACT", x, cx), v.inputs[0])
        nb.link(y, v.inputs[1])
        ln = nb.node("ShaderNodeVectorMath", operation="LENGTH")
        nb.link(v.outputs[0], ln.inputs[0])
        return ln.outputs["Value"]

    hd = nb.math("MINIMUM", hole_dist(-HOLE_X), hole_dist(HOLE_X))
    hole_alpha = nb.math("GREATER_THAN", hd, HOLE_R)
    rim = nb.maprange(hd, HOLE_R + 0.0015, HOLE_R, 0.0, 1.0)
    col = nb.mix_rgb(nb.math("MULTIPLY", rim, 0.75), col, hex_rgba("#4A321A"))

    bump_h = nb.math("ADD", nb.math("MULTIPLY", fib_coarse, 0.5), nb.math("MULTIPLY", fib_fine, 0.5))
    if writing_img is not None:
        u = nb.math("DIVIDE", nb.math("ADD", x, LEAF_L / 2), LEAF_L)
        v = nb.math("DIVIDE", nb.math("ADD", y, LEAF_W / 2), LEAF_W)
        uv = nb.node("ShaderNodeCombineXYZ")
        nb.link(u, uv.inputs[0])
        nb.link(v, uv.inputs[1])
        tex = nb.node("ShaderNodeTexImage", image=writing_img, extension="CLIP", interpolation="Cubic")
        nb.link(uv.outputs[0], tex.inputs["Vector"])
        ink = tex.outputs["Color"]
        ink_f = nb.node("ShaderNodeRGBToBW")
        nb.link(ink, ink_f.inputs[0])
        inkv = ink_f.outputs[0]
        # Soot settles unevenly into the incisions; let some strokes fade.
        fill = nb.maprange(nb.noise(nb.mapping(sv, (60, 60, 60)), 1.0, 2, 0.5).outputs["Fac"], 0.3, 0.6, 0.55, 1.0)
        inkm = nb.math("MULTIPLY", inkv, fill)
        col = nb.mix_rgb(nb.math("MULTIPLY", inkm, 0.75), col, hex_rgba("#2A1E14"))
        bump_h = nb.math("SUBTRACT", bump_h, nb.math("MULTIPLY", inkv, 1.4))

    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.00012
    nb.link(bump_h, bump.inputs["Height"])

    nb.link(col, bsdf.inputs["Base Color"])
    nb.link(nb.maprange(fib_fine, 0.0, 1.0, 0.55, 0.68), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    bsdf.inputs["Sheen Weight"].default_value = 0.15
    bsdf.inputs["Sheen Roughness"].default_value = 0.5
    bsdf.inputs["Subsurface Weight"].default_value = 0.06
    bsdf.inputs["Subsurface Radius"].default_value = (0.6, 0.45, 0.25)
    bsdf.inputs["Subsurface Scale"].default_value = 0.0008
    nb.link(bump.outputs[0], bsdf.inputs["Normal"])

    transp = nb.node("ShaderNodeBsdfTransparent")
    mixs = nb.node("ShaderNodeMixShader")
    nb.link(hole_alpha, mixs.inputs[0])
    nb.link(transp.outputs[0], mixs.inputs[1])
    nb.link(bsdf.outputs[0], mixs.inputs[2])
    nb.link(mixs.outputs[0], out.inputs["Surface"])
    return mat


def wood_material():
    mat = bpy.data.materials.new("cover_wood")
    nb = NodeBuilder(mat)
    bsdf = nb.nodes["Principled BSDF"]
    tc = nb.node("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    warp = nb.noise(nb.mapping(obj, (8, 30, 30)), 1.0, 4, 0.5)
    # Long streaky noise rather than a wave texture, which reads as pinstripes.
    streak = nb.noise(nb.mapping(obj, (2.5, 160, 160)), 1.0, 8, 0.62).outputs["Fac"]
    fine = nb.noise(nb.mapping(obj, (30, 900, 900)), 1.0, 4, 0.6).outputs["Fac"]
    grain = nb.math("ADD", nb.math("MULTIPLY", streak, 0.65), nb.math("MULTIPLY", fine, 0.35))
    grain = nb.math("ADD", grain, nb.math("MULTIPLY", nb.math("SUBTRACT", warp.outputs["Fac"], 0.5), 0.3))
    ramp = nb.node("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = hex_rgba("#26140B")
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = hex_rgba("#4E2D19")
    nb.link(grain, ramp.inputs[0])
    wood = ramp.outputs[0]

    # Painted edges: lacquer-ochre sides with a turmeric band at mid-thickness.
    sepn = nb.node("ShaderNodeSeparateXYZ")
    nb.link(tc.outputs["Normal"], sepn.inputs[0])
    side = nb.maprange(nb.math("ABSOLUTE", sepn.outputs[2]), 0.6, 0.35)
    sepo = nb.node("ShaderNodeSeparateXYZ")
    nb.link(obj, sepo.inputs[0])
    band = nb.maprange(nb.math("ABSOLUTE", sepo.outputs[2]), 0.0011, 0.0006)
    wear = nb.maprange(nb.noise(nb.mapping(obj, (40, 200, 200)), 1.0, 6, 0.6).outputs["Fac"], 0.62, 0.72)
    paint = nb.mix_rgb(band, hex_rgba("#A8322A"), hex_rgba("#E09A1E"))
    paint_mask = nb.math("MULTIPLY", side, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", wear, 0.8)))
    col = nb.mix_rgb(paint_mask, wood, paint)
    nb.link(col, bsdf.inputs["Base Color"])
    rough = nb.node("ShaderNodeMix", data_type="FLOAT")
    nb.link(paint_mask, rough.inputs[0])
    _socket(rough.inputs, "A_Float").default_value = 0.7
    _socket(rough.inputs, "B_Float").default_value = 0.6
    nb.link(_socket(rough.outputs, "Result_Float"), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.0002
    nb.link(grain, bump.inputs["Height"])
    nb.link(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def cord_material():
    mat = bpy.data.materials.new("cord")
    nb = NodeBuilder(mat)
    bsdf = nb.nodes["Principled BSDF"]
    tc = nb.node("ShaderNodeTexCoord")
    n = nb.noise(nb.mapping(tc.outputs["Object"], (1, 1, 1)), 2500.0, 6, 0.7).outputs["Fac"]
    col = nb.mix_rgb(nb.maprange(n, 0.35, 0.7), hex_rgba("#5E2618"), hex_rgba("#9A4630"))
    nb.link(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Sheen Weight"].default_value = 0.6
    bsdf.inputs["Sheen Tint"].default_value = hex_rgba("#E8C8A8")
    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.0002
    nb.link(n, bump.inputs["Height"])
    nb.link(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


# -------------------------------------------------------------------- geometry

def leaf_mesh(name, rng, lift=0.0, pivot_x=-HOLE_X):
    nu, nv = 200, 10
    L = LEAF_L * (1 + rng.uniform(-0.012, 0.012))
    W = LEAF_W * (1 + rng.uniform(-0.07, 0.05))
    k1, k2 = rng.uniform(0.6, 1.4), rng.uniform(1.5, 3.0)
    ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    amp = rng.uniform(0.00015, 0.0003)
    cup = rng.uniform(0.0001, 0.00028)
    twist = rng.uniform(-0.00025, 0.00025)
    wob = [rng.uniform(-0.03, 0.03) for _ in range(4)]
    taper = rng.uniform(0.01, 0.04)
    verts, across, along = [], [], []
    for i in range(nu + 1):
        u = -1 + 2 * i / nu
        x = u * L / 2
        w = W * (1 - taper * abs(u)) * (1 + sum(wob[j] * math.sin((j + 1) * 2.1 * u + j) for j in range(4)) / 2)
        e = 0.95
        if abs(u) > e:
            q = (abs(u) - e) / (1 - e)
            w *= max(0.5, math.sqrt(max(0.0, 1 - q * q)))
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            y = v * w / 2
            z = amp * math.sin(k1 * math.pi * u + ph1) + 0.4 * amp * math.sin(k2 * math.pi * u + ph2)
            z += cup * v * v + twist * u * v
            if lift and x > pivot_x:
                z += lift * ((x - pivot_x) / (L / 2 - pivot_x)) ** 2
            verts.append((x, y, z))
            across.append(abs(v))
            along.append(abs(u))
    faces = []
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + nv + 1, a + nv + 2, a + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.attributes.new("across", "FLOAT", "POINT").data.foreach_set("value", across)
    me.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", along)
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = LEAF_T
    sol.offset = 0.0
    return ob


def cover(name, mat):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (COVER_L, COVER_W, COVER_T)
    bpy.ops.object.transform_apply(scale=True)
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width = 0.0012
    bev.segments = 3
    for hx in (-HOLE_X, HOLE_X):
        bpy.ops.mesh.primitive_cylinder_add(radius=HOLE_R * 1.1, depth=0.03, location=(hx, 0, 0), vertices=24)
        cyl = bpy.context.active_object
        cyl.hide_render = True
        cyl.hide_viewport = True
        b = ob.modifiers.new("hole", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.object = cyl
        b.solver = "EXACT"
        cyl.parent = ob
    ob.data.materials.append(mat)
    ob.data.shade_smooth()
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def catmull(points, step=0.0004):
    pts = [Vector(p) for p in points]
    pts = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-2])
    return out


def cord(name, path, mat, pitch=0.0042):
    """Two-ply twisted cord: two strands helically wound round the centre path."""
    pts = path
    tangents = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    frames = []
    for i, t in enumerate(tangents):
        if i:
            nrm = (nrm - t * nrm.dot(t)).normalized()
        frames.append((nrm.copy(), t.cross(nrm)))
    s_acc, s = [0.0], 0.0
    for i in range(1, len(pts)):
        s += (pts[i] - pts[i - 1]).length
        s_acc.append(s)
    strand_r = CORD_R * 0.55
    for strand in range(2):
        cu = bpy.data.curves.new(f"{name}_{strand}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = CORD_R * 0.62
        cu.bevel_resolution = 3
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            a = s_acc[i] / pitch * 2 * math.pi + strand * math.pi
            n, b = frames[i]
            q = p + (n * math.cos(a) + b * math.sin(a)) * strand_r
            sp.points[i].co = (q.x, q.y, q.z, 1)
        ob = bpy.data.objects.new(f"{name}_{strand}", cu)
        ob.data.materials.append(mat)
        bpy.context.collection.objects.link(ob)
    return pts


def knot(loc, mat, r=0.0024):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=loc)
    ob = bpy.context.active_object
    ob.scale = (1.15, 0.9, 0.8)
    disp_tex = bpy.data.textures.new("knot_tex", "CLOUDS")
    disp_tex.noise_scale = 0.0012
    d = ob.modifiers.new("disp", "DISPLACE")
    d.texture = disp_tex
    d.strength = r * 0.35
    ob.data.materials.append(mat)
    ob.data.shade_smooth()
    return ob


# ---------------------------------------------------------------------- scenes

def build_leaves(rng, mats_plain, mats_written, z0, fan):
    """Stack leaves from z0 upward. With fan=True the top N_FAN splay round the
    left cord hole so their incised faces turn toward the camera."""
    top_z = z0
    n_stack = N_LEAVES - (N_FAN if fan else 0)
    for i in range(n_stack):
        ob = leaf_mesh(f"leaf_{i:02d}", rng)
        z = z0 + LEAF_PITCH * (i + 0.5)
        ang = math.radians(rng.uniform(-0.35, 0.35))
        ob.matrix_world = Matrix.Translation((rng.uniform(-0.0008, 0.0008), rng.uniform(-0.0006, 0.0006), z)) \
            @ Matrix.Rotation(ang, 4, "Z")
        top = i == n_stack - 1
        ob.data.materials.append(mats_written[i % len(mats_written)] if top else rng.choice(mats_plain))
        top_z = z
    if not fan:
        return top_z + LEAF_PITCH / 2
    pivot = Vector((-HOLE_X, 0, 0))
    for k in range(N_FAN):
        lift = 0.0
        if k in (N_FAN - 3, N_FAN - 1):
            lift = rng.uniform(0.002, 0.004)
        ob = leaf_mesh(f"fan_{k:02d}", rng, lift=lift)
        ang = -math.radians(2.3 * (k + 1) + rng.uniform(-0.5, 0.5))
        z = top_z + LEAF_PITCH * (k + 1)
        ob.matrix_world = Matrix.Translation((pivot.x, pivot.y, z)) @ Matrix.Rotation(ang, 4, "Z") \
            @ Matrix.Rotation(math.radians(rng.uniform(-0.6, 0.6)), 4, "X") @ Matrix.Translation(-pivot)
        ob.data.materials.append(mats_written[k % len(mats_written)])
        top_z = z
    return top_z + LEAF_PITCH / 2


def scene_hero(rng, mats):
    plain, written, wood, cordm = mats
    zb = 0.0
    bot = cover("cover_bottom", wood)
    bot.location = (0, 0, zb + COVER_T / 2)
    zt = build_leaves(rng, plain, written, zb + COVER_T, fan=True)
    top = cover("cover_top", wood)
    top.location = (0.055, 0.082, zb + COVER_T / 2)
    top.rotation_euler = (0, 0, math.radians(-7))
    zr = zb + CORD_R
    ctrl = [
        (-HOLE_X, 0, zb + 0.002), (-HOLE_X, 0, zt + 0.0025),
        (-HOLE_X - 0.003, -0.006, zt + 0.0075), (-HOLE_X - 0.011, -0.019, zt + 0.006),
        (-HOLE_X - 0.02, -0.032, zt - 0.004), (-HOLE_X - 0.026, -0.043, zb + 0.009),
        (-HOLE_X - 0.028, -0.054, zr), (-HOLE_X - 0.012, -0.072, zr), (-HOLE_X + 0.03, -0.083, zr),
        (-HOLE_X + 0.07, -0.074, zr), (-HOLE_X + 0.1, -0.087, zr),
    ]
    path = catmull(ctrl)
    cord("cord", path, cordm)
    knot(path[-1] + Vector((0, 0, 0.0012)), cordm)
    return zt


def scene_bundle(rng, mats):
    global COVER_W
    # Closed, the stack edge is the only leaf on show; narrower boards stop
    # their overhang from hiding it in shadow.
    COVER_W = 0.0415
    plain, written, wood, cordm = mats
    zb = 0.0
    bot = cover("cover_bottom", wood)
    bot.location = (0, 0, zb + COVER_T / 2)
    zt = build_leaves(rng, plain, written, zb + COVER_T, fan=False)
    top = cover("cover_top", wood)
    top.location = (0, 0, zt + COVER_T / 2)
    ztop = zt + COVER_T
    hw = COVER_W / 2 + CORD_R * 0.8
    zc = (zb + ztop) / 2
    hh = (ztop - zb) / 2 + CORD_R * 0.8

    def rrect(theta):
        # Rounded-rectangle loop round the bundle cross-section, theta 0..2pi.
        c, s = math.cos(theta), math.sin(theta)
        k = 8
        yy = math.copysign(abs(c) ** (2 / k), c) * hw
        zz = math.copysign(abs(s) ** (2 / k), s) * hh
        return yy, zz

    ctrl = [(-HOLE_X, 0, ztop - 0.002), (-HOLE_X, 0, ztop + CORD_R * 1.5), (-HOLE_X + 0.03, -0.004, ztop + CORD_R),
            (-0.026, -0.001, ztop + CORD_R)]
    turns, x0, adv = 4, -0.018, 0.0034
    pts = [Vector(p) for p in catmull(ctrl)]
    steps = 160
    for i in range(turns * steps + 1):
        th = math.pi / 2 + 2 * math.pi * i / steps
        yy, zz = rrect(th)
        x = x0 + adv * i / steps
        pts.append(Vector((x, -yy, zc + zz)))
    end = pts[-1]
    tail = [end, end + Vector((0.006, -0.008, -0.004)), Vector((end.x + 0.012, -hw - 0.006, zb + 0.008)),
            Vector((end.x + 0.02, -hw - 0.016, zb + CORD_R)), Vector((end.x + 0.045, -hw - 0.04, zb + CORD_R)),
            Vector((end.x + 0.075, -hw - 0.05, zb + CORD_R))]
    pts += catmull(tail)[1:]
    cord("cord", pts, cordm)
    knot(pts[-1] + Vector((0, 0, 0.0012)), cordm)
    return ztop


# ------------------------------------------------------------- light / camera

def setup_render(mode, width, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == "METAL"]
        for d in prefs.devices:
            d.use = d.type == "METAL"
        cy.device = "GPU" if gpus else "CPU"
    except Exception:
        cy.device = "CPU"
    cy.samples = samples
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 8
    cy.transparent_max_bounces = 32
    sc.render.film_transparent = True
    sc.render.resolution_x = width
    sc.render.resolution_y = int(round(width * 2 / 3))
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("w")
    sc.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#1C2557")
    bg.inputs["Strength"].default_value = 0.12


def add_light(name, kind, loc, target, color, energy, size):
    ld = bpy.data.lights.new(name, kind)
    ld.color = color
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "DISK"
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def setup_lights(center, az_deg, fill=2.0):
    # Offsets are authored for a camera on -Y and rotated with it, so "upper
    # left" stays upper left on screen whatever azimuth is used.
    c = Vector(center)
    rot = Matrix.Rotation(math.radians(az_deg), 3, "Z")
    # The rim sits only a few degrees above the table: any higher and its
    # mirror reflection off the flat leaves lands in the lens as white glare.
    add_light("key", "AREA", c + rot @ Vector((-0.45, -0.25, 0.55)), c, (1.0, 0.76, 0.52), 8.5, 0.6)
    add_light("fill", "AREA", c + rot @ Vector((0.5, -0.6, 0.25)), c, (0.95, 0.93, 1.0), fill, 0.8)
    add_light("rim", "AREA", c + rot @ Vector((0.35, 0.6, 0.06)), c, (0.62, 0.74, 1.0), 7.0, 0.3)


def shadow_catcher():
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = "shadow_catcher"
    ob.is_shadow_catcher = True
    return ob


def frame_camera(center, az_deg, el_deg, lens, fill):
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = lens
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    az, el = math.radians(az_deg), math.radians(el_deg)
    direction = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    c = Vector(center)
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in sc.objects:
        if ob.type not in {"MESH", "CURVE"} or ob.hide_render or ob.name == "shadow_catcher":
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ob.matrix_world
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)[::7]
        pts += [mw @ Vector(p) for p in co]
        ev.to_mesh_clear()
    dist = 1.0
    for _ in range(6):
        cam.location = c + direction * dist
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        dg.update()
        bpy.context.view_layer.update()
        ndc = [world_to_camera_view(sc, cam, p) for p in pts]
        xs = [n.x for n in ndc]
        ys = [n.y for n in ndc]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cam_d.shift_x += ((x0 + x1) / 2 - 0.5)
        cam_d.shift_y += ((y0 + y1) / 2 - 0.5) * 2 / 3
        extent = max(x1 - x0, (y1 - y0))
        dist *= extent / fill
    return cam


# ------------------------------------------------------------------ alpha post

def _box_blur(a, r):
    for axis in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if ax == axis else (0, 0) for ax in range(2)], mode="edge"), axis=axis)
            a = (np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis)
                 - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)) / (2 * r + 1)
    return a


def _upsample(a, h, w):
    ys = np.linspace(0, a.shape[0] - 1, h)
    xs = np.linspace(0, a.shape[1] - 1, w)
    a = np.array([np.interp(xs, np.arange(a.shape[1]), row) for row in a])
    return np.array([np.interp(ys, np.arange(a.shape[0]), col) for col in a.T]).T


def clean_shadow_alpha(path):
    """The shadow catcher also records faint world occlusion across the whole
    frame, which shows as a hard-edged grey rectangle on a coloured page. Keep
    the object opaque, keep shadow only near it, and fade it to zero well
    inside the frame edge."""
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    a = px[..., 3]
    obj = (a > 0.8).astype(np.float32)
    k = 4
    small = obj[: h - h % k, : w - w % k].reshape(h // k, k, w // k, k).mean(axis=(1, 3))
    near = np.clip(_box_blur(small, max(4, w // (k * 16))) * 2.5, 0, 1) ** 1.5
    near = _upsample(near, h, w)
    yy, xx = np.mgrid[0:h, 0:w]
    m = w * 0.03
    border = np.clip(np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]) / m, 0, 1)
    shadow = np.clip((a - 0.02) / 0.98, 0, 1) * near * border * 0.6
    px[..., 3] = np.where(obj > 0, a, np.maximum(np.minimum(a, 0.8) * (a > 0.5), shadow))
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


# ------------------------------------------------------------------------ main

def main():
    args = parse_args()
    if args.post_only:
        clean_shadow_alpha(args.out)
        return
    rng = random.Random(args.seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hero = args.mode == "hero"
    width = args.width or (2400 if hero else 1350)
    samples = args.samples or (192 if hero else 160)
    setup_render(args.mode, width, samples)

    imgs = [make_writing_image(f"writing_{i}", args.seed * 10 + i) for i in range(4)]
    plain = [leaf_material(f"leaf_plain_{i}") for i in range(2)]
    written = [leaf_material(f"leaf_written_{i}", imgs[i]) for i in range(4)]
    mats = (plain, written, wood_material(), cord_material())

    if hero:
        zt = scene_hero(rng, mats)
        center = (0.02, -0.01, zt * 0.5)
        az = -50 if args.az is None else args.az
        setup_lights(center, az)
        shadow_catcher()
        frame_camera(center, az_deg=az, el_deg=35 if args.el is None else args.el, lens=75, fill=0.88)
    else:
        zt = scene_bundle(rng, mats)
        center = (0.0, 0.0, zt * 0.5)
        az = -40 if args.az is None else args.az
        setup_lights(center, az, fill=4.5)
        shadow_catcher()
        frame_camera(center, az_deg=az, el_deg=27 if args.el is None else args.el, lens=75, fill=0.86)

    out = args.out or os.path.join(os.getcwd(), f"palm-leaf-{args.mode}.png")
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    clean_shadow_alpha(out)
    print(f"WROTE {out}")


if __name__ == "__main__":
    main()
