"""What stands in each capital. Built from the parts in kit.py."""

from __future__ import annotations

import math

import numpy as np
from kit import *  # noqa: F403
from kit import TAU, Town, rect, ring
from stones import (
    fort_gate,
    GATE_H,
    GATE_W,
    GATE_Z,
    golden_shrine,
    hill_fort,
    lake_palace,
    marble_tomb,
    northern_gate,
    northern_temple,
    pierced_front,
    southern_temple,
    star_temple,
    stupa,
    temple_gate,
    terrace_monastery,
    timber_gate,
    timber_palace,
    torana_gate,
)


# --- the wall and its gate -------------------------------------------------------------------


def wall(m: Town, plan: dict, crown: str) -> None:
    front = GATE_W / 2 + 0.34
    long = 2.7
    for side in (-1, 1):
        mid = side * (front + long / 2)
        m.moulded(rect(long, 0.24), [(0.06, 0), (0.05, 0.1), (0.02, 0.12), (0, 0.13)], STONE, at=(mid, 0, GATE_Z))
        m.box(mid, 0.13, GATE_Z - 0.045, long, 0.47, 0.15, STONE, bevel=0)
        m.moulded(rect(long, 0.24), [(0, 0.59), (0.025, 0.62), (0.025, 0.66), (0, 0.68)], STONE, at=(mid, 0, GATE_Z), foot=True)
        a, b = side * front, side * (front + long - 0.2)
        m.merlons(min(a, b), GATE_Z + 0.1, max(a, b), GATE_Z + 0.1, 0.68, 0.115, STONE, crown)
        for i in range(7):
            x = side * (front + long * (i + 0.5) / 7)
            m.bay((x, 0.13, GATE_Z + 0.12), 0, long / 7, 0.465, plan["arch"], 0.21, 0.33, 0.04, 0.075, STONE, STONE, 0.017, step=True)
            if i % 2 == 0:
                m.lamps.append((x + side * 0.23, 0.34, GATE_Z + 0.22))
        bastion(m, side * (front + long), GATE_Z, 0.34, 0.86, crown)
        # The wall runs back round the town.
        m.moulded(rect(0.22, 3.4), [(0.05, 0), (0, 0.12), (0, 0.6), (0.02, 0.62), (0.02, 0.66), (0, 0.68)], STONE, at=(side * (front + long), 0, GATE_Z - 1.9))
        m.merlons(side * (front + long + 0.09), GATE_Z - 0.3, side * (front + long + 0.09), GATE_Z - 3.5, 0.68, 0.115, STONE, crown)
        bastion(m, side * (front + long), GATE_Z - 3.6, 0.3, 0.8, crown)


def bastion(m: Town, x, z, r, h, crown: str) -> None:
    m.turned([(r * 1.16, 0), (r * 1.1, h * 0.16), (r * 1.02, h * 0.2), (r * 0.94, h * 0.78), (r * 1.02, h * 0.82), (r * 1.02, h * 0.88), (r * 0.94, h * 0.92), (r * 0.94, h)], STONE, at=(x, 0, z), sides=36)
    n = max(8, round(TAU * r / 0.125))
    for i in range(n):
        a = i / n * TAU
        m.merlons(x + math.cos(a + 0.1) * r * 0.9, z + math.sin(a + 0.1) * r * 0.9, x + math.cos(a - 0.1) * r * 0.9, z + math.sin(a - 0.1) * r * 0.9, h, 0.11, STONE, crown, 0.05)


