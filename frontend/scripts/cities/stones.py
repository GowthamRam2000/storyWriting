"""Temples, stupas, palaces and halls: the great building of each capital, and the gates that go with them."""

from __future__ import annotations

import math

import numpy as np
from kit import *  # noqa: F403
from kit import TAU, Town, arch_line, rect, ring, stepped

GATE_Z, GATE_W, GATE_H = 3.3, 0.86, 1.24
"""The way in. The same as GATE in city.ts, which hangs the painting in it."""


# --- parts several of them share --------------------------------------------------------------


def on_side(x, z, w, d, i: int, u: float, out: float = 0.0):
    """A place on the i-th wall of a block, `u` along it from the middle; and which way that wall faces."""
    t = i * math.pi / 2
    half = (d if i % 2 == 0 else w) / 2 + out
    return x + math.sin(t) * half + math.cos(t) * u, z + math.cos(t) * half - math.sin(t) * u, t


def facade(m: Town, x, z, w, d, y, h, arch, every=0.3, fill=(DARK, GLOW), stone=STONE, frame=TRIM, sill=0.12, high=0.62, wide=0.52, posts=True, sides=(0, 1, 2, 3), depth=0.05) -> None:
    """Walls divided by flat pillars, with an arched niche or window between each two."""
    for i in sides:
        long = w if i % 2 == 0 else d
        n = max(1, round(long / every))
        for j in range(n):
            px, pz, t = on_side(x, z, w, d, i, ((j + 0.5) / n - 0.5) * long)
            m.bay((px, y, pz), t, long / n, h, arch, long / n * wide, h * high, h * sill, depth, stone, fill[(i + j) % len(fill)], min(0.02, long / n * 0.07), frame, n=6)
        if posts:
            for j in range(n + 1):
                px, pz, t = on_side(x, z, w, d, i, (j / n - 0.5) * long * 0.985, 0.005)
                m.box(px, y, pz, 0.034, h * 0.86, 0.026, frame, t, bevel=0)
                m.box(px, y + h * 0.84, pz, 0.06, h * 0.07, 0.045, frame, t, bevel=0.005)


def kudu(m: Town, x, y, z, turn, s, mat=TRIM, tall: float | None = None) -> None:
    """The little horseshoe window that looks out from every cornice."""
    h = tall or s
    out = min(0.05, s * 0.12)
    line = [((px - 0.5) * s, py * h) for px, py in arch_line("horseshoe", 4 if s < 0.5 else 12)]
    m.cut(line, out * 1.8, mat, at=(x + math.sin(turn) * out, y, z + math.cos(turn) * out), turn=turn, back=False)
    small = [(px * 0.52, py * 0.56 + h * 0.16) for px, py in line]
    m.cut(small, 0.001, DARK if s < 0.5 else JALI, at=(x + math.sin(turn) * (out + 0.002), y, z + math.cos(turn) * (out + 0.002)), turn=turn, back=False)
    if s >= 0.5:
        m.band([(px * 1.04, py * 1.02) for px, py in small], 0.05, 0.03, TRIM, at=(x + math.sin(turn) * out, y, z + math.cos(turn) * out), turn=turn)


def barrel(m: Town, x, y, z, w, d, h, mat, turn=0.0, pots: int = 3, ribs: int = 0) -> None:
    """A wagon-vaulted roof along x with a horseshoe gable at each end."""
    section = [(px * d, py * h) for px, py in ((-0.5, 0), (-0.56, 0.18), (-0.5, 0.42), (-0.36, 0.66), (-0.18, 0.84), (0, 0.94), (0.18, 0.84), (0.36, 0.66), (0.5, 0.42), (0.56, 0.18), (0.5, 0))]
    n = max(1, ribs)
    loops = []
    for i in range(n * 2 + 1 if ribs else 2):
        t = i / (n * 2) if ribs else i
        k = 1.0 if not ribs or i % 2 == 0 else 0.955
        loops.append(np.array([((0.5 - t) * w, py * k, pz * k) for pz, py in section]))
    m.loft(loops, mat, at=(x, y, z), turn=turn, foot=True)
    for end in (-1, 1):
        a = turn + end * math.pi / 2
        kudu(m, x + math.sin(a) * w * 0.5, y - h * 0.02, z + math.cos(a) * w * 0.5, a, d * 1.12, TRIM if mat != TRUNK else WOOD, h * 1.1)
    for i in range(pots):
        u = ((i + 0.5) / pots - 0.5) * w * 0.9
        m.finial(x + math.cos(turn) * u, y + h * 0.92, z - math.sin(turn) * u, min(0.035, h * 0.11))


def cupola(m: Town, x, y, z, s, mat=ROOF, sides: int = 8, pot=True) -> None:
    """The small pillared shrine with a round or eight-sided cap that stands at the corners of every storey."""
    m.moulded(ring(s * 0.42 / math.cos(math.pi / 4), 4) @ np.array([[0.7071, -0.7071], [0.7071, 0.7071]]), [(0, 0), (0, s * 0.42), (s * 0.1, s * 0.46), (s * 0.1, s * 0.52), (-s * 0.06, s * 0.58)], TRIM, at=(x, y, z))
    m.turned([(s * 0.36, s * 0.56), (s * 0.5, s * 0.66), (s * 0.47, s * 0.84), (s * 0.3, s * 1.02), (s * 0.04, s * 1.12)], mat, at=(x, y, z), sides=sides)
    if pot:
        m.finial(x, y + s * 1.08, z, s * 0.09)


def storeys(m: Town, x, z, w, d, y, n, h, shrink, thin, plan, painted=False, roof=ROOF, crown="dome") -> float:
    """A southern tower: storey on storey, each with pillars, a rolled cornice, and a parapet of little shrines."""
    for i in range(n):
        p = stepped(w, d, [(0.72, 0.014), (0.34, 0.016)])
        m.moulded(p, [(0.02, 0), (0.02, h * 0.08), (0, h * 0.1), (0, h * 0.58), (0.012, h * 0.6), (0.05, h * 0.63), (0.055, h * 0.68), (0.03, h * 0.76), (0, h * 0.78), (0, h * 0.8)], STONE if i % 2 == 0 or not painted else PLASTER_B, at=(x, y, z))
        for side in range(4):
            long = w if side % 2 == 0 else d
            k = max(3, round(long / 0.17))
            for j in range(k + 1):
                px, pz, t = on_side(x, z, w, d, side, (j / k - 0.5) * long * 0.97, 0.012)
                if abs(j / k - 0.5) < 0.12:
                    continue
                m.box(px, y + h * 0.1, pz, 0.026, h * 0.48, 0.034, TRIM, t, bevel=0)
                if painted and j < k:
                    qx, qz, _ = on_side(x, z, w, d, side, ((j + 0.5) / k - 0.5) * long * 0.97, 0.035)
                    m.person(qx, qz, h * 0.44, y=y + h * 0.1, arms=False)
            px, pz, t = on_side(x, z, w, d, side, 0, 0.034)
            m.bay((px, y + h * 0.08, pz), t, min(0.2, long * 0.24), h * 0.52, "post", min(0.09, long * 0.12), h * 0.4, 0, 0.03, TRIM, GLOW if i % 2 == 0 else DARK, n=3)
            # The parapet: square ones at the corners, long ones between.
            top = y + h * 0.78
            s = min(0.17, h * 0.62)
            corner = long / 2 - s * 0.34
            if side in (0, 2):
                for c in (-1, 1):
                    qx, qz, _ = on_side(x, z, w, d, side, c * corner, -s * 0.3)
                    cupola(m, qx, top, qz, s, roof, pot=False)
            run = long - s * 2.1
            r = max(1, round(run / (s * 1.5)))
            for j in range(r):
                qx, qz, _ = on_side(x, z, w, d, side, ((j + 0.5) / r - 0.5) * run, -s * 0.24)
                long_ = run / r * 0.78
                m.box(qx, top, qz, long_, s * 0.4, s * 0.46, TRIM if not painted else [CLOTH_B, PLASTER, CLOTH_C][j % 3], t, bevel=0)
                barrel(m, qx, top + s * 0.4, qz, long_ * 1.1, s * 0.6, s * 0.52, roof, t, pots=0)
        y += h * 0.8
        w, d, h = w - thin, d - thin * (d / w) ** 0.4, h * shrink
    if crown == "dome":
        r = min(w, d) * 0.5
        m.moulded(rect(w * 0.94, d * 0.94), [(0, 0), (0, r * 0.28), (r * 0.12, r * 0.32), (r * 0.12, r * 0.4), (0, r * 0.42)], TRIM, at=(x, y, z))
        m.turned([(r * 0.66, r * 0.42), (r * 0.7, r * 0.72), (r * 1.06, r * 0.84), (r * 1.14, r * 1.02), (r * 1.08, r * 1.34), (r * 0.8, r * 1.68), (r * 0.34, r * 1.9), (r * 0.1, r * 1.96)], roof, at=(x, y, z), sides=40, wave=lambda a, _: 0.95 + 0.05 * abs(math.cos(a * 4)))
        for i in range(4):
            a = i * math.pi / 2
            kudu(m, x + math.sin(a) * r * 1.02, y + r * 0.86, z + math.cos(a) * r * 1.02, a, r * 0.74)
        m.petals(x, y + r * 1.78, z, r * 0.3, 14, r * 0.2, TRIM, -0.7)
        m.finial(x, y + r * 1.92, z, r * 0.17)
        return y + r * 2.7
    m.box(x, y, z, w * 0.94, h * 0.3, d * 0.9, TRIM)
    barrel(m, x, y + h * 0.3, z, w * 1.06, d * 1.12, h * 1.35, roof, pots=7 if w > 0.7 else 5, ribs=14)
    return y + h * 1.7


