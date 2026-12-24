"""Parts the towns are made of. y is up, z comes towards the viewer, and y=0 is the ground."""

from __future__ import annotations

import math
import random

import numpy as np

# What a face is made of. The page's shader gives each its colour and grain.
STONE, TRIM, ROOF, DARK, GOLD, WOOD, TILE, PLASTER, LEAF, TRUNK, CLOTH_A, CLOTH_B, CLOTH_C, GLOW, SKIN, ROCK, GROUND, WATER, JALI, FRIEZE, MARBLE, PLASTER_B = range(22)

TAU = math.tau
Point = tuple[float, float]


def rot(v: np.ndarray, turn: float) -> np.ndarray:
    c, s = math.cos(turn), math.sin(turn)
    out = v.copy()
    out[:, 0] = v[:, 0] * c + v[:, 2] * s
    out[:, 2] = -v[:, 0] * s + v[:, 2] * c
    return out


def arch_line(arch: str, n: int = 12) -> list[Point]:
    """The way in, from the left foot over to the right, 0 to 1 across and up. Kept the same as archLine in city.ts."""
    if arch == "post":
        return [(0, 0), (0, 1), (1, 1), (1, 0)]
    if arch == "horseshoe":
        left = [(0.07, 0.0), (0.07, 0.52)]
        for i in range(n + 1):
            a = math.pi * 1.16 - (i / n) * math.pi * 0.66
            left.append((0.5 + math.cos(a) * 0.5, 0.67 + math.sin(a) * 0.33))
    else:
        left = [(0.0, 0.0), (0.0, 0.55)]
        for i in range(1, n + 1):
            t = i / n
            a = t * math.pi / 2
            dip = 1 - 0.09 * (1 - abs(math.sin(t * math.pi * 4))) if arch == "scallop" else 1
            left.append((0.5 - math.cos(a) * 0.5 * dip, 0.55 + math.sin(a) ** 0.86 * 0.45 * dip))
    return left + [(1 - x, y) for x, y in reversed(left[:-1])]


def mitred(plan: np.ndarray, out: float) -> np.ndarray:
    """The outline moved outwards, every edge by the same amount."""
    prev, nxt = np.roll(plan, 1, 0), np.roll(plan, -1, 0)
    a, b = plan - prev, nxt - plan
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    na, nb = np.stack([a[:, 1], -a[:, 0]], 1), np.stack([b[:, 1], -b[:, 0]], 1)
    m = na + nb
    return plan + m / np.maximum(0.25, (m * na).sum(1, keepdims=True)) * out


def rect(w: float, d: float) -> np.ndarray:
    return np.array([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], float)


def stepped(w: float, d: float, steps: list[tuple[float, float]]) -> np.ndarray:
    """A rectangle whose sides step forward towards their middle, the ground plan of most stone temples."""
    side: list[Point] = [(-0.5, 0.0)]
    out = 0.0
    for share, step in steps:
        side += [(-share / 2, out), (-share / 2, out + step)]
        out += step
    side += [(-x, o) for x, o in reversed(side)][:-1]
    pts: list[Point] = []
    for i in range(4):
        long, deep = (w, d) if i % 2 == 0 else (d, w)
        for x, o in side:
            px, pz = x * long, -(deep / 2 + o)
            for _ in range(i):
                px, pz = -pz, px
            pts.append((px, pz))
    return np.array(pts, float)


def ring(r: float, n: int) -> np.ndarray:
    return np.array([(math.cos(i / n * TAU) * r, math.sin(i / n * TAU) * r) for i in range(n)], float)