def sultan_gate(m: Town, plan: dict, marble: int = MARBLE, dome: int = MARBLE, shape: str = "low") -> None:
    """Red sandstone banded with white marble, a tall arched front between two storeys of niches."""
    z, h = GATE_Z + 0.22, 1.62
    pierced_front(m, plan, 1.3, h, z, 0.44)
    # The marble frame round the whole front.
    for s in (-1, 1):
        m.box(s * 0.605, 0, z + 0.012, 0.05, h, 0.03, marble, tone=128)
    m.box(0, h - 0.115, z + 0.012, 1.26, 0.05, 0.03, marble, tone=128)
    m.panel((0, GATE_H + 0.135, z + 0.012), 0, 1.12, 0.12, FRIEZE)
    for s in (-1, 1):
        x = s * 0.98
        m.moulded(rect(0.7, 0.5), [(0.05, 0), (0.05, 0.1), (0.02, 0.13), (0, 0.15)], STONE, at=(x, 0, GATE_Z))
        for f in range(2):
            y = 0.17 + f * 0.62
            for i in (-1, 1):
                m.bay((x + i * 0.17, y - 0.02, GATE_Z + 0.25), 0, 0.34, 0.62, plan["arch"], 0.21, 0.42, 0.08, 0.09, STONE, JALI if f else DARK, 0.026, marble, step=True)
                m.panel((x + i * 0.17, y + 0.515, GATE_Z + 0.256), 0, 0.3, 0.05, FRIEZE)
                if not f:
                    m.lamps.append((x + i * 0.17, y + 0.26, GATE_Z + 0.2))
            for turn, px in ((math.pi / 2, x + 0.35), (-math.pi / 2, x - 0.35)):
                m.bay((px, y - 0.02, GATE_Z), turn, 0.5, 0.62, plan["arch"], 0.24, 0.42, 0.08, 0.06, STONE, DARK, 0.024, marble)
            m.bay((x, y - 0.02, GATE_Z - 0.25), math.pi, 0.7, 0.62, plan["arch"], 0.24, 0.42, 0.08, 0.06, STONE, DARK, 0.024, marble)
        m.moulded(rect(0.7, 0.5), [(0, 1.39), (0.03, 1.4), (0.03, 1.43), (0, 1.44), (0, 1.5), (0.02, 1.51)], TRIM, at=(x, 0, GATE_Z))
        m.eave(x, 1.4, GATE_Z, 0.7, 0.5, 0.13, STONE, 5)
        m.merlon_ring(x, 1.51, GATE_Z, 0.7, 0.48, 0.1)
        m.kiosk(x, 1.5, GATE_Z, 0.36, TRIM, dome, 8, shape, "pointed")
        # Slender turrets at the corners of the tall front.
        px = s * 0.64
        m.turned([(0.06, 0), (0.06, 0.08), (0.045, 0.1), (0.04, 0.8), (0.05, 0.82), (0.05, 0.86), (0.038, 0.88), (0.036, 1.62), (0.055, 1.66), (0.055, 1.72), (0.036, 1.74), (0.034, 1.94)], STONE, at=(px, 0, z + 0.01), sides=20, wave=lambda a, _: 1 - 0.1 * abs(math.sin(a * 5)))
        m.turned([(0.05, 0), (0.06, 0.02), (0.052, 0.07), (0.02, 0.12), (0.001, 0.13)], dome, at=(px, 1.94, z + 0.01), sides=20)
        m.finial(px, 2.05, z + 0.01, 0.016)
    m.moulded(rect(1.3, 0.44), [(0, h), (0.03, h + 0.015), (0.03, h + 0.05), (0, h + 0.06), (0, h + 0.13)], TRIM, at=(0, 0, GATE_Z))
    m.merlons(-0.6, z - 0.02, 0.6, z - 0.02, h + 0.13, 0.115, STONE)
    m.moulded(ring(0.36, 8), [(0, h + 0.13), (0, h + 0.3), (0.03, h + 0.31), (0.03, h + 0.34), (0, h + 0.35)], STONE, at=(0, 0, GATE_Z - 0.05))
    for i in range(8):
        a = (i + 0.5) / 8 * TAU
        r = 0.36 * math.cos(math.pi / 8) + 0.004
        m.bay((math.cos(a) * r, h + 0.14, GATE_Z - 0.05 + math.sin(a) * r), math.pi / 2 - a, 0.2, 0.15, "pointed", 0.1, 0.11, 0.01, 0.02, STONE, GLOW, 0.012, marble, n=5)
    m.dome(0, h + 0.35, GATE_Z - 0.05, 0.36, dome, shape)
    for s in (-1, 1):
        m.floods.append(((s * 0.9, 0.05, GATE_Z + 1.2), (s * 0.4, 1.3, GATE_Z), 22.0))
        m.lamps.append((s * 0.54, 0.62, z + 0.1))
        m.flag(s * 1.27, 1.6, GATE_Z + 0.2, 0.42, CLOTH_A if s < 0 else CLOTH_B)