def spire(m: Town, x, z, w, y, h, mat=STONE, courses=20) -> None:
    """A northern tower: one unbroken curve in fine courses, under a ribbed stone cushion."""
    unit = stepped(1, 1, [(0.74, 0.05), (0.5, 0.05), (0.26, 0.045)])
    loops = []
    for i in range(courses):
        for a, out in ((0.0, 1.0), (0.62, 1.0), (0.7, 0.955), (0.97, 0.955)):
            t = (i + a) / courses
            k = w * (1 - 0.66 * t**1.9) * out
            loops.append(np.array([(px * k, t * h, pz * k) for px, pz in unit]))
    m.loft(loops, mat, at=(x, y, z))
    # The band of lattice up the middle of each face, and little cushions at the corners.
    for side in range(4):
        t_ = side * math.pi / 2
        for i in range(2, courses - 1, 1):
            t = (i + 0.3) / courses
            k = w * (1 - 0.66 * t**1.9)
            px, pz = math.sin(t_) * k * 0.66, math.cos(t_) * k * 0.66
            if i % 2 == 0:
                kudu(m, x + px, y + t * h - 0.01, z + pz, t_, k * 0.2)
            if i % 4 == 0:
                for c in (-1, 1):
                    qx, qz = math.sin(t_) * k * 0.47 + math.cos(t_) * c * k * 0.47, math.cos(t_) * k * 0.47 - math.sin(t_) * c * k * 0.47
                    m.turned([(0.05 * k, 0), (0.085 * k, 0.02 * k), (0.085 * k, 0.06 * k), (0.05 * k, 0.08 * k)], TRIM, at=(x + qx, y + t * h, z + qz), sides=10)
    r = w * 0.27
    m.turned([(r * 0.7, 0), (r * 0.66, r * 0.35)], TRIM, at=(x, y + h, z), sides=20)
    m.turned([(r * 0.7, 0), (r * 1.15, r * 0.14), (r * 1.3, r * 0.36), (r * 1.15, r * 0.58), (r * 0.6, r * 0.72)], TRIM, at=(x, y + h + r * 0.3, z), sides=72, wave=lambda a, _: 0.9 + 0.1 * abs(math.cos(a * 12)))
    m.turned([(r * 0.62, 0), (r * 0.7, r * 0.12), (r * 0.4, r * 0.34), (r * 0.12, r * 0.4)], TRIM, at=(x, y + h + r * 1.0, z), sides=24)
    m.finial(x, y + h + r * 1.36, z, r * 0.24)


def porch(m: Town, x, z, w, d, y, h, plan, across=5, deep=3, roof="flat") -> None:
    """An open hall on pillars, dark inside, under a deep eave."""
    m.box(x, y, z - d * 0.36, w * 0.9, h, d * 0.26, STONE, bevel=0)
    m.bay((x, y, z - d * 0.225), 0, w * 0.4, h * 0.94, "post", 0.2, h * 0.7, 0, 0.05, TRIM, GLOW, 0.025, TRIM)
    m.lamps += [(x - 0.17, y + h * 0.5, z - d * 0.18), (x + 0.17, y + h * 0.5, z - d * 0.18)]
    for i in range(across):
        for j in range(deep):
            if j == 0 or (0 < j < deep - 1 and abs(i - (across - 1) / 2) < 0.6):
                continue
            px, pz = x + (i / (across - 1) - 0.5) * w * 0.94, z + (j / (deep - 1) - 0.5) * d * 0.94
            m.column(px, y, pz, 0.032, h, TRIM, 14)
            m.box(px, y + h * 0.93, pz, 0.13, h * 0.07, 0.13, TRIM)
            if j == deep - 1:
                m.lamps.append((px, y + h * 0.66, pz - 0.05))
    m.moulded(rect(w, d), [(0, 0), (0.01, h * 0.02), (0.01, h * 0.14), (0, h * 0.16)], STONE, at=(x, y + h, z), foot=True)
    top = y + h * 1.12
    m.eave(x, top, z, w, d, 0.13, TRIM)
    m.moulded(rect(w * 0.98, d * 0.98), [(0, 0), (0, 0.05), (0.02, 0.06), (0.02, 0.085), (-0.02, 0.1)], STONE, at=(x, top + 0.01, z))
    if roof == "steps":
        for i in range(4):
            k = 1 - i * 0.2
            m.moulded(rect(w * k * 0.92, d * k * 0.92), [(0, 0), (0.025, 0.012), (0.025, 0.035), (0, 0.05), (-0.02, 0.07)], STONE if i % 2 else TRIM, at=(x, top + 0.1 + i * 0.07, z))
        m.finial(x, top + 0.38, z, 0.03)
    else:
        for i in range(across * 2 - 1):
            u = (i / (across * 2 - 2) - 0.5) * w * 0.94
            (cupola if i % 2 == 0 else lambda *_: None)(m, x + u, top + 0.09, z + d * 0.46, 0.11, ROOF)
            kudu(m, x + u, top - 0.015, z + d / 2 + 0.09, 0, 0.07)


def plinth(m: Town, x, z, w, d, h, steps=5, wide=0.6) -> None:
    m.moulded(rect(w, d), [(0.05, 0), (0.05, h * 0.18), (0.02, h * 0.24), (0, h * 0.34), (0, h * 0.62), (0.03, h * 0.7), (0.05, h * 0.78), (0.05, h * 0.92), (0.02, h)], STONE, at=(x, 0, z))
    for i in range(steps):
        m.box(x, 0, z + d / 2 + 0.05 + (steps - i - 0.5) * 0.055, wide, h * (i + 1) / (steps + 1), 0.056, TRIM, bevel=0.004)
    n = round(w / 0.16)
    for i in range(n):
        u = ((i + 0.5) / n - 0.5) * w
        if abs(u) > wide / 2:
            m.panel((x + u, h * 0.36, z + d / 2 + 0.006), 0, w / n * 0.8, h * 0.24, FRIEZE)


def stairs(m: Town, x, z, y, h, run, wide, steps=9) -> None:
    """A flight against a wall whose face is at z, with a low wall down each side."""
    for i in range(steps):
        t = (i + 1) / steps
        m.box(x, y, z + run * (1 - t + 0.5 / steps), wide, h * t, run / steps * 1.02, TRIM, bevel=0.004)
    for s in (-1, 1):
        for i in range(3):
            m.box(x + s * (wide / 2 + 0.03), y, z + run * (i + 0.5) / 3, 0.06, h * (1 - i / 3) + 0.045, run / 3, STONE)


def portal(m: Town, x, y, z, w, h, deep, arch, aw, ah, back, frame=0.03, stone=STONE) -> None:
    """A block with a true recess in its front, which is at z."""
    m.bay((x, y, z), 0, w, h, arch, aw, ah, 0, deep * 0.8, stone, back, frame, TRIM, step=True, n=12)
    m.box(x, y, z - deep * 1.4, w, h, deep, stone, bevel=0)
    for s in (-1, 1):
        m.add([(0, 0, 0), (0, 0, -deep), (0, h, -deep), (0, h, 0)], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], stone, at=(x + s * w / 2, y, z))
    m.moulded(rect(w, deep * 1.9), [(0, 0), (0.025, 0.012), (0.025, 0.035), (0, 0.05)], TRIM, at=(x, y + h, z - deep * 0.95), foot=True)


def flood(m: Town, x, z, high, power=26.0) -> None:
    for s in (-1, 1):
        m.floods.append(((x + s * 1.15, 0.06, z + 1.9), (x + s * 0.15, high, z), power))


# --- the great buildings ------------------------------------------------------------------------


def southern_temple(m: Town, plan: dict, painted=False) -> None:
    z = -1.15
    n = round(plan["tall"])
    plinth(m, 0, z + 0.45, 2.7, 3.2, 0.26)
    # The sanctuary, two tall storeys of niches, and the tower standing on it.
    y = 0.26
    facade(m, 0, z, 1.44, 1.44, y, 0.42, plan["arch"], 0.29, (DARK, FRIEZE))
    m.eave(0, y + 0.42, z, 1.44, 1.44, 0.09, TRIM)
    top = storeys(m, 0, z, 1.46, 1.46, y + 0.44, n, 0.44 if n < 8 else 0.4, 0.955 if n > 6 else 0.93, 1.02 / n, plan, painted, crown="dome")
    facade(m, 0, z + 0.95, 0.9, 0.5, y, 0.4, plan["arch"], 0.25, (DARK, FRIEZE), sides=(1, 3))
    m.box(0, y + 0.4, z + 0.95, 0.96, 0.08, 0.56, STONE)
    porch(m, 0, z + 1.52, 1.5, 0.95, y, 0.4, plan, 6, 4)
    # Smaller shrines round the court, and the bull or lamp in front.
    for s in (-1, 1):
        for pz, k in ((z - 0.7, 3), (z + 1.0, 2)):
            m.box(s * 1.92, 0, pz, 0.52, 0.1, 0.52, STONE)
            facade(m, s * 1.92, pz, 0.42, 0.42, 0.1, 0.26, plan["arch"], 0.42, (DARK,))
            storeys(m, s * 1.92, pz, 0.44, 0.44, 0.37, k, 0.2, 0.9, 0.1, plan, painted)
    m.turned([(0.09, 0), (0.09, 0.05), (0.03, 0.08), (0.024, 0.78), (0.06, 0.82), (0.06, 0.86), (0.02, 0.88)], GOLD, at=(0, 0, z + 2.28), sides=16)
    if plan["arch"] == "post":
        victory_arches(m, 1.32)
    flood(m, 0, z + 0.7, min(top, 2.4) * 0.6, 34)