class Town:
    def __init__(self, seed: int) -> None:
        self.rng = random.Random(seed)
        self.v: list[np.ndarray] = []
        self.f: list[list[int]] = []
        self.mat: list[int] = []
        self.tone: list[int] = []
        self.normal: dict[int, tuple[float, float, float]] = {}
        self.leaf: dict[int, int] = {}
        self.count = 0
        self.lamps: list[tuple[float, float, float]] = []
        self.floods: list[tuple[tuple[float, float, float], tuple[float, float, float], float]] = []

    # --- the bare tools -------------------------------------------------------------

    def add(self, v, faces, mat: int, at=(0.0, 0.0, 0.0), turn: float = 0.0, tone: int | None = None, normals=None, leaf=None) -> None:
        pts = np.asarray(v, float)
        if turn:
            pts = rot(pts, turn)
        self.v.append(pts + np.asarray(at, float))
        shade = self.rng.randint(96, 160) if tone is None else tone
        for face in faces:
            self.f.append([i + self.count for i in face])
            self.mat.append(mat)
            self.tone.append(shade)
        if normals is not None:
            n = rot(np.asarray(normals, float), turn) if turn else np.asarray(normals, float)
            for i, row in enumerate(n):
                self.normal[self.count + i] = tuple(row)
        # Where on its leaf a corner is, 1 to 100 each way, and past that for the blades of a palm; the page cuts the outline from it.
        for i, (u, w) in enumerate(leaf or ()):
            self.leaf[self.count + i] = round(1 + u * 99) + 128 * round(1 + w * 99)
        self.count += len(pts)

    def loft(self, loops: list[np.ndarray], mat: int, foot: bool = False, lid: bool = True, **kw) -> None:
        n, k = len(loops[0]), len(loops)
        faces = [[a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n] for a in range(k - 1) for i in range(n)]
        if lid:
            faces.append([(k - 1) * n + i for i in reversed(range(n))])
        if foot:
            faces.append(list(range(n)))
        self.add(np.concatenate(loops), faces, mat, **kw)

    def moulded(self, plan: np.ndarray, profile: list[Point], mat: int, **kw) -> None:
        """An outline carried up a profile of (how far out, how high)."""
        loops = []
        for out, y in profile:
            p = mitred(plan, out) if out else plan
            loops.append(np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], 1))
        self.loft(loops, mat, **kw)

    def turned(self, profile: list[Point], mat: int, at=(0, 0, 0), sides: int = 24, wave=None, **kw) -> None:
        """A profile of (radius, height) turned on a lathe; `wave(angle, share of height)` cuts flutes or ribs."""
        loops = []
        top = profile[-1][1] or 1
        for r, y in profile:
            row = []
            for i in range(sides):
                a = i / sides * TAU
                k = r * (wave(a, y / top) if wave else 1)
                row.append((math.cos(a) * k, y, math.sin(a) * k))
            loops.append(np.array(row))
        kw.setdefault("lid", profile[-1][0] > 0.002)
        self.loft(loops, mat, at=at, **kw)

    def box(self, x, y, z, w, h, d, mat: int, turn: float = 0.0, bevel: float | None = None, tone=None) -> None:
        """`y` is the foot. The worn edge is what catches the light."""
        b = min(0.012, 0.12 * min(w, h, d)) if bevel is None else bevel
        if not b:
            self.moulded(rect(w, d), [(0, 0), (0, h)], mat, at=(x, y, z), turn=turn, tone=tone)
            return
        self.moulded(rect(w - 2 * b, d - 2 * b), [(b * 0.6, 0), (b, b), (b, h - b), (0, h)], mat, at=(x, y, z), turn=turn, tone=tone)

    def cut(self, outline: list[Point], depth: float, mat: int, at=(0, 0, 0), turn: float = 0.0, back: bool = True, tone=None) -> None:
        """A flat shape in x and y, given thickness. Its face is at z=0 before it is moved."""
        o = np.array(outline, float)
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        n = len(o)
        v = np.concatenate([np.column_stack([o, np.zeros(n)]), np.column_stack([o, np.full(n, -depth)])])
        faces = [list(range(n))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
        if back:
            faces.append([i + n for i in reversed(range(n))])
        self.add(v, faces, mat, at=at, turn=turn, tone=tone)

    # --- openings ---------------------------------------------------------------------

    def bay(self, at, turn, w, h, arch, aw, ah, sill=0.0, depth=0.06, mat=STONE, back=DARK, frame=0.0, frame_mat=TRIM, reveal=None, tone=None, n=8, step=False) -> None:
        """A piece of wall with an arched recess cut into it. `at` is the middle of its foot, on the wall's face."""
        line = [((x - 0.5) * aw, sill + y * ah) for x, y in arch_line(arch, n)]
        k = len(line)
        tone = self.rng.randint(110, 146) if tone is None else tone
        l, r = line[0][0], line[-1][0]
        a, b = -w / 2, w / 2
        face = [(a, sill), *line, (b, sill), (b, h), (a, h)]
        self.add([(x, y, 0) for x, y in face], [list(range(len(face)))], mat, at=at, turn=turn, tone=tone)
        if sill > 0:
            self.add([(a, 0, 0), (b, 0, 0), (b, sill, 0), (r, sill, 0), (l, sill, 0), (a, sill, 0)], [list(range(6))], mat, at=at, turn=turn, tone=tone)
            self.add([(l, sill, 0), (r, sill, 0), (r, sill, -depth), (l, sill, -depth)], [[0, 1, 2, 3]], reveal or mat, at=at, turn=turn, tone=tone)
        v = [(x, y, 0) for x, y in line] + [(x, y, -depth) for x, y in line]
        self.add(v, [[i, i + k, i + 1 + k, i + 1] for i in range(k - 1)], reveal or mat, at=at, turn=turn, tone=tone)
        if back is not None:
            self.add([(x, y, -depth) for x, y in reversed(line)], [list(range(k))], back, at=at, turn=turn)
        if frame:
            self.band(line, frame, frame * 0.45, frame_mat, at=at, turn=turn)
            if step:
                self.band(self.outside(line, frame * 1.5), frame * 0.5, frame * 0.7, mat, at=at, turn=turn)

    @staticmethod
    def outside(line: list[Point], out: float) -> list[Point]:
        p = np.array(line, float)
        d = np.gradient(p, axis=0)
        d /= np.maximum(1e-6, np.linalg.norm(d, axis=1, keepdims=True))
        q = p + np.stack([-d[:, 1], d[:, 0]], 1) * out
        q[0, 1], q[-1, 1] = p[0, 1], p[-1, 1]
        return [tuple(x) for x in q]

    def band(self, line: list[Point], wide: float, proud: float, mat: int, at=(0, 0, 0), turn=0.0) -> None:
        """A raised moulding that follows an arch, chamfered on its outer edge."""
        k = len(line)
        c = wide * 0.22
        rows = [(line, 0.0), (line, proud - c), (self.outside(line, c), proud), (self.outside(line, wide - c), proud), (self.outside(line, wide), proud - c), (self.outside(line, wide), 0.0)]
        v = [(x, y, z) for row, z in rows for x, y in row]
        self.add(v, [[a * k + i, a * k + i + 1, (a + 1) * k + i + 1, (a + 1) * k + i] for a in range(len(rows) - 1) for i in range(k - 1)], mat, at=at, turn=turn)

    def panel(self, at, turn, w, h, mat: int, sunk: float = 0.0, border: float = 0.0) -> None:
        """A flat field standing just off a wall, for carving or pierced stone."""
        self.add([(-w / 2, 0, sunk), (w / 2, 0, sunk), (w / 2, h, sunk), (-w / 2, h, sunk)], [[0, 1, 2, 3]], mat, at=at, turn=turn)
        if border:
            line = [(-w / 2, 0.0), (-w / 2, h), (w / 2, h), (w / 2, 0.0)]
            self.band(line, border, border * 0.6, TRIM, at=at, turn=turn)

    # --- things that stand on buildings -------------------------------------------------

    def finial(self, x, y, z, s, mat: int = GOLD) -> None:
        """The pot and bud at the top of nearly everything."""
        self.turned([(s * 0.9, 0), (s, s * 0.2), (s * 0.45, s * 0.5), (s * 0.4, s * 0.7), (s * 0.8, s * 1.1), (s * 0.98, s * 1.6), (s * 0.8, s * 2.1), (s * 0.35, s * 2.5), (s * 0.5, s * 2.8), (s * 0.55, s * 3.1), (s * 0.3, s * 3.6), (s * 0.14, s * 4.3), (0.0001, s * 5.4)], mat, at=(x, y, z), sides=12)

    def petals(self, x, y, z, r, n, size, mat: int = TRIM, lean: float = 0.35) -> None:
        leaf = [(-0.5, 0), (0.5, 0), (0.55, 0.45), (0.3, 0.85), (0, 1.1), (-0.3, 0.85), (-0.55, 0.45)]
        for i in range(n):
            a = i / n * TAU
            v = []
            for off in (0.0, -0.18):
                for px, py in leaf:
                    v.append((px * size * 0.9, py * size, (off + py * lean) * size))
            k = len(leaf)
            faces = [list(range(k))] + [[j, j + k, (j + 1) % k + k, (j + 1) % k] for j in range(k)]
            self.add(v, faces, mat, at=(x + math.sin(a) * r, y, z + math.cos(a) * r), turn=a)

    def dome(self, x, y, z, r, mat: int = ROOF, shape: str = "low", ribs: int = 0, gold: int = GOLD, sides: int = 48, top: float = 0.11) -> float:
        """`low` as the sultans built them, `bulb` as the Mughals did, `onion` for a full swelling one."""
        swell, rise, lip = {"low": (0.02, 0.86, 0.06), "bulb": (0.15, 1.12, 0.2), "onion": (0.2, 1.05, 0.26), "half": (0.0, 1.0, 0.0)}[shape]
        line: list[Point] = [(r * 0.97, 0), (r * 1.02, r * 0.03), (r * 1.02, r * 0.07), (r * 0.96, r * 0.09)]
        n = 18
        for i in range(n + 1):
            t = i / n
            a = t * math.pi / 2
            line.append((max(0.001, r * math.cos(a) * (1 + swell * math.sin(min(1, t * 1.5) * math.pi)) * 0.97), r * (0.1 + rise * math.sin(a) ** 0.95 + lip * t**5)))
        wave = (lambda a, _: 1 - 0.035 * (1 - abs(math.sin(a * ribs / 2)) ** 0.6)) if ribs else None
        self.turned(line, mat, at=(x, y, z), sides=max(sides, ribs * 6), wave=wave)
        peak = y + line[-1][1]
        self.petals(x, peak - r * 0.16, z, r * 0.2, 12, r * 0.13, mat, lean=-0.7)
        self.finial(x, peak - r * 0.03, z, r * top, gold)
        return peak

    def column(self, x, y, z, r, h, mat: int = TRIM, sides: int = 14, style: str = "round") -> None:
        base, cap = min(h * 0.14, r * 2.6), min(h * 0.16, r * 3)
        line = [(r * 1.5, 0), (r * 1.5, base * 0.35), (r * 1.15, base * 0.5), (r * 1.3, base * 0.75), (r, base), (r * 0.94, h * 0.5), (r * 0.86, h - cap), (r * 1.1, h - cap * 0.85), (r * 0.95, h - cap * 0.7), (r * 1.35, h - cap * 0.3), (r * 1.55, h - cap * 0.2), (r * 1.55, h)]
        wave = (lambda a, _: 1 - 0.09 * abs(math.sin(a * 6))) if style == "fluted" else None
        self.turned(line, mat, at=(x, y, z), sides=sides if style != "fluted" else 36, wave=wave)

    def eave(self, x, y, z, w, d, out: float, mat: int = TRIM, brackets: int = 0) -> None:
        """The deep sloping stone eave that throws a facade into shade."""
        self.moulded(rect(w, d), [(0, -out * 0.1), (out, -out * 0.42), (out, -out * 0.32), (out * 0.1, out * 0.12), (0, out * 0.12)], mat, at=(x, y, z), lid=False)
        if brackets:
            shape = [(0, 0), (0, -out * 0.95), (out * 0.16, -out * 0.8), (out * 0.3, -out * 0.55), (out * 0.62, -out * 0.42), (out * 0.8, -out * 0.3)]
            for i in range(brackets):
                t = (i + 0.5) / brackets - 0.5
                for sx, sz, turn, long in ((0, 1, -math.pi / 2, w), (0, -1, math.pi / 2, w), (1, 0, 0, d), (-1, 0, math.pi, d)):
                    px, pz = (t * long, sz * d / 2) if sz else (sx * w / 2, t * long)
                    self.cut(shape, 0.03 * min(1, out / 0.12), mat, at=(x + px, y - out * 0.08, z + pz), turn=turn)

    def merlons(self, x0, z0, x1, z1, y, size: float, mat: int = STONE, kind: str = "leaf", thick: float | None = None) -> None:
        """The toothed top of a wall."""
        long = math.hypot(x1 - x0, z1 - z0)
        n = max(1, round(long / (size * 1.12)))
        turn = math.atan2(-(z1 - z0), x1 - x0)
        s = size * 0.5
        leaf = {
            "leaf": [(-s, 0), (s, 0), (s, size * 0.55), (s * 0.72, size * 0.85), (s * 0.28, size * 1.05), (0, size * 1.32), (-s * 0.28, size * 1.05), (-s * 0.72, size * 0.85), (-s, size * 0.55)],
            "round": [(-s, 0), (s, 0), (s, size * 0.6)] + [(math.cos(a) * s, size * 0.6 + math.sin(a) * s) for a in np.linspace(0.3, math.pi - 0.3, 6)] + [(-s, size * 0.6)],
            "step": [(-s, 0), (s, 0), (s, size * 0.45), (s * 0.62, size * 0.45), (s * 0.62, size * 0.8), (s * 0.24, size * 0.8), (s * 0.24, size * 1.15), (-s * 0.24, size * 1.15), (-s * 0.24, size * 0.8), (-s * 0.62, size * 0.8), (-s * 0.62, size * 0.45), (-s, size * 0.45)],
        }[kind]
        for i in range(n):
            t = (i + 0.5) / n
            self.cut(leaf, thick or size * 0.5, mat, at=(x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t), turn=turn)

    def merlon_ring(self, x, y, z, w, d, size, mat=STONE, kind="leaf") -> None:
        a, b = w / 2, d / 2
        self.merlons(x - a, z + b, x + a, z + b, y, size, mat, kind)
        self.merlons(x + a, z + b, x + a, z - b, y, size, mat, kind)
        self.merlons(x + a, z - b, x - a, z - b, y, size, mat, kind)
        self.merlons(x - a, z - b, x - a, z + b, y, size, mat, kind)

    def kiosk(self, x, y, z, s, stone=TRIM, roof=ROOF, posts: int = 4, shape="low", arch="scallop", ribs=0) -> None:
        """A domed pavilion, open on every side."""
        h = s * 0.78
        turn = math.pi / posts
        side = 2 * s * 0.5 * math.tan(math.pi / posts)
        plan = ring(s * 0.62 / math.cos(math.pi / posts), posts)
        plan = np.array([(px * math.cos(turn) - pz * math.sin(turn), px * math.sin(turn) + pz * math.cos(turn)) for px, pz in plan])
        self.moulded(plan, [(0, 0), (s * 0.03, s * 0.02), (s * 0.03, s * 0.06), (0, s * 0.08)], stone, at=(x, y, z))
        floor = y + s * 0.08
        for i in range(posts):
            a = i / posts * TAU + turn
            r = s * 0.5 / math.cos(math.pi / posts)
            self.column(x + math.cos(a) * r, floor, z + math.sin(a) * r, s * 0.045, h, stone, sides=8)
            b = i / posts * TAU
            for flip in (0, math.pi):
                self.bay((x + math.sin(b) * (s * 0.5 + (0.014 if not flip else -0.014) * s), floor + h * 0.52, z + math.cos(b) * (s * 0.5 + (0.014 if not flip else -0.014) * s)), b + flip, side, h * 0.48, arch, side * 0.84, h * 0.4, depth=0.014 * s, mat=stone, back=None, n=6)
        up = floor + h
        self.moulded(plan * 0.92, [(0, -s * 0.02), (s * 0.24, -s * 0.09), (s * 0.24, -s * 0.06), (s * 0.02, s * 0.05), (0, s * 0.05), (0, s * 0.11), (-s * 0.04, s * 0.12)], stone, at=(x, up, z), foot=True)
        self.dome(x, up + s * 0.12, z, s * 0.47, roof, shape, ribs=ribs, sides=28, top=0.13)

    # --- the living town -------------------------------------------------------------------

    def tree(self, x, z, s, leaves: int = 120) -> None:
        r = self.rng
        lean = (r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05))
        h = 0.2 * s
        loops = []
        for i in range(5):
            t = i / 4
            w = (0.026 - 0.013 * t) * s * (1.5 if i == 0 else 1)
            loops.append(np.array([(math.cos(a) * w + lean[0] * t * s, h * t, math.sin(a) * w + lean[1] * t * s) for a in np.linspace(0, TAU, 7, endpoint=False)]))
        self.loft(loops, TRUNK, at=(x, 0, z))
        blobs = [(lean[0] * s + r.uniform(-0.08, 0.08) * s, h + r.uniform(0.02, 0.14) * s, lean[1] * s + r.uniform(-0.08, 0.08) * s, r.uniform(0.09, 0.14) * s) for _ in range(5)]
        tint = r.randint(60, 200)
        verts, faces, normals, cut = [], [], [], []
        for _ in range(leaves):
            bx, by, bz, br = r.choice(blobs)
            d = np.array([r.gauss(0, 1), r.gauss(0.25, 1), r.gauss(0, 1)])
            d /= np.linalg.norm(d)
            c = np.array([bx, by, bz]) + d * br * r.uniform(0.72, 1.06)
            u = np.cross(d, [r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)])
            u /= np.linalg.norm(u) + 1e-6
            w = np.cross(d, u) + d * r.uniform(-0.5, 0.5)
            q = 0.047 * s * r.uniform(0.75, 1.25)
            k = len(verts)
            verts += [c - u * q - w * q, c + u * q - w * q, c + u * q + w * q, c - u * q + w * q]
            cut += [(0, 0), (1, 0), (1, 1), (0, 1)]
            faces.append([k, k + 1, k + 2, k + 3])
            normals += [d * 0.85 + np.array([0, 0.3, 0])] * 4
        self.add(verts, faces, LEAF, at=(x, 0, z), tone=tint, normals=normals, leaf=cut)

    def palm(self, x, z, s) -> None:
        r = self.rng
        h = 0.62 * s
        bend = (r.uniform(-0.14, 0.14) * s, r.uniform(-0.1, 0.1) * s)
        loops = []
        for i in range(13):
            t = i / 12
            w = (0.017 - 0.007 * t) * s * (1.12 if i % 2 else 1)
            loops.append(np.array([(math.cos(a) * w + bend[0] * t * t, h * t, math.sin(a) * w + bend[1] * t * t) for a in np.linspace(0, TAU, 6, endpoint=False)]))
        self.loft(loops, TRUNK, at=(x, 0, z))
        verts, faces, normals, cut = [], [], [], []
        for f in range(15):
            a = f / 15 * TAU + r.uniform(-0.15, 0.15)
            rise = r.uniform(0.0, 0.75) if f % 3 else r.uniform(0.7, 1.15)
            long = r.uniform(0.22, 0.29) * s
            out = np.array([math.cos(a), 0, math.sin(a)])
            across = np.array([-math.sin(a), 0, math.cos(a)])
            last = np.array([0.0, h, 0.0])
            for j in range(1, 10):
                t = j / 9
                p = np.array([0, h, 0]) + out * long * t * (1 - 0.18 * t) + np.array([0, 1, 0]) * long * (rise * t - (0.75 + rise * 0.7) * t * t)
                wide = 0.062 * s * math.sin(math.pi * min(1, t * 0.86 + 0.12))
                for side in (1, -1):
                    k = len(verts)
                    verts += [last, p, p + across * side * wide * 0.8 - np.array([0, wide * 0.55, 0]) + (p - last) * 0.9]
                    faces.append([k, k + 1, k + 2])
                    cut += [(1.12 + (t - 1 / 9) * 0.12, 0), (1.12 + t * 0.12, 0), (1.12 + (t + 0.1) * 0.12, 0.45)]
                    normals += [np.array([0, 0.85, 0]) + out * 0.4 + across * side * 0.25] * 3
                last = p
        self.add(verts, faces, LEAF, at=(bend[0] + x, 0, bend[1] + z), tone=r.randint(90, 170), normals=normals, leaf=cut)

    def person(self, x, z, s: float = 0.085, turn: float | None = None, y: float = 0.0, arms: bool = True) -> None:
        r = self.rng
        cloth = r.choice([CLOTH_A, CLOTH_B, CLOTH_C, PLASTER, TRIM])
        self.turned([(0.17 * s, 0), (0.15 * s, 0.3 * s), (0.12 * s, 0.5 * s)], r.choice([PLASTER, MARBLE, cloth]), at=(x, y, z), sides=7)
        self.turned([(0.12 * s, 0.48 * s), (0.15 * s, 0.7 * s), (0.14 * s, 0.79 * s), (0.05 * s, 0.84 * s)], cloth, at=(x, y, z), sides=7)
        a = r.random() * TAU if turn is None else turn
        for side in (-1, 1) if arms else ():
            self.ball(x + math.cos(a) * side * 0.17 * s, y + 0.62 * s, z - math.sin(a) * side * 0.17 * s, 0.035 * s, 0.17 * s, 0.045 * s, SKIN, a, 5)
        self.turned([(0.05 * s, 0.8 * s), (0.085 * s, 0.88 * s), (0.08 * s, 0.97 * s), (0.001, 1.02 * s)], SKIN, at=(x, y, z), sides=7)
        if r.random() < 0.6:
            self.turned([(0.1 * s, 0.94 * s), (0.12 * s, 0.99 * s), (0.08 * s, 1.06 * s), (0.001, 1.08 * s)], r.choice([CLOTH_A, CLOTH_B, CLOTH_C, PLASTER]), at=(x, y, z), sides=8)

    def figure(self, x, y, z, h, turn=0.0, mat: int = TRIM, club: bool = True, sides: int = 9) -> None:
        """A carved guardian: crowned, one hand on a club, weight on one leg."""
        c, sn = math.cos(turn), math.sin(turn)

        def at(px, py, pz=0.0):
            return x + (px * c + pz * sn) * h, y + py * h, z + (-px * sn + pz * c) * h

        for side in (-1, 1):
            self.turned([(0.05 * h, 0), (0.036 * h, 0.04 * h), (0.05 * h, 0.2 * h), (0.045 * h, 0.27 * h), (0.075 * h, 0.44 * h)], mat, at=at(side * 0.075, 0), sides=sides, tone=128)
        self.turned([(0.15 * h, 0.3 * h), (0.15 * h, 0.4 * h), (0.13 * h, 0.5 * h), (0.09 * h, 0.55 * h), (0.105 * h, 0.62 * h), (0.15 * h, 0.72 * h), (0.14 * h, 0.77 * h), (0.045 * h, 0.8 * h), (0.045 * h, 0.83 * h)], mat, at=(x, y, z), sides=sides + 3, tone=134)
        self.ball(*at(0, 0.875), 0.062 * h, 0.07 * h, 0.066 * h, mat, turn, sides, 134)
        self.turned([(0.078 * h, 0), (0.08 * h, 0.025 * h), (0.062 * h, 0.05 * h), (0.066 * h, 0.08 * h), (0.045 * h, 0.12 * h), (0.02 * h, 0.17 * h), (0.001, 0.19 * h)], mat, at=at(0, 0.915), sides=sides, tone=120)
        for side in (-1, 1):
            self.ball(*at(side * 0.18, 0.66), 0.036 * h, 0.115 * h, 0.042 * h, mat, turn, 7, 128)
        self.ball(*at(-0.2, 0.52, 0.05), 0.03 * h, 0.085 * h, 0.034 * h, mat, turn, 7, 128)
        self.ball(*at(0.23, 0.62, 0.06), 0.034 * h, 0.05 * h, 0.07 * h, mat, turn, 7, 128)
        if club:
            self.turned([(0.05 * h, 0), (0.055 * h, 0.1 * h), (0.03 * h, 0.2 * h), (0.022 * h, 0.46 * h), (0.035 * h, 0.5 * h)], mat, at=at(-0.21, 0, 0.09), sides=sides, tone=120)

    def ball(self, x, y, z, rx, ry, rz, mat, turn=0.0, n=12, tone=128) -> None:
        line = [(max(0.001, math.sin(t)), -math.cos(t)) for t in np.linspace(0.05, math.pi - 0.01, 8)]
        loops = [np.array([(math.cos(a) * r * rx, h * ry, math.sin(a) * r * rz) for a in np.linspace(0, TAU, n, endpoint=False)]) for r, h in line]
        self.loft(loops, mat, at=(x, y, z), turn=turn, tone=tone, foot=True)

    def elephant(self, x, z, s, turn) -> None:
        c, sn = math.cos(turn), math.sin(turn)

        def at(px, py, pz):
            return x + (px * c + pz * sn) * s, py * s, z + (-px * sn + pz * c) * s

        self.ball(*at(0, 0.6, 0), 0.3 * s, 0.28 * s, 0.42 * s, ROCK, turn, 14, 90)
        self.ball(*at(0, 0.74, 0.46), 0.17 * s, 0.2 * s, 0.17 * s, ROCK, turn, 12, 90)
        for side in (-1, 1):
            self.ball(*at(side * 0.19, 0.72, 0.42), 0.05 * s, 0.17 * s, 0.13 * s, ROCK, turn + side * 0.5, 10, 78)
            for pz in (-0.26, 0.24):
                px, _, qz = at(side * 0.15, 0, pz)
                self.turned([(0.1 * s, 0), (0.09 * s, 0.1 * s), (0.1 * s, 0.5 * s)], ROCK, at=(px, 0, qz), sides=8, tone=86)
        trunk = [np.array([(math.cos(a) * (0.075 - 0.045 * t) * s, (0.72 - 0.62 * t) * s, (0.6 + 0.1 * math.sin(t * 3)) * s + math.sin(a) * (0.075 - 0.045 * t) * s) for a in np.linspace(TAU, 0, 8, endpoint=False)]) for t in np.linspace(0, 1, 8)]
        self.loft(trunk, ROCK, at=(x, 0, z), turn=turn, tone=88)
        self.ball(*at(0, 0.72, -0.02), 0.315 * s, 0.2 * s, 0.27 * s, CLOTH_A, turn, 14)
        px, py, pz = at(0, 0.88, -0.02)
        self.box(px, py, pz, 0.34 * s, 0.1 * s, 0.34 * s, GOLD, turn)
        for a in (-1, 1):
            for b in (-1, 1):
                qx, _, qz = at(a * 0.14, 0, -0.02 + b * 0.14)
                self.turned([(0.014 * s, 0), (0.014 * s, 0.3 * s)], GOLD, at=(qx, py + 0.1 * s, qz), sides=6)
        self.dome(px, py + 0.4 * s, pz, 0.23 * s, CLOTH_B, "low", sides=14)

    def flag(self, x, y, z, h, mat=CLOTH_A) -> None:
        self.turned([(0.008, 0), (0.006, h)], WOOD, at=(x, y, z), sides=6)
        n = 7
        v = [(0.02 * 0 + i / n * h * 0.62, h * (0.98 - 0.5 * j * (1 - i / n)) - h * 0.03 * i / n - (0.0 if j else 0), math.sin(i / n * 6) * h * 0.05) for j in (0, 1) for i in range(n + 1)]
        self.add(v, [[i, i + n + 1, i + n + 2, i + 1] for i in range(n)], mat, at=(x, y, z))

    def house(self, x, z, turn, style: str) -> None:
        """An ordinary home: a door, shuttered windows, and a roof the way the region built it."""
        r = self.rng
        w, d = r.uniform(0.24, 0.42), r.uniform(0.22, 0.34)
        floors = 1 if style == "thatch" or r.random() < 0.45 else 2
        fh = r.uniform(0.15, 0.18)
        h = fh * floors
        wall = r.choice([PLASTER, PLASTER_B, PLASTER_B, STONE])
        c, s = math.cos(turn), math.sin(turn)

        def put(px, pz):
            return x + px * c + pz * s, z - px * s + pz * c

        tone = r.randint(84, 172)
        self.moulded(rect(w + 0.03, d + 0.03), [(0, 0), (0, 0.018), (-0.008, 0.022)], STONE, at=(x, 0, z), turn=turn)
        for i, (px, pz, long) in enumerate(((0, d / 2, w), (w / 2, 0, d), (0, -d / 2, w), (-w / 2, 0, d))):
            n = max(1, round(long / 0.13))
            for f in range(floors):
                for j in range(n):
                    off = ((j + 0.5) / n - 0.5) * long
                    qx, qz = (off, pz) if i == 0 else (px, -off) if i == 1 else (-off, pz) if i == 2 else (px, off)
                    ax, az = put(qx, qz)
                    door = f == 0 and i == 0 and j == n // 2
                    lit = r.random() < 0.55
                    self.bay((ax, f * fh, az), turn + i * math.pi / 2, long / n, fh, "pointed" if style == "flat" and door else "post", 0.062 if door else 0.044, 0.11 if door else 0.058, 0.0 if door else 0.062, 0.018, mat=wall, back=WOOD if door else GLOW if lit else DARK, reveal=WOOD if style != "flat" else None, tone=tone, n=3)
                    if i == 0 and not door:
                        self.box(ax + s * 0.006, f * fh + 0.052, az + c * 0.006, 0.06, 0.008, 0.018, TRIM, turn, bevel=0, tone=120)
        if style == "flat":
            self.moulded(rect(w, d), [(0, h - 0.004), (0.014, h), (0.014, h + 0.012), (0, h + 0.016), (0, h + 0.045), (-0.02, h + 0.045), (-0.02, h + 0.014)], wall, at=(x, 0, z), turn=turn, tone=tone)
            if r.random() < 0.4:
                px, pz = put(w * 0.18, -d * 0.12)
                self.box(px, h + 0.01, pz, w * 0.42, 0.1, d * 0.5, wall, turn, tone=tone)
            if r.random() < 0.5:
                px, pz = put(0, d / 2 + 0.05)
                self.add([(-w * 0.42, 0, 0.045), (w * 0.42, 0, 0.045), (w * 0.42, 0.03, -0.05), (-w * 0.42, 0.03, -0.05)], [[0, 1, 2, 3], [3, 2, 1, 0]], r.choice([CLOTH_A, CLOTH_B, CLOTH_C]), at=(px, fh * 0.78, pz), turn=turn)
        else:
            self.roof(x, h, z, w * 1.32, d * 1.5, r.uniform(0.11, 0.16), TILE if style == "tile" else TRUNK, turn, hip=0.28 if r.random() < 0.5 else 0.03, tone=r.randint(80, 175))

    def roof(self, x, y, z, w, d, h, mat: int, turn=0.0, hip=0.2, sag=0.0, tone=None, rows: int = 5) -> None:
        """A pitched roof with some thickness at its eaves, sagging a little if asked. The ridge runs along x."""
        a, b, rx = w / 2, d / 2, w / 2 * (1 - hip)

        def lap(px, pz, up):
            return np.array([(-px, up, -pz), (px, up, -pz), (px, up, pz), (-px, up, pz)])

        steps = [i / rows for i in range(rows + 1)]
        slope = [lap(a - (a - rx) * k, b * (1 - k) + 0.001, h * (k - sag * math.sin(k * math.pi))) for k in steps]
        self.loft([lap(a * 0.8, b * 0.8, -0.02), lap(a, b, -0.02), *slope], mat, at=(x, y, z), turn=turn, tone=tone, foot=True)
        n = max(3, round(2 * rx / 0.06))
        self.loft([np.array([(px, h - 0.004 + math.cos(q) * 0.013, math.sin(q) * 0.016) for q in np.linspace(0, TAU, 6, endpoint=False)]) for px in np.linspace(rx, -rx, n + 1)], mat, at=(x, y, z), turn=turn, tone=tone, foot=True)