# --- the great buildings -----------------------------------------------------------------------


def victory_tower(m: Town, x, z, s: float) -> None:
    """Five storeys tapering, cut in flutes that are now round and now sharp, with a balcony on honeycomb brackets at each."""
    y = 0.0
    r = 0.36 * s
    m.moulded(ring(r * 1.5, 12), [(0, 0), (0, 0.1 * s), (-0.03, 0.12 * s), (-0.03, 0.18 * s), (-0.06, 0.2 * s)], STONE, at=(x, 0, z))
    y = 0.2 * s
    for i, (h, k) in enumerate(((1.12, 0.86), (0.78, 0.87), (0.62, 0.88), (0.5, 0.9), (0.42, 0.86))):
        h *= s
        mat = STONE if i < 3 else (MARBLE if i == 3 else STONE)

        def flutes(a, _, i=i):
            c = (a * 24 / TAU) % 1
            soft = math.sqrt(max(0.0, 1 - (2 * c - 1) ** 2))
            sharp = 1 - abs(2 * c - 1)
            odd = int(a * 24 / TAU) % 2
            cut = [sharp if odd else soft, soft, sharp, 0.5, sharp if odd else soft][i]
            return 0.93 + 0.085 * cut

        line = [(r, 0.0)]
        for j in range(1, 13):
            t = j / 12
            rr = r * (1 - (1 - k) * t)
            line.append((rr, h * t))
        m.turned(line, mat, at=(x, y, z), sides=192, wave=flutes, lid=False)
        for t, wide in ((0.2, 0.035), (0.48, 0.05), (0.76, 0.04)):
            rr = r * (1 - (1 - k) * t) * 1.015
            m.turned([(rr, 0), (rr * 1.02, 0.006), (rr * 1.02, wide * s), (rr, wide * s + 0.006)], FRIEZE if mat == STONE else STONE, at=(x, y + h * t, z), sides=72, lid=False)
        if i in (3, 4):
            m.turned([(r * 0.955, 0), (r * 0.94, h * 0.3)], MARBLE, at=(x, y + h * 0.24, z), sides=48, lid=False)
        y += h
        r *= k
        # Brackets, then the balcony they carry.
        for tier in range(3):
            n = 24
            for j in range(n):
                a = (j + (tier % 2) * 0.5) / n * TAU
                q = r * (1.0 + tier * 0.09)
                m.box(x + math.cos(a) * q, y - (0.115 - tier * 0.035) * s, z + math.sin(a) * q, r * 0.2, 0.04 * s, r * 0.16, TRIM, -a, bevel=0, tone=128)
        m.turned([(r * 1.05, -0.02 * s), (r * 1.36, 0), (r * 1.38, 0.02 * s), (r * 1.34, 0.03 * s)], TRIM, at=(x, y, z), sides=72)
        for j in range(24):
            a = j / 24 * TAU
            m.box(x + math.cos(a) * r * 1.29, y + 0.03 * s, z + math.sin(a) * r * 1.29, 0.014, 0.06 * s, r * 0.3, JALI if j % 2 else TRIM, -a, bevel=0, tone=130)
        m.turned([(r * 1.33, 0), (r * 1.33, 0.012), (r * 1.26, 0.012), (r * 1.26, 0)], TRIM, at=(x, y + 0.09 * s, z), sides=48, lid=False)
        a = 0.9
        m.lamps.append((x + math.cos(a) * r * 1.5, y + 0.06, z + math.sin(a) * r * 1.5))
    m.kiosk(x, y + 0.03, z, r * 1.5, TRIM, MARBLE, 8, "low", "pointed")
    m.floods.append(((x - 0.7, 0.05, z + 1.1), (x, 2.0 * s, z), 34.0))
    m.floods.append(((x + 0.9, 0.05, z + 0.8), (x, 2.6 * s, z), 30.0))