def star_temple(m: Town, plan: dict) -> None:
    """Soapstone on a star-shaped platform, every wall carved in bands from the ground up."""
    z = -0.95

    def star(r, points=16, cut=0.86):
        p = ring(r, points * 2)
        p[1::2] *= cut
        return p

    m.moulded(star(1.62), [(0.05, 0), (0.05, 0.05), (0, 0.08), (0, 0.17), (0.04, 0.2), (0.04, 0.25)], STONE, at=(0, 0, z))
    m.box(0, 0, z + 1.55, 0.6, 0.12, 0.3, TRIM)
    m.box(0, 0, z + 1.75, 0.6, 0.06, 0.2, TRIM)
    for sx, r, h in ((0, 0.74, 1.0), (-1.02, 0.5, 0.72), (1.02, 0.5, 0.72)):
        zz = z - 0.35 if not sx else z - 0.05
        y = 0.25
        for i in range(6):
            m.moulded(star(r), [(0.012, 0), (0.026, 0.012), (0.026, 0.04), (0, 0.05)], FRIEZE if i % 2 else STONE, at=(sx, y, zz), lid=False)
            y += 0.052
        m.moulded(star(r), [(0, 0), (0, h * 0.36), (0.03, h * 0.38), (0.09, h * 0.37), (0.095, h * 0.4), (0.0, h * 0.47)], STONE, at=(sx, y, zz))
        for i in range(16):
            a = (i / 16) * TAU
            # Figures under canopies, one on every point of the star.
            px, pz = sx + math.cos(a) * (r + 0.012), zz + math.sin(a) * (r + 0.012)
            m.figure(px, y + h * 0.02, pz, h * 0.25, math.pi / 2 - a, TRIM, False, 6)
            kudu(m, px, y + h * 0.29, pz, math.pi / 2 - a, 0.08)
        y += h * 0.47
        q = r * 0.92
        for i in range(6 if not sx else 5):
            t = h * 0.155
            m.moulded(star(q), [(0, 0), (0.035, t * 0.2), (0.04, t * 0.45), (0, t * 0.7), (-0.02, t)], TRIM if i % 2 else STONE, at=(sx, y, zz))
            for j in range(16):
                a = j / 16 * TAU
                m.ball(sx + math.cos(a) * q, y + t * 0.75, zz + math.sin(a) * q, 0.022, 0.03, 0.022, TRIM, n=6)
            y += t * 0.95
            q *= 0.83
        m.turned([(q * 0.9, 0), (q * 1.5, 0.03), (q * 1.55, 0.08), (q * 1.05, 0.15), (q * 0.3, 0.19)], TRIM, at=(sx, y, zz), sides=48, wave=lambda a, _: 0.92 + 0.08 * abs(math.cos(a * 8)))
        m.finial(sx, y + 0.17, zz, 0.035)
    porch(m, 0, z + 0.85, 1.5, 0.95, 0.25, 0.46, plan, 7, 4)
    flood(m, 0, z + 0.5, 0.9, 26)


def victory_arches(m: Town, z) -> None:
    """The free-standing gateways that ringed the court at Warangal: paired pillars under a bracketed beam."""
    for s in (-1, 1):
        for e in (-0.09, 0.09):
            m.column(s * 0.62 + e, 0, z, 0.05, 1.0, STONE, 16)
        m.box(s * 0.62, 1.0, z, 0.4, 0.08, 0.2, TRIM)
        m.cut([(0, 0), (0.34, 0.24), (0.34, 0.3), (0, 0.3)], 0.08, STONE, at=(s * 0.7, 0.98, z + 0.04), turn=0 if s > 0 else math.pi)
        m.cut([(0, 0), (0.22, 0.24), (0.22, 0.3), (0, 0.3)], 0.08, STONE, at=(s * 0.54, 0.98, z + 0.04), turn=math.pi if s > 0 else 0)
        cupola(m, s * 0.8, 1.42, z, 0.24)
        m.lamps.append((s * 0.62, 0.6, z + 0.1))
    m.box(0, 1.28, z, 2.2, 0.13, 0.17, STONE)
    m.panel((0, 1.3, z + 0.088), 0, 2.1, 0.09, FRIEZE)
    m.box(0, 1.41, z, 2.1, 0.03, 0.2, TRIM)
    for i in range(5):
        kudu(m, (i / 4 - 0.5) * 0.9, 1.44, z + 0.03, 0, 0.17)


def northern_temple(m: Town, plan: dict) -> None:
    z = -1.0
    plinth(m, 0, z + 0.35, 2.7, 2.9, 0.28)
    y = 0.28
    facade(m, 0, z, 1.24, 1.24, y, 0.5, "post", 0.41, (FRIEZE, DARK))
    m.eave(0, y + 0.52, z, 1.24, 1.24, 0.08, TRIM)
    spire(m, 0, z, 1.24, y + 0.54, plan["tall"] * 1.45)
    porch(m, 0, z + 1.12, 1.15, 0.8, y, 0.42, plan, 4, 3, "steps")
    for sx in (-1, 1):
        for zz in (z - 0.75, z + 1.45):
            m.box(sx * 1.05, 0.28, zz, 0.46, 0.26, 0.46, STONE)
            kudu(m, sx * 1.05, 0.33, zz + 0.23, 0, 0.18)
            spire(m, sx * 1.05, zz, 0.4, 0.54, 0.62, courses=9)
    flood(m, 0, z + 0.6, 1.3, 32)


def railing(m: Town, x, z, r, h, gaps=4, posts=72) -> None:
    for i in range(posts):
        a = (i + 0.5) / posts * TAU
        if gaps and abs(math.sin(a * 2)) < 0.17:
            continue
        m.box(x + math.cos(a) * r, 0, z + math.sin(a) * r, 0.035, h, 0.05, STONE, -a, bevel=0.004)
        for k in (0.26, 0.5, 0.74):
            b = a + TAU / posts / 2
            m.box(x + math.cos(b) * r, h * k, z + math.sin(b) * r, 0.022, h * 0.13, TAU * r / posts * 0.7, STONE, -b, bevel=0)
        m.box(x + math.cos(a) * r, h, z + math.sin(a) * r, 0.06, h * 0.16, TAU * r / posts * 1.06, TRIM, -a, bevel=0.006)


def torana(m: Town, x, z, turn, s) -> None:
    """Two posts and three curling beams, the gateway of a great stupa."""
    c, sn = math.cos(turn), math.sin(turn)

    def at(px, pz=0.0):
        return x + px * c + pz * sn, z - px * sn + pz * c

    for side in (-1, 1):
        px, pz = at(side * 0.5 * s)
        m.box(px, 0, pz, 0.13 * s, 1.18 * s, 0.13 * s, TRIM, turn)
        for k in range(4):
            m.panel((*at(side * 0.5 * s, 0.067 * s)[:1], (0.08 + k * 0.27) * s, at(side * 0.5 * s, 0.067 * s)[1]), turn, 0.1 * s, 0.23 * s, FRIEZE)
        for e in (-1, 1):
            q = at(side * 0.5 * s + e * 0.07 * s, 0)
            m.ball(q[0], 1.24 * s, q[1], 0.075 * s, 0.085 * s, 0.06 * s, STONE, turn, 10)
        m.box(px, 1.18 * s, pz, 0.24 * s, 0.05 * s, 0.17 * s, TRIM, turn)
    for i in range(3):
        y = (1.36 + i * 0.3) * s
        wide = (1.62 - i * 0.12) * s
        n = 14
        loops = []
        for j in range(n + 1):
            u = 0.5 - j / n
            lift = 0.05 * s * (1 - (2 * u) ** 2)
            half = 0.055 * s
            loops.append(np.array([(u * wide, y + lift - half * 1.25, -half), (u * wide, y + lift - half * 1.25, half), (u * wide, y + lift + half * 1.25, half), (u * wide, y + lift + half * 1.25, -half)])[::-1])
        m.loft(loops, TRIM, at=(x, 0, z), turn=turn, foot=True)
        m.panel((*at(0, 0.058 * s)[:1], y + 0.0 * s, at(0, 0.058 * s)[1]), turn, wide * 0.7, 0.085 * s, FRIEZE)
        for e in (-1, 1):
            px, pz = at(e * wide / 2)
            line = [(0.095 * s * k, dy * s) for k, dy in ((1, -0.06), (1, -0.05), (1, 0.05), (1, 0.06))]
            disc = np.array([(math.cos(a) * line[0][0], math.sin(a) * line[0][0]) for a in np.linspace(0, TAU, 20, endpoint=False)])
            m.cut([tuple(p) for p in disc], 0.13 * s, TRIM, at=(px + sn * 0.065 * s, y, pz + c * 0.065 * s), turn=turn)
            m.cut([tuple(p * 0.5) for p in disc], 0.012 * s, STONE, at=(px + sn * 0.077 * s, y, pz + c * 0.077 * s), turn=turn)
        if i < 2:
            for k in (-0.5, -0.17, 0.17, 0.5):
                px, pz = at(k * s)
                m.box(px, y + 0.09 * s, pz, 0.05 * s if abs(k) < 0.4 else 0.12 * s, 0.16 * s, 0.08 * s, STONE, turn, bevel=0.004)
    top = 1.36 * s + 0.6 * s + 0.12 * s
    m.box(x, top, z, 0.16 * s, 0.05 * s, 0.12 * s, TRIM, turn)
    wheel = [(math.cos(a) * 0.12 * s, 0.17 * s + math.sin(a) * 0.12 * s) for a in np.linspace(0, TAU, 24, endpoint=False)]
    m.cut(wheel, 0.05 * s, GOLD, at=(x + sn * 0.025 * s, top, z + c * 0.025 * s), turn=turn)
    for e in (-1, 1):
        px, pz = at(e * 0.42 * s)
        m.finial(px, top - 0.05 * s, pz, 0.05 * s, TRIM)


def parasols(m: Town, x, y, z, s, n) -> None:
    m.turned([(0.02 * s, 0), (0.018 * s, (0.24 + n * 0.17) * s)], TRIM, at=(x, y, z), sides=10)
    for i in range(n):
        r = (0.3 - i * 0.2 / max(n, 3)) * s
        m.turned([(r, 0), (r * 1.02, 0.015 * s), (r * 0.8, 0.05 * s), (r * 0.3, 0.075 * s), (0.02 * s, 0.08 * s)], GOLD, at=(x, y + (0.18 + i * 0.165) * s, z), sides=36, foot=True)
    m.finial(x, y + (0.24 + n * 0.17) * s, z, 0.03 * s)


def stupa(m: Town, plan: dict, tall: float) -> None:
    z = -0.75
    if tall > 1.6:
        # The Gandharan kind: a small dome lifted on square storeys of pillars, under a mast of parasols.
        y, w = 0.0, 2.6
        plinth(m, 0, z, w + 0.3, w + 0.3, 0.2, 5, 0.7)
        y = 0.2
        for i in range(3):
            h = 0.5 - i * 0.06
            facade(m, 0, z, w, w, y, h, ("scallop", "horseshoe", "horseshoe")[i], 0.3, (DARK, GLOW, DARK), wide=0.56, high=0.62, sill=0.1)
            m.moulded(rect(w, w), [(0, y + h), (0.05, y + h + 0.02), (0.05, y + h + 0.05), (0, y + h + 0.07), (0, y + h + 0.1)], TRIM, at=(0, 0, z))
            y += h + 0.1
            w -= 0.62
        stairs(m, 0, z + 1.3, 0.2, 0.55, 0.5, 0.5, 9)
        stairs(m, 0, z + 0.99, 0.8, 0.5, 0.3, 0.34, 8)
        r = 0.62
        m.turned([(r, 0), (r * 1.05, 0.04), (r * 1.05, 0.1), (r, 0.14), (r, 0.36), (r * 1.05, 0.38), (r * 1.05, 0.44)], STONE, at=(0, y, z), sides=56)
        for i in range(16):
            a = i / 16 * TAU
            m.bay((math.cos(a) * (r + 0.012), y + 0.14, z + math.sin(a) * (r + 0.012)), math.pi / 2 - a, 0.2, 0.21, "horseshoe", 0.12, 0.17, 0.01, 0.03, STONE, GLOW, 0.012, TRIM, n=4)
        top = y + 0.44
    else:
        r = 1.3
        m.turned([(1.78, 0), (1.78, 0.04), (1.72, 0.06), (1.72, 0.2), (1.76, 0.22), (1.76, 0.26), (1.5, 0.26)], TRIM, at=(0, 0, z), sides=80)
        n = 56
        for i in range(n):
            a = i / n * TAU
            m.panel((math.cos(a) * 1.726, 0.07, z + math.sin(a) * 1.726), math.pi / 2 - a, 0.15, 0.12, FRIEZE)
        m.turned([(r * 1.12, 0.26), (r * 1.12, 0.5), (r * 1.15, 0.52), (r * 1.15, 0.56), (r * 1.04, 0.57)], STONE, at=(0, 0, z), sides=80)
        top = 0.57
        railing(m, 0, z, 2.12, 0.34)
        for i in range(4):
            a = i * math.pi / 2
            torana(m, math.sin(a) * 2.2, z + math.cos(a) * 2.2, a, 0.62)
    dome = [(r * 1.0, 0)] + [(r * math.cos(a) * 1.01, r * 0.9 * math.sin(a)) for a in np.linspace(0.03, math.pi * 0.46, 18)]
    m.turned([(max(0.12, q), h) for q, h in dome], ROOF, at=(0, top, z), sides=88)
    n = 40
    for i in range(n if tall < 1.6 else 20):
        # Garlands hung in loops round the dome.
        k = n if tall < 1.6 else 20
        for e in np.linspace(0, 1, 6)[:-1]:
            a = (i + e) / k * TAU
            y = 0.34 * r - 0.06 * r * math.sin(e * math.pi)
            q = r * 1.015 * math.cos(math.asin(min(0.99, y / (r * 0.9))))
            m.ball(math.cos(a) * q, top + y, z + math.sin(a) * q, 0.016, 0.016, 0.016, CLOTH_B if i % 2 else CLOTH_A, n=5)
    peak = top + r * 0.88
    s = 0.9 if tall < 1.6 else 0.62
    m.box(0, peak, z, 0.44 * s, 0.24 * s, 0.44 * s, TRIM)
    m.panel((0, peak + 0.04 * s, z + 0.222 * s), 0, 0.38 * s, 0.16 * s, FRIEZE)
    m.box(0, peak + 0.24 * s, z, 0.54 * s, 0.05 * s, 0.54 * s, TRIM)
    parasols(m, 0, peak + 0.29 * s, z, s, 3 if tall < 1.6 else 7)
    if tall < 1.6:
        # The free-standing pillar with its lions.
        x, zz = 1.95, 1.2
        m.turned([(0.1, 0), (0.1, 0.05), (0.062, 0.07), (0.046, 1.7)], MARBLE, at=(x, 0, zz), sides=28)
        m.turned([(0.05, 0), (0.09, 0.05), (0.094, 0.12), (0.06, 0.16), (0.1, 0.17), (0.1, 0.22)], MARBLE, at=(x, 1.7, zz), sides=28, wave=lambda a, _: 0.93 + 0.07 * abs(math.cos(a * 8)))
        for i in range(4):
            a = i * math.pi / 2
            m.ball(x + math.sin(a) * 0.045, 1.99, zz + math.cos(a) * 0.045, 0.045, 0.075, 0.05, MARBLE, a, 8)
            m.ball(x + math.sin(a) * 0.07, 2.07, zz + math.cos(a) * 0.07, 0.036, 0.042, 0.04, MARBLE, a, 8)
    flood(m, 0, z + 0.4, 1.2, 34)


def marble_tomb(m: Town, plan: dict) -> None:
    """The Mughal kind: white marble on a high platform, a deep arch in every front, a swelling dome, four minarets."""
    z = -1.0
    m.moulded(rect(3.5, 3.1), [(0.03, 0), (0.03, 0.03), (0, 0.05), (0, 0.24), (0.03, 0.26), (0.03, 0.29)], MARBLE, at=(0, 0, z))
    for i in range(22):
        m.bay((((i + 0.5) / 22 - 0.5) * 3.5, 0.05, z + 1.555), 0, 0.15, 0.18, "pointed", 0.1, 0.13, 0.015, 0.02, MARBLE, MARBLE, n=4)
    m.box(0, 0, z + 1.66, 0.5, 0.15, 0.2, MARBLE)
    y, w, h = 0.29, 1.86, 1.0
    for i in range(4):
        def at(u, up, out=0.0, i=i):
            px, pz, _ = on_side(0, z, w, w, i, u, out)
            return px, y + up, pz

        t = i * math.pi / 2
        m.bay(at(0, 0, 0.04), t, 0.76, h * 1.2, "pointed", 0.5, h * 0.9, 0, 0.26, MARBLE, FRIEZE, 0.035, FRIEZE, step=True, n=12)
        m.bay(at(0, 0, -0.2), t, 0.54, h * 0.62, "pointed", 0.26, h * 0.46, 0, 0.08, MARBLE, GLOW, 0.02, FRIEZE)
        for s in (-1, 1):
            m.cut([(-0.02, 0), (0.02, 0), (0.02, h * 1.2), (-0.02, h * 1.2)], 0.05, MARBLE, at=at(s * 0.38, 0, 0.045), turn=t)
            m.turned([(0.022, 0), (0.018, h * 1.32)], MARBLE, at=at(s * 0.4, 0, 0.03), sides=10)
            m.finial(*at(s * 0.4, h * 1.32, 0.03), 0.018)
            for f in range(2):
                m.bay(at(s * 0.655, f * h / 2), t, 0.55, h / 2, "pointed", 0.27, h * 0.38, h * 0.03, 0.12, MARBLE, JALI if f else GLOW, 0.022, FRIEZE, step=True, n=8)
            m.lamps.append(at(s * 0.3, 0.12, 0.12))
        m.panel(at(0, h * 1.08, 0.046), t, 0.66, h * 0.07, FRIEZE)
        m.merlons(*[v for k in (-0.36, 0.36) for v in (at(k, 0, 0.02)[0], at(k, 0, 0.02)[2])], y + h * 1.2, 0.055, MARBLE)
    m.moulded(rect(w, w), [(0, y + h), (0.025, y + h + 0.01), (0.025, y + h + 0.03), (0, y + h + 0.04), (0, y + h + 0.1)], MARBLE, at=(0, 0, z))
    top = y + h + 0.1
    m.turned([(0.6, 0), (0.6, 0.3), (0.64, 0.32), (0.64, 0.36), (0.58, 0.38)], MARBLE, at=(0, top, z), sides=64)
    m.turned([(0.606, 0.2), (0.606, 0.28)], FRIEZE, at=(0, top, z), sides=64, lid=False)
    m.dome(0, top + 0.36, z, 0.62, MARBLE, "bulb", sides=72, top=0.13)
    for a in (-1, 1):
        for b in (-1, 1):
            m.kiosk(a * 0.62, top - 0.02, z + b * 0.62, 0.38, MARBLE, MARBLE, 8, "bulb", "scallop")
            mx, mz = a * 1.6, z + b * 1.4
            m.turned([(0.13, 0), (0.13, 0.06), (0.1, 0.08), (0.094, 0.56), (0.13, 0.58), (0.13, 0.61), (0.092, 0.62), (0.084, 1.12), (0.12, 1.14), (0.12, 1.17), (0.08, 1.18), (0.074, 1.66), (0.11, 1.69), (0.11, 1.72)], MARBLE, at=(mx, 0.26, mz), sides=32)
            m.kiosk(mx, 1.96, mz, 0.2, MARBLE, MARBLE, 8, "bulb", "scallop")
    flood(m, 0, z + 0.7, 1.2, 26)
    m.floods.append(((0, 0.4, z + 2.3), (0, 1.6, z), 18.0))