def sultan_hall(m: Town, plan: dict, x, z, w, h, dome: float) -> None:
    """A square hall under one low dome: a tall doorway, and rows of niches and pierced windows framed in marble."""
    arch = plan["arch"]
    m.moulded(rect(w + 0.36, w + 0.36), [(0, 0), (0, 0.1), (-0.03, 0.12), (-0.03, 0.15), (-0.06, 0.17), (-0.06, 0.2)], STONE, at=(x, 0, z))
    for i in range(4):
        m.box(x, i * 0.05, z + w / 2 + 0.36 - i * 0.05, 0.62, 0.05, 0.16, TRIM)
    foot = 0.2
    for i in range(4):
        t = i * math.pi / 2
        nx, nz = math.sin(t), math.cos(t)
        ux, uz = math.cos(t), -math.sin(t)

        def on(u, y, out=0.0):
            return (x + nx * (w / 2 + out) + ux * u, foot + y, z + nz * (w / 2 + out) + uz * u)

        door = w * 0.4
        m.bay(on(0, 0), t, door, h, arch, door * 0.62, h * 0.7, 0, 0.2, STONE, DARK, 0.045, MARBLE, step=True, n=12)
        m.bay(on(0, 0, -0.13), t, door * 0.6, h * 0.66, arch, door * 0.4, h * 0.5, 0, 0.1, FRIEZE, GLOW, 0.025, MARBLE, n=12)
        for s in (-1, 1):
            m.box(*on(s * (door / 2 - 0.012), 0, 0.01), 0.035, h, 0.03, MARBLE, t, tone=128)
            wide = (w - door) / 4
            for j in range(2):
                u = s * (door / 2 + wide * (j + 0.5))
                for f in range(2):
                    y = f * h / 2
                    m.bay(on(u, y), t, wide, h / 2, arch, wide * 0.62, h * 0.33, h * 0.06, 0.055, STONE, JALI if (f + j) % 2 else (GLOW if f else DARK), 0.02, MARBLE, step=True)
                    m.panel(on(u, y + h * 0.43, 0.004), t, wide * 0.86, h * 0.045, FRIEZE)
            m.lamps.append(on(s * (door / 2 + 0.05), h * 0.32, 0.09))
        m.panel(on(0, h * 0.86, 0.006), t, door * 0.84, h * 0.09, FRIEZE)
        m.box(*on(0, h * 0.495, 0.004), w * 1.0, 0.022, 0.014, MARBLE, t, tone=128)
    m.moulded(rect(w, w), [(0, foot + h), (0.03, foot + h + 0.01), (0.03, foot + h + 0.04), (0, foot + h + 0.05), (0, foot + h + 0.12)], TRIM, at=(x, 0, z))
    m.eave(x, foot + h + 0.03, z, w, w, 0.17, STONE, 14)
    top = foot + h + 0.12
    m.merlon_ring(x, top, z, w - 0.02, w - 0.02, 0.1)
    drum = ring(dome * 1.04, 16)
    m.moulded(drum, [(0, top), (0, top + 0.2), (0.03, top + 0.21), (0.03, top + 0.25), (0, top + 0.26)], STONE, at=(x, 0, z))
    r = dome * 1.04 * math.cos(math.pi / 16) + 0.004
    for i in range(16):
        a = (i + 0.5) / 16 * TAU
        m.bay((x + math.cos(a) * r, top + 0.02, z + math.sin(a) * r), math.pi / 2 - a, 0.19 * dome / 0.55, 0.17, arch, 0.1, 0.12, 0.015, 0.03, STONE, GLOW if i % 2 else JALI, 0.014, MARBLE, n=5)
    m.dome(x, top + 0.26, z, dome, MARBLE if plan["roof"].upper() > "#E0" else ROOF, "low", sides=64)
    for a in (-1, 1):
        for b in (-1, 1):
            m.kiosk(x + a * (w / 2 - 0.17), top - 0.02, z + b * (w / 2 - 0.17), 0.27, TRIM, MARBLE, 4, "low", "pointed")
    for s in (-1, 1):
        m.floods.append(((x + s * w * 0.6, 0.05, z + w / 2 + 0.9), (x + s * 0.2, h, z + w / 2), 24.0))


# --- the town round it ---------------------------------------------------------------------------


def clear(x: float, z: float) -> bool:
    """The road, the walls and the great building's court are kept open."""
    if abs(x) < 0.66 and z > 0:
        return False
    if abs(z - GATE_Z) < 0.5 and abs(x) < 4.2:
        return False
    if abs(abs(x) - 3.47) < 0.32 and -0.7 < z < GATE_Z + 0.4:
        return False
    return not (abs(x) < 2.35 and -2.75 < z < 1.5)


def homes(m: Town, plan: dict, style: str, tank: bool) -> None:
    r = m.rng
    placed: list[tuple[float, float, float]] = []
    tries = 0
    while len(placed) < 210 and tries < 6000:
        tries += 1
        a = r.random() * TAU
        d = 1.2 + r.random() ** 0.72 * 3.9
        x, z = math.cos(a) * d, math.sin(a) * d
        if not clear(x, z) or (tank and abs(x - 1.62) < 0.98 and abs(z - 2.05) < 0.86):
            continue
        if any((x - px) ** 2 + (z - pz) ** 2 < 0.37**2 for px, pz, _ in placed):
            continue
        near_road = z > 0 and abs(x) < 1.1
        turn = (math.pi / 2 if x < 0 else -math.pi / 2) if near_road else round(r.random() * 4) * math.pi / 2 + r.uniform(-0.16, 0.16)
        placed.append((x, z, turn))
        m.house(x, z, turn, style)
        if len(placed) % 4 == 0:
            m.lamps.append((x + math.sin(turn) * 0.27, 0.13, z + math.cos(turn) * 0.27))
    spots = 0
    for _ in range(3000):
        if spots >= 95:
            break
        a = r.random() * TAU
        d = 1.6 + r.random() ** 0.6 * 4.0
        x, z = math.cos(a) * d, math.sin(a) * d
        if not clear(x, z) or any((x - px) ** 2 + (z - pz) ** 2 < 0.2**2 for px, pz, _ in placed) or (tank and abs(x - 1.62) < 0.9 and abs(z - 2.05) < 0.78):
            continue
        spots += 1
        s = r.uniform(0.75, 1.35)
        if plan["trees"] == "palm" and r.random() < 0.7:
            m.palm(x, z, s)
        else:
            m.tree(x, z, s)


def ground(m: Town, tank: bool) -> None:
    n = 96
    reach = 6.3
    g = np.linspace(-reach, reach, n + 1)
    xs, zs = np.meshgrid(g, g)
    keep = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(n) for i in range(n) if math.hypot(g[i] + reach / n, g[j] + reach / n) < reach]
    m.add(np.column_stack([xs.ravel(), np.zeros(xs.size), zs.ravel()]), keep, GROUND, tone=128)


def pool(m: Town, x, z, w, d) -> None:
    """A tank with steps down to the water on every side."""
    loops = [(0.16, 0.0), (0.16, 0.035), (0.1, 0.035)]
    m.moulded(rect(w, d), loops, TRIM, at=(x, 0, z), lid=False)
    for i in range(4):
        a, b = 0.1 - i * 0.045, 0.1 - (i + 1) * 0.045
        y = 0.035 - i * 0.006
        m.moulded(rect(w, d), [(a, y), (b, y), (b, y - 0.006)], TRIM if i % 2 else STONE, at=(x, 0, z), lid=False)
    m.add([(-w / 2 - 0.05, 0.012, d / 2 + 0.05), (w / 2 + 0.05, 0.012, d / 2 + 0.05), (w / 2 + 0.05, 0.012, -d / 2 - 0.05), (-w / 2 - 0.05, 0.012, -d / 2 - 0.05)], [[0, 1, 2, 3]], WATER, at=(x, 0, z), tone=128)