def golden_shrine(m: Town, plan: dict) -> None:
    """White marble below and gold above, standing in its own water at the end of a causeway."""
    z = -0.75
    for s in (-1, 1):
        m.box(s * 2.18, 0, z, 0.24, 0.07, 3.5, MARBLE)
    for zz in (z - 1.72, z + 1.72):
        m.box(0, 0, zz, 4.6, 0.07, 0.24, MARBLE)
    m.add([(-2.1, 0.035, 1.66), (2.1, 0.035, 1.66), (2.1, 0.035, -1.66), (-2.1, 0.035, -1.66)], [[0, 1, 2, 3]], WATER, at=(0, 0, z), tone=128)
    m.box(0, 0, z + 1.25, 0.34, 0.1, 0.95, MARBLE)
    for i in range(9):
        for s in (-1, 1):
            zz = z + 0.8 + i * 0.11
            m.turned([(0.009, 0), (0.009, 0.1)], GOLD, at=(s * 0.16, 0.1, zz), sides=6)
            if i % 2 == 0:
                m.lamps.append((s * 0.16, 0.22, zz))
    m.moulded(rect(1.75, 1.75), [(0, 0), (0, 0.09), (0.02, 0.1), (0.02, 0.13)], MARBLE, at=(0, 0, z))
    y = 0.13
    facade(m, 0, z, 1.24, 1.24, y, 0.42, "scallop", 0.31, (GLOW, FRIEZE, GLOW, FRIEZE), MARBLE, GOLD, 0.02, 0.76, 0.62)
    m.moulded(rect(1.24, 1.24), [(0, 0.42), (0.05, 0.43), (0.05, 0.46), (0, 0.48)], GOLD, at=(0, y, z))
    facade(m, 0, z, 1.24, 1.24, y + 0.48, 0.36, "scallop", 0.248, (GLOW, JALI, GLOW), GOLD, GOLD, 0.06, 0.72, 0.6)
    m.eave(0, y + 0.86, z, 1.24, 1.24, 0.12, GOLD, 8)
    top = y + 0.86
    m.moulded(rect(1.24, 1.24), [(0, 0), (0, 0.1), (0.02, 0.11), (0.02, 0.13)], GOLD, at=(0, top, z))
    m.merlon_ring(0, top + 0.13, z, 1.22, 1.22, 0.06, GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            m.kiosk(a * 0.52, top + 0.12, z + b * 0.52, 0.24, GOLD, GOLD, 4, "bulb", "scallop", ribs=12)
        for i in range(5):
            u = (i / 4 - 0.5) * 0.66
            m.dome(u, top + 0.13, z + a * 0.56, 0.055, GOLD, "bulb", sides=14)
            m.dome(a * 0.56, top + 0.13, z + u, 0.055, GOLD, "bulb", sides=14)
    facade(m, 0, z, 0.66, 0.66, top + 0.13, 0.24, "scallop", 0.22, (GLOW,), GOLD, GOLD, 0.06, 0.74, 0.6)
    m.eave(0, top + 0.38, z, 0.66, 0.66, 0.07, GOLD)
    m.petals(0, top + 0.4, z, 0.3, 20, 0.09, GOLD, 0.7)
    m.dome(0, top + 0.41, z, 0.36, GOLD, "bulb", ribs=24, sides=64, top=0.13)
    flood(m, 0, z + 0.5, 0.7, 16)
    for s in (-1, 1):
        for i in range(8):
            m.lamps.append((s * 2.06, 0.13, z - 1.5 + i * 0.43))


def crag(m: Town, x, z, w, d, h, seed_shift=0.0, mat=ROCK) -> None:
    """A rock standing up out of the plain."""
    r = m.rng
    n = 64
    ridges = [(r.uniform(0.02, 0.09), r.randint(3, 13), r.random() * TAU) for _ in range(6)]
    loops = []
    for t, k in ((0, 1.2), (0.12, 1.12), (0.3, 1.07), (0.5, 1.04), (0.72, 1.02), (0.9, 1.0), (1.0, 0.97)):
        row = []
        for i in range(n):
            a = i / n * TAU
            # A rounded rectangle, broken by gullies that open towards the foot.
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
            rough = sum(g * math.sin(a * f + p + t * 1.7) for g, f, p in ridges) * (1.25 - t)
            e = q * (k + rough * 0.75)
            row.append((c * e * w / 2, h * t + (r.uniform(-0.02, 0.02) if 0 < t < 1 else 0), s * e * d / 2))
        loops.append(np.array(row))
    m.loft(loops, mat, at=(x, 0, z), tone=120)


def ramparts(m: Town, x, z, w, d, y, h, crown, stone=STONE) -> None:
    m.moulded(rect(w, d), [(0.05, 0), (0.02, h * 0.7), (0.035, h * 0.74), (0.035, h * 0.8), (0.01, h * 0.84), (0.01, h)], stone, at=(x, y, z), lid=True)
    m.merlon_ring(x, y + h, z, w - 0.02, d - 0.02, 0.09, stone, crown)
    for i in range(4):
        long = w if i % 2 == 0 else d
        n = 4 if long > 2.4 else 3
        for j in range(n + (i % 2 == 0)):
            u = (j / n - 0.5) * long
            px, pz, _ = on_side(x, z, w, d, i, u, 0.02)
            r = 0.17
            m.turned([(r * 1.3, -0.5), (r * 1.2, -0.1), (r * 1.08, h * 0.6), (r * 1.16, h * 0.7), (r * 1.16, h * 0.78), (r, h * 0.84), (r, h * 1.12)], stone, at=(px, y, pz), sides=24)
            for e in range(8):
                a = e / 8 * TAU
                m.merlons(px + math.cos(a + 0.3) * r * 0.9, pz + math.sin(a + 0.3) * r * 0.9, px + math.cos(a - 0.3) * r * 0.9, pz + math.sin(a - 0.3) * r * 0.9, y + h * 1.12, 0.085, stone, crown, 0.04)
            if i == 0:
                m.lamps.append((px, y + h * 0.7, pz + r + 0.05))


def palace(m: Town, x, z, w, d, y, h, plan, floors=2, kiosks=5, stone=TRIM, frame=STONE, shape="low", arch="scallop") -> float:
    """Rows of cusped arches, hanging balconies, and pavilions along the roof."""
    for f in range(floors):
        facade(m, x, z, w, d, y, h, arch, 0.21, (GLOW, DARK, JALI) if f else (DARK, GLOW), stone, frame, 0.05, 0.74, 0.62)
        m.eave(x, y + h + 0.01, z, w, d, 0.09, frame)
        for s in (-1, 0, 1):
            px = x + s * w * 0.32
            if f and s:
                pz = z + d / 2 + 0.05
                m.moulded(rect(0.2, 0.14), [(-0.05, -0.08), (0, -0.01), (0, 0.02)], frame, at=(px, y + 0.06, pz))
                m.bay((px, y + 0.08, pz + 0.07), 0, 0.2, 0.2, "scallop", 0.12, 0.15, 0.01, 0.05, stone, GLOW, 0.01, frame, n=4)
                for e in (-1, 1):
                    m.box(px + e * 0.085, y + 0.08, pz, 0.03, 0.2, 0.14, stone, bevel=0)
                m.dome(px, y + 0.28, pz, 0.12, ROOF, "low", sides=20)
        y += h + 0.03
        w, d = w * 0.94, d * 0.9
    m.moulded(rect(w, d), [(0, 0), (0, 0.06), (0.02, 0.07), (0.02, 0.1)], stone, at=(x, y, z))
    for i in range(kiosks):
        u = i / (kiosks - 1) - 0.5
        big = abs(u) < 0.01
        m.kiosk(x + u * w * 0.9, y + 0.09, z + (0 if big else d * 0.32), 0.46 if big else 0.25, stone, ROOF, 8 if big else 4, shape, "scallop", ribs=0)
    return y


def hill_fort(m: Town, plan: dict, crown="round") -> None:
    z = -1.15
    crag(m, 0, z, 4.5, 3.1, 0.55)
    ramparts(m, 0, z, 4.1, 2.75, 0.5, 0.34, crown)
    crag_top = 0.84
    ramparts(m, 0.1, z - 0.15, 3.0, 1.9, crag_top, 0.42, crown)
    y = crag_top + 0.42
    if plan.get("tall"):
        palace(m, -0.35, z - 0.15, 1.7, 0.9, y, 0.32, plan, 2, 5)
        tower_of_victory(m, 1.05, z + 0.1, y - 0.02)
    else:
        # The Maratha court: tiled roofs on carved posts, behind dark basalt.
        timber_hall(m, 0, z - 0.2, 1.9, 1.05, y, 2, plan, 0.3)
        for s in (-1, 1):
            m.house(s * 1.15, z - 0.35, 0, "tile")
        m.flag(1.25, y + 0.05, z + 0.55, 0.95, CLOTH_B)
    # The road climbs across the front of the rock.
    for i in range(16):
        t = i / 15
        m.box(1.75 - t * 2.1, 0, z + 1.6 + (1 - t) * 0.2, 0.15, 0.03 + t * 0.52, 0.28, STONE, bevel=0.022)
        m.box(1.75 - t * 2.1, 0.03 + t * 0.52, z + 1.73 + (1 - t) * 0.2, 0.15, 0.06, 0.03, TRIM, bevel=0.003)
    for i in range(14):
        a = m.rng.random() * TAU
        m.tree(math.cos(a) * 2.5, z + math.sin(a) * 1.75, m.rng.uniform(0.5, 0.8), 70)
    flood(m, 0, z + 1.1, 1.2, 34)


def tower_of_victory(m: Town, x, z, y) -> None:
    """Nine storeys, wider again at the top, balconied on every side."""
    w = 0.42
    m.moulded(rect(w + 0.24, w + 0.24), [(0, 0), (0, 0.09), (-0.03, 0.11)], STONE, at=(x, y, z))
    y += 0.1
    for i in range(8):
        h = 0.24 if i else 0.3
        k = w * (1 - 0.035 * i) if i < 6 else w * (0.78 + (i - 5) * 0.09)
        facade(m, x, z, k, k, y, h, "pointed", k / 3, (DARK, JALI, DARK) if i % 2 else (FRIEZE, GLOW, FRIEZE), STONE, TRIM, 0.12, 0.66, 0.56, depth=0.025)
        m.moulded(rect(k, k), [(0, 0), (0.05, 0.015), (0.05, 0.035), (0, 0.045)], TRIM, at=(x, y + h, z))
        for side in range(4):
            px, pz, t = on_side(x, z, k, k, side, 0, 0.035)
            m.box(px, y + h * 0.1, pz, k * 0.36, h * 0.14, 0.07, TRIM, t, bevel=0.004)
        y += h + 0.045
    m.dome(x, y, z, w * 0.46, ROOF, "low", ribs=12, sides=30)


def terrace_monastery(m: Town, plan: dict) -> None:
    """Brick terraces on a cross, faced with rows of clay plaques, inside a square of cells."""
    z = -0.85

    def cross(a, b):
        return np.array([(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)], float)

    y = 0.0
    for i, (a, b, h) in enumerate(((1.62, 0.92, 0.42), (1.24, 0.72, 0.4), (0.86, 0.54, 0.38))):
        p = cross(a, b)
        m.moulded(p, [(0.05, 0), (0.05, h * 0.12), (0.01, h * 0.16), (0, h * 0.3), (0, h * 0.62), (0.03, h * 0.68), (0.03, h * 0.76), (0.01, h * 0.8), (0.05, h * 0.9), (0.05, h * 0.96), (0, h)], STONE, at=(0, y, z))
        for j in range(12):
            u, v = p[j], p[(j + 1) % 12]
            long = float(np.hypot(*(v - u)))
            n = max(1, round(long / 0.13))
            turn = math.atan2(-(v[1] - u[1]), v[0] - u[0]) + math.pi
            nx, nz = math.sin(turn), math.cos(turn)
            for q in range(n):
                c = u + (v - u) * (q + 0.5) / n
                m.panel((c[0] + nx * 0.006, y + h * 0.32, z + c[1] + nz * 0.006), turn, long / n * 0.82, h * 0.27, FRIEZE)
        y += h
        for s in (-1, 1):
            m.lamps += [(s * b * 0.8, y + 0.08, z + a * 0.92), (s * a * 0.92, y + 0.08, z + b * 0.8)]
    for a, y0, h in ((1.62, 0, 0.42), (1.24, 0.42, 0.4), (0.86, 0.82, 0.38)):
        stairs(m, 0, z + a + 0.02, y0, h, 0.34, 0.36, 7)
    facade(m, 0, z, 0.86, 0.86, y, 0.38, "horseshoe", 0.29, (DARK, FRIEZE, DARK))
    m.eave(0, y + 0.4, z, 0.86, 0.86, 0.07, TRIM)
    spire(m, 0, z, 0.8, y + 0.42, 0.95, courses=14)
    for px, pz in ((1.4, 0), (-1.4, 0), (0, -1.4)):
        yy = 0.42 if abs(px) + abs(pz) > 1.2 else 0.82
        m.turned([(0.2, 0), (0.2, 0.08), (0.17, 0.1), (0.17, 0.14)], TRIM, at=(px, yy, z + pz), sides=28)
        m.dome(px, yy + 0.13, z + pz, 0.16, ROOF, "half", sides=28)
    # Cells for the monks, all round.
    for s in (-1, 1):
        for i in range(12):
            zz = z - 1.6 + i * 0.28
            m.bay((s * 2.12, 0, zz), -s * math.pi / 2, 0.28, 0.32, "horseshoe", 0.11, 0.2, 0, 0.05, STONE, GLOW if i % 3 == 0 else DARK, 0.014, TRIM, n=5)
        m.box(s * 2.23, 0, z - 0.06, 0.2, 0.32, 3.36, STONE)
        m.moulded(rect(0.3, 3.44), [(0, 0.32), (0.04, 0.33), (0.04, 0.35), (0, 0.38)], TRIM, at=(s * 2.22, 0, z - 0.06))
    flood(m, 0, z + 0.7, 1.0, 26)


def timber_hall(m: Town, x, z, w, d, y, floors, plan, h=0.42, roof=TILE, pitch=0.42) -> float:
    """Carved posts and plastered walls under broad roofs, one above another."""
    for f in range(floors):
        k = 1 - f * 0.3
        ww, dd = w * k, d * k
        facade(m, x, z, ww * 0.82, dd * 0.76, y, h, "post", 0.24, (GLOW, WOOD, GLOW), PLASTER, WOOD, 0.1, 0.62, 0.6)
        n = max(3, round(ww / 0.26))
        for i in range(n + 1):
            for s in (-1, 1):
                px = x + (i / n - 0.5) * ww
                m.column(px, y, z + s * dd / 2, 0.022, h, WOOD, 8)
                if s > 0 and i % 2 == 1:
                    m.lamps.append((px, y + h * 0.6, z + dd * 0.45))
        for s in (-1, 1):
            m.box(x, y + h * 0.94, z + s * dd / 2, ww * 1.04, h * 0.08, 0.04, WOOD)
            m.box(x, y + h * 0.16, z + s * dd / 2, ww, 0.018, 0.018, WOOD, bevel=0)
        rise = pitch * k
        m.roof(x, y + h, z, ww * 1.3, dd * 1.52, rise, roof, hip=0.26, tone=120 + f * 12, rows=8)
        # The gable set into the hip, with its fan of slats.
        for s in (-1, 1):
            gx = x + s * ww * 0.5
            m.cut([(-dd * 0.24, 0), (dd * 0.24, 0), (0, rise * 0.5)], 0.03, WOOD, at=(gx + s * 0.01, y + h + rise * 0.47, z), turn=s * math.pi / 2)
            m.finial(x + s * ww * 0.47, y + h + rise, z, 0.022)
        y += h + rise * 0.5
    return y


def timber_palace(m: Town, plan: dict, name: str) -> None:
    z = -0.95
    if name == "ahom-kingdom":
        # The royal pavilion for watching the games: two storeys of arches under a roof like an upturned boat.
        plinth(m, 0, z, 2.7, 1.7, 0.14, 4, 0.7)
        y = 0.14

        def oval(k):
            return np.array([(math.cos(a) * 1.18 * k * (1 + 0.12 * abs(math.cos(a)) ** 3), math.sin(a) * 0.66 * k) for a in np.linspace(0, TAU, 48, endpoint=False)])

        for f, k in enumerate((1.0, 0.94)):
            p = oval(k)
            h = 0.46
            for j in range(0, 48, 2):
                u, v = p[j], p[(j + 2) % 48]
                c = (u + v) / 2
                turn = math.atan2(-(v[1] - u[1]), v[0] - u[0]) + math.pi
                m.bay((c[0], y, z + c[1]), turn, float(np.hypot(*(v - u))) * 1.01, h, "scallop", float(np.hypot(*(v - u))) * 0.64, h * 0.74, 0.02 if f else 0, 0.07, STONE, GLOW if (j // 2 + f) % 2 else DARK, 0.016, TRIM, n=6)
            m.moulded(p, [(0, h), (0.07, h + 0.01), (0.07, h + 0.035), (0, h + 0.05)], TRIM, at=(0, y, z))
            y += h + 0.05
        loops = []
        for u in np.linspace(0, math.pi / 2, 14):
            t, k = math.sin(u) ** 0.9, math.cos(u)
            loops.append(np.array([(px * (0.35 + 0.72 * k), 0.66 * t + 0.10 * abs(px / 1.3) ** 2.5 * (1 - t), pz * 1.12 * max(0.02, k)) for px, pz in oval(1.0)]))
        m.loft(loops, TRUNK, at=(0, y - 0.07, z), foot=True, tone=150)
        for s in (-1, 0, 1):
            m.finial(s * 0.36, y + 0.6, z, 0.04 if s else 0.055)
        for s in (-1, 1):
            timber_hall(m, s * 1.85, z + 0.55, 0.95, 0.85, 0.05, 1, plan, 0.3, TRUNK, 0.36)
        flood(m, 0, z + 0.4, 0.8, 26)
        return
    if name == "mahajanapadas":
        # A great assembly hall of timber, thatched, in a town that still built in wood and earth.
        plinth(m, 0, z, 3.0, 2.0, 0.16, 4, 0.7)
        y = 0.16
        for i in range(9):
            for s in (-1, 1):
                m.column((i / 8 - 0.5) * 2.5, y, z + s * 0.8, 0.04, 0.6, WOOD, 12)
                if s > 0 and i % 2:
                    m.lamps.append(((i / 8 - 0.5) * 2.5, y + 0.36, z + 0.74))
        facade(m, 0, z, 2.3, 1.25, y, 0.58, "horseshoe", 0.29, (GLOW, DARK), PLASTER_B, WOOD, 0.08, 0.66, 0.6)
        m.box(0, y + 0.58, z, 2.7, 0.06, 1.8, WOOD)
        barrel(m, 0, y + 0.62, z, 2.8, 1.75, 0.78, TRUNK, pots=9, ribs=18)
        for i in range(5):
            kudu(m, (i / 4 - 0.5) * 2.0, y + 0.72, z + 0.98, 0, 0.32, WOOD)
        for s in (-1, 1):
            for zz in (z + 1.35, z - 0.9):
                m.turned([(0.34, 0), (0.33, 0.34), (0.36, 0.36)], PLASTER_B, at=(s * 1.95, 0, zz), sides=28)
                m.turned([(0.46, 0.32), (0.44, 0.36), (0.3, 0.6), (0.1, 0.78), (0.01, 0.8)], TRUNK, at=(s * 1.95, 0, zz), sides=28)
                m.finial(s * 1.95, 0.78, zz, 0.025)
        flood(m, 0, z + 0.5, 0.8, 26)
        return
    plinth(m, 0, z, 3.0, 2.1, 0.16, 4, 0.7)
    top = timber_hall(m, 0, z, 2.4, 1.6, 0.16, 3, plan)
    m.finial(0, top + 0.12, z, 0.03)
    for s in (-1, 1):
        timber_hall(m, s * 1.95, z + 0.85, 0.85, 0.95, 0.05, 1, plan, 0.3)
        m.turned([(0.12, 0), (0.12, 0.06), (0.03, 0.08), (0.024, 0.8)], GOLD, at=(s * 0.55, 0, z + 1.6), sides=16)
        for i in range(5):
            m.turned([(0.02, 0), (0.12 - i * 0.015, 0.012), (0.12 - i * 0.015, 0.02), (0.02, 0.026)], GOLD, at=(s * 0.55, 0.22 + i * 0.13, z + 1.6), sides=20)
            m.lamps.append((s * 0.55 + 0.08, 0.27 + i * 0.13, z + 1.65))
    flood(m, 0, z + 0.6, 0.9, 26)


def lake_palace(m: Town, plan: dict, name: str) -> None:
    """Amber's terraces of courts, and Mysore's long front of arches under domes."""
    z = -1.0
    if name == "mysore-kingdom":
        plinth(m, 0, z, 3.9, 1.7, 0.16, 4, 0.8)
        for f in range(2):
            facade(m, 0, z, 3.4 - f * 0.3, 1.2, 0.16 + f * 0.46, 0.42, "scallop", 0.24, (GLOW, DARK) if f == 0 else (GLOW, JALI), STONE, TRIM, 0.02, 0.78, 0.66)
            m.eave(0, 0.6 + f * 0.46, z, 3.4 - f * 0.3, 1.2, 0.09, TRIM)
        y = 1.1
        m.moulded(rect(3.1, 1.2), [(0, 0), (0, 0.08), (0.02, 0.09), (0.02, 0.12)], TRIM, at=(0, y, z))
        portal(m, 0, 0.16, z + 0.8, 0.84, 1.3, 0.14, "scallop", 0.46, 1.0, GLOW)
        for s in (-1, 1):
            m.turned([(0.05, 0), (0.05, 0.06), (0.036, 0.08), (0.032, 1.4), (0.045, 1.42), (0.045, 1.46)], TRIM, at=(s * 0.44, 0.16, z + 0.78), sides=16)
            m.dome(s * 0.44, 1.62, z + 0.78, 0.06, ROOF, "onion", sides=16)
        for x, s in ((0, 0.72), (-1.38, 0.44), (1.38, 0.44), (-0.72, 0.36), (0.72, 0.36)):
            m.kiosk(x, y + 0.1 + (0.3 if not x else 0), z + (0.1 if not x else 0.25), s, TRIM, ROOF, 8, "onion", "scallop")
        flood(m, 0, z + 0.7, 0.9, 30)
        return
    crag(m, 0, z - 0.1, 4.4, 3.0, 0.42)
    ramparts(m, 0, z, 4.0, 2.5, 0.36, 0.3, "leaf")
    y = 0.62
    palace(m, 0, z - 0.05, 3.2, 1.7, y, 0.36, plan, 1, 7, STONE, TRIM)
    palace(m, 0, z - 0.3, 2.2, 1.05, y + 0.46, 0.34, plan, 2, 5, STONE, TRIM)
    # The great painted gate on the first court.
    portal(m, 0, y, z + 1.0, 0.74, 0.86, 0.12, "scallop", 0.4, 0.62, GLOW)
    m.panel((0, y + 0.7, z + 1.006), 0, 0.66, 0.1, FRIEZE)
    m.kiosk(0, y + 0.9, z + 0.88, 0.28, TRIM, ROOF, 4)
    flood(m, 0, z + 1.1, 1.1, 34)


# --- the gates -----------------------------------------------------------------------------------


def pierced_front(m: Town, plan: dict, width: float, top: float, z: float, deep: float, stone=STONE, frame=TRIM, band=0.075) -> None:
    """The slab with the way through it, and nothing in the opening: the painting hangs there."""
    m.bay((0, 0, z), 0, width, top, plan["arch"], GATE_W, GATE_H, 0, deep, stone, None, band, frame, reveal=stone, n=14, step=True)
    m.bay((0, 0, z - deep), math.pi, width, top, plan["arch"], GATE_W, GATE_H, 0, 0.001, stone, None, n=14)
    for s in (-1, 1):
        m.add([(0, 0, 0), (0, 0, -deep), (0, top, -deep), (0, top, 0)], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], stone, at=(s * width / 2, 0, z))


def temple_gate(m: Town, plan: dict, floors: int, painted=False) -> None:
    """A stone gate in deep mouldings, carrying a tower of storeys."""
    z, h = GATE_Z + 0.2, 1.5
    pierced_front(m, plan, 1.2, h, z, 0.42)
    m.panel((0, GATE_H + 0.1, z + 0.012), 0, 1.0, 0.1, FRIEZE)
    kudu(m, 0, GATE_H + 0.03, z + 0.05, 0, 0.2)
    for s in (-1, 1):
        x = s * 0.92
        m.moulded(rect(0.66, 0.52), [(0.06, 0), (0.06, 0.05), (0.02, 0.09), (0.045, 0.13), (0.045, 0.17), (0, 0.2)], STONE, at=(x, 0, GATE_Z - 0.02))
        for f in range(2):
            y = 0.2 + f * 0.62
            facade(m, x, GATE_Z - 0.02, 0.64, 0.5, y, 0.56, plan["arch"], 0.32, (DARK, FRIEZE) if f == 0 else (FRIEZE, GLOW), sill=0.1, high=0.62)
            m.moulded(rect(0.64, 0.5), [(0, 0.56), (0.05, 0.575), (0.055, 0.6), (0.02, 0.63), (0, 0.64)], TRIM, at=(x, y, GATE_Z - 0.02))
            for i in (-1, 1):
                # Doorkeepers, one in front of each niche.
                m.figure(x + i * 0.16, y + 0.02, z + 0.1, 0.36, 0, [CLOTH_C, PLASTER_B, CLOTH_B][(f + (i > 0) + (s > 0)) % 3] if painted else TRIM)
                m.box(x + i * 0.16, y - 0.02, z + 0.1, 0.16, 0.04, 0.12, TRIM)
                kudu(m, x + i * 0.16, y + 0.555, GATE_Z + 0.285, 0, 0.09)
        # The tall half-pillars either side of the way in.
        m.column(s * 0.56, 0, z + 0.03, 0.045, h * 0.98, TRIM, 18)
        m.lamps += [(s * 0.6, 0.62, z + 0.13), (x + s * 0.3, 0.55, z + 0.12)]
        m.floods.append(((s * 0.9, 0.05, GATE_Z + 1.2), (s * 0.4, 1.4, GATE_Z), 20.0))
    m.box(0, h - 0.02, GATE_Z - 0.02, 2.5, 0.09, 0.56, STONE)
    m.eave(0, h + 0.09, GATE_Z - 0.02, 2.5, 0.56, 0.11, TRIM)
    for i in range(13):
        kudu(m, (i / 12 - 0.5) * 2.36, h + 0.05, GATE_Z + 0.33, 0, 0.1)
    y = h + 0.1
    if floors:
        w = 2.05 if floors > 2 else 1.7
        storeys(m, 0, GATE_Z - 0.02, w, 0.52, y, floors, 0.36, 0.93, 0.2 if floors > 2 else 0.26, plan, painted, crown="barrel")
        for s in (-1, 1):
            cupola(m, s * 1.14, y, GATE_Z, 0.2)
    else:
        for i in range(9):
            u = (i / 8 - 0.5) * 2.2
            if i % 2 == 0:
                cupola(m, u, y, GATE_Z + 0.08, 0.2)
            else:
                barrel(m, u, y + 0.07, GATE_Z + 0.08, 0.24, 0.16, 0.13, ROOF, pots=1)


def northern_gate(m: Town, plan: dict) -> None:
    """A temple-like gate house under stepped roofs and a pair of small spires."""
    temple_gate(m, plan, 0)
    y = 1.6
    for i in range(4):
        k = 1 - i * 0.22
        m.moulded(rect(1.0 * k, 0.44 * k), [(0, 0), (0.04, 0.02), (0.04, 0.055), (0, 0.08), (-0.02, 0.1)], TRIM if i % 2 else STONE, at=(0, y + 0.1 + i * 0.1, GATE_Z - 0.02))
    m.turned([(0.08, 0), (0.15, 0.03), (0.16, 0.08), (0.08, 0.12)], TRIM, at=(0, y + 0.5, GATE_Z - 0.02), sides=48, wave=lambda a, _: 0.9 + 0.1 * abs(math.cos(a * 8)))
    m.finial(0, y + 0.61, GATE_Z - 0.02, 0.035)
    for s in (-1, 1):
        spire(m, s * 0.93, GATE_Z - 0.1, 0.36, y - 0.02, 0.62, courses=10)


def fort_gate(m: Town, plan: dict, name: str) -> None:
    """The way into a hill fort: a deep arch between two great round towers, with the drummers' gallery over it."""
    z, h = GATE_Z + 0.16, 1.56
    crown = "round" if name == "maratha-empire" else "leaf"
    pierced_front(m, plan, 1.24, h, z, 0.4)
    m.panel((0, GATE_H + 0.13, z + 0.012), 0, 1.02, 0.1, FRIEZE)
    for s in (-1, 1):
        x, r, top = s * 1.0, 0.43, 1.72
        m.turned([(r * 1.14, 0), (r * 1.1, 0.16), (r * 1.13, 0.18), (r * 1.13, 0.23), (r * 1.06, 0.25), (r, 0.9), (r * 1.05, 0.92), (r * 1.05, 0.98), (r, 1.0), (r * 0.96, 1.42), (r * 1.1, 1.52), (r * 1.1, 1.6), (r * 0.98, 1.62), (r * 0.98, top)], STONE, at=(x, 0, GATE_Z), sides=56)
        for i in range(18):
            a = i / 18 * TAU
            # Corbels under the walk, slits below it.
            m.box(x + math.cos(a) * r * 1.0, 1.42, GATE_Z + math.sin(a) * r * 1.0, 0.07, 0.09, 0.035, TRIM, -a, bevel=0.004)
            if i % 3 == 0:
                m.panel((x + math.cos(a) * r * 0.995, 1.12, GATE_Z + math.sin(a) * r * 0.995), math.pi / 2 - a, 0.03, 0.15, DARK)
            m.merlons(x + math.cos(a + 0.15) * r * 0.92, GATE_Z + math.sin(a + 0.15) * r * 0.92, x + math.cos(a - 0.15) * r * 0.92, GATE_Z + math.sin(a - 0.15) * r * 0.92, top, 0.11, STONE, crown, 0.055)
        m.lamps += [(s * 0.56, 0.66, z + 0.1), (x, 0.8, GATE_Z + r + 0.08)]
        # Lions, or tigers, set in the wall above the arch.
        m.ball(s * 0.47, GATE_H + 0.05, z + 0.02, 0.07, 0.06, 0.035, TRIM)
        m.floods.append(((s * 0.9, 0.05, GATE_Z + 1.2), (s * 0.5, 1.4, GATE_Z), 24.0))
    m.moulded(rect(1.24, 0.42), [(0, h), (0.04, h + 0.015), (0.04, h + 0.05), (0, h + 0.07), (0, h + 0.1)], TRIM, at=(0, 0, GATE_Z - 0.04))
    y = h + 0.1
    if name == "maratha-empire":
        timber_hall(m, 0, GATE_Z - 0.04, 1.35, 0.52, y, 1, plan, 0.34, TILE, 0.34)
        m.flag(0, y + 0.62, GATE_Z - 0.04, 0.55, CLOTH_B)
    else:
        facade(m, 0, GATE_Z - 0.04, 1.16, 0.4, y, 0.3, "scallop", 0.19, (GLOW, JALI), STONE, TRIM, 0.06, 0.72, 0.62)
        m.eave(0, y + 0.31, GATE_Z - 0.04, 1.16, 0.4, 0.1, TRIM, 7)
        m.moulded(rect(1.16, 0.4), [(0, 0.3), (0, 0.4)], STONE, at=(0, y, GATE_Z - 0.04))
        for i in (-1, 0, 1):
            m.kiosk(i * 0.4, y + 0.39, GATE_Z - 0.04, 0.34 if not i else 0.25, TRIM, ROOF, 8 if not i else 4, "low", "scallop")
        for s in (-1, 1):
            m.kiosk(s * 1.0, 1.7, GATE_Z, 0.44, TRIM, ROOF, 8, "low", "scallop")


def torana_gate(m: Town, plan: dict) -> None:
    """A gate house of brick, and in front of it the carved posts and curling beams."""
    z, h = GATE_Z + 0.16, 1.34
    pierced_front(m, plan, 1.02, h, z, 0.36, STONE, TRIM, 0.05)
    torana(m, 0, z + 0.1, 0, 1.1)
    for s in (-1, 1):
        x = s * 0.92
        m.moulded(rect(0.62, 0.56), [(0.05, 0), (0.05, 0.06), (0, 0.1)], STONE, at=(x, 0, GATE_Z - 0.02))
        for f in range(2):
            y = 0.1 + f * 0.6
            facade(m, x, GATE_Z - 0.02, 0.6, 0.54, y, 0.54, "horseshoe", 0.3, (DARK, GLOW) if f else (FRIEZE, DARK), sill=0.12)
            m.moulded(rect(0.6, 0.54), [(0, 0.54), (0.05, 0.55), (0.05, 0.58), (0, 0.6)], TRIM, at=(x, y, GATE_Z - 0.02))
            railing_line(m, x - 0.3, x + 0.3, y + 0.6, GATE_Z + 0.28)
        barrel(m, x, 1.4, GATE_Z - 0.02, 0.66, 0.6, 0.36, ROOF if plan["kind"] != "stupa" else TILE, pots=3, ribs=6)
        kudu(m, x, 1.38, GATE_Z + 0.27, 0, 0.3)
        m.lamps += [(s * 0.62, 0.7, z + 0.22), (x, 0.42, z + 0.14)]
        m.floods.append(((s * 0.9, 0.05, GATE_Z + 1.2), (s * 0.4, 1.4, GATE_Z), 20.0))
        m.flag(s * 1.2, 1.5, GATE_Z - 0.1, 0.5, CLOTH_B if s > 0 else CLOTH_A)


def railing_line(m: Town, x0, x1, y, z) -> None:
    n = max(2, round((x1 - x0) / 0.09))
    for i in range(n + 1):
        m.box(x0 + (x1 - x0) * i / n, y, z, 0.022, 0.085, 0.02, TRIM, bevel=0)
    for k in (0.025, 0.055, 0.085):
        m.box((x0 + x1) / 2, y + k, z, x1 - x0 + 0.03, 0.013, 0.026, TRIM, bevel=0)


def timber_gate(m: Town, plan: dict, roof=TILE) -> None:
    """Plastered piers, a carved beam, and two sweeping roofs."""
    z = GATE_Z + 0.16
    stone = STONE if plan["arch"] != "post" else PLASTER
    pierced_front(m, plan, 1.14, 1.4, z, 0.36, stone, WOOD, 0.07)
    m.panel((0, GATE_H + 0.08, z + 0.012), 0, 1.0, 0.075, FRIEZE)
    for s in (-1, 1):
        x = s * 0.9
        m.moulded(rect(0.68, 0.56), [(0.05, 0), (0.05, 0.1), (0.0, 0.14)], ROCK, at=(x, 0, GATE_Z - 0.02))
        facade(m, x, GATE_Z - 0.02, 0.66, 0.54, 0.14, 0.62, plan["arch"], 0.33, (WOOD, GLOW), stone, WOOD, 0.14, 0.6)
        facade(m, x, GATE_Z - 0.02, 0.66, 0.54, 0.76, 0.56, plan["arch"], 0.22, (GLOW, JALI, GLOW), stone, WOOD, 0.1, 0.66)
        m.column(s * 0.54, 0, z + 0.1, 0.04, 1.36, WOOD, 16)
        m.column(x + s * 0.3, 0, z + 0.14, 0.03, 1.3, WOOD, 14)
        m.lamps += [(s * 0.6, 0.72, z + 0.18), (x, 0.42, z + 0.14)]
        m.floods.append(((s * 0.9, 0.05, GATE_Z + 1.2), (s * 0.4, 1.3, GATE_Z), 18.0))
    m.box(0, 1.32, z + 0.12, 2.5, 0.08, 0.07, WOOD)
    m.roof(0, 1.38, GATE_Z, 2.9, 1.15, 0.5, roof, hip=0.2, tone=120, rows=9)
    facade(m, 0, GATE_Z, 1.2, 0.34, 1.62, 0.3, "post", 0.2, (GLOW, WOOD), stone, WOOD, 0.16, 0.6)
    m.roof(0, 1.9, GATE_Z, 1.8, 0.82, 0.42, roof, hip=0.24, tone=136, rows=8)
    for s in (-1, 1):
        m.cut([(-0.13, 0), (0.13, 0), (0, 0.2)], 0.03, WOOD, at=(s * 0.7, 2.1, GATE_Z), turn=s * math.pi / 2)
    for u in (-0.5, 0, 0.5):
        m.finial(u, 2.3, GATE_Z, 0.03)