def street(m: Town) -> None:
    r = m.rng
    for _ in range(46):
        z = r.uniform(0.7, 5.2)
        m.person(r.uniform(-0.42, 0.42), z)
    for _ in range(26):
        m.person(r.uniform(-2.0, 2.0), r.uniform(0.75, 1.45))
    m.elephant(-0.24, 4.45, 0.24, math.pi + 0.1)
    m.elephant(0.2, 2.25, 0.24, 0.12)
    # Stalls under cloth, either side of the way up.
    for side in (-1, 1):
        for i in range(4):
            x, z = side * 0.56, 1.75 + i * 0.36
            for dx in (-0.09, 0.09):
                for dz in (-0.11, 0.11):
                    m.turned([(0.006, 0), (0.006, 0.17)], WOOD, at=(x + dx, 0, z + dz), sides=5)
            m.roof(x, 0.17, z, 0.28, 0.24, 0.05, [CLOTH_A, CLOTH_B, CLOTH_C, PLASTER][(i + (side > 0)) % 4], math.pi / 2, 0.02)
            m.box(x, 0, z, 0.12, 0.06, 0.18, WOOD)
            m.lamps.append((x - side * 0.05, 0.13, z))


def raise_town(m: Town, name: str, plan: dict) -> None:
    tank = bool(plan.get("tank")) and plan["kind"] != "gurdwara"
    kind = plan["kind"]
    crown, style = "round", "tile"
    ground(m, tank)
    if kind == "domes":
        crown, style = "leaf", "flat"
        sultan_gate(m, plan)
        if name == "delhi-sultanate":
            sultan_hall(m, plan, -0.75, -0.95, 1.7, 1.0, 0.62)
            victory_tower(m, 1.35, -0.75, 1.0)
        else:
            marble_tomb(m, plan)
    elif kind == "gurdwara":
        crown, style = "leaf", "flat"
        sultan_gate(m, plan, TRIM, ROOF, "bulb")
        golden_shrine(m, plan)
    elif kind == "vimana":
        crown, style = "round", "tile"
        temple_gate(m, plan, {"pandya-dynasty": 5, "vijayanagara-empire": 4, "chola-empire": 3, "pallava-empire": 2, "kakatiya-dynasty": 1}.get(name, 1), name in ("pandya-dynasty", "vijayanagara-empire"))
        southern_temple(m, plan, name == "pandya-dynasty")
    elif kind == "spire":
        if name == "hoysala-empire":
            temple_gate(m, plan, 1)
            star_temple(m, plan)
        else:
            style = "flat"
            northern_gate(m, plan)
            northern_temple(m, plan)
    elif kind == "stupa":
        crown, style = "step", "flat" if name == "kushan-empire" else "thatch"
        torana_gate(m, plan)
        stupa(m, plan, plan["tall"])
    elif kind == "terrace":
        style = "thatch"
        northern_gate(m, plan)
        terrace_monastery(m, plan)
    elif kind == "fort":
        crown, style = "leaf", "tile" if name in ("maratha-empire", "mysore-kingdom") else "flat"
        if name in ("mysore-kingdom", "amber-jaipur"):
            sultan_gate(m, plan, TRIM, ROOF, "onion" if name == "mysore-kingdom" else "low")
            lake_palace(m, plan, name)
        else:
            fort_gate(m, plan, name)
            hill_fort(m, plan, "round" if name == "maratha-empire" else "leaf")
    else:
        style = "tile" if name == "chera-dynasty" else "thatch"
        timber_gate(m, plan, TILE if name == "chera-dynasty" else TRUNK)
        timber_palace(m, plan, name)
    wall(m, plan, crown)
    homes(m, plan, style, tank)
    street(m)
    if tank:
        pool(m, 1.62, 2.05, 1.2, 1.0)
