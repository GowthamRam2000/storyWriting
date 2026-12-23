import type { Group, Material, Texture } from "three";

/**
 * The capitals as small carved models, for the moment the map's camera comes
 * down to one. Each is a type of building its age and region is known for, not
 * a survey of the real town: temple towers in the south, curved spires in the
 * north, a stupa, domes, a hill fort, tiled timber halls.
 */
type Kind = "vimana" | "spire" | "stupa" | "domes" | "gurdwara" | "fort" | "timber" | "terrace";
type Arch = "post" | "horseshoe" | "pointed" | "scallop";

interface Plan {
  kind: Kind;
  arch: Arch;
  /** Stone, trim, roof. */
  stone: string;
  trim: string;
  roof: string;
  /** Storeys of a tower, or how tall a stupa or spire stands. */
  tall?: number;
  trees: "palm" | "round";
  /** Water in front of the great building. */
  tank?: boolean;
}

const PLANS: Record<string, Plan> = {
  "chola-empire": { kind: "vimana", arch: "horseshoe", stone: "#D9A46B", trim: "#F1C98D", roof: "#B5633C", tall: 11, trees: "palm", tank: true },
  "pandya-dynasty": { kind: "vimana", arch: "horseshoe", stone: "#DD9A73", trim: "#F6D29B", roof: "#2E8F8A", tall: 8, trees: "palm", tank: true },
  "pallava-empire": { kind: "vimana", arch: "horseshoe", stone: "#E0B37C", trim: "#F4D6A2", roof: "#A8643F", tall: 6, trees: "palm" },
  "chalukya-empire": { kind: "vimana", arch: "horseshoe", stone: "#D0744D", trim: "#EBA06F", roof: "#9C4A33", tall: 5, trees: "round", tank: true },
  "rashtrakuta-empire": { kind: "vimana", arch: "horseshoe", stone: "#B98D72", trim: "#DDB794", roof: "#8A5A48", tall: 7, trees: "round" },
  "hoysala-empire": { kind: "spire", arch: "horseshoe", stone: "#7F8C82", trim: "#AEBBA8", roof: "#5E6B66", tall: 1.7, trees: "palm" },
  "kakatiya-dynasty": { kind: "vimana", arch: "post", stone: "#B86F55", trim: "#D99C78", roof: "#7E8B86", tall: 5, trees: "round", tank: true },
  "vijayanagara-empire": { kind: "vimana", arch: "scallop", stone: "#E2B987", trim: "#F8DDAE", roof: "#C4683F", tall: 9, trees: "palm", tank: true },
  "mysore-kingdom": { kind: "fort", arch: "scallop", stone: "#E6C489", trim: "#FFF0CC", roof: "#3E8E67", trees: "palm", tank: true },
  "chera-dynasty": { kind: "timber", arch: "post", stone: "#E9D2AC", trim: "#8A5738", roof: "#C05F3D", trees: "palm", tank: true },
  "ahom-kingdom": { kind: "timber", arch: "scallop", stone: "#D98C6A", trim: "#F2C79C", roof: "#7C5B45", trees: "round", tank: true },
  "mahajanapadas": { kind: "timber", arch: "post", stone: "#CDB08A", trim: "#7B5237", roof: "#B98A4E", trees: "round" },
  "maurya-empire": { kind: "stupa", arch: "post", stone: "#E7CDA4", trim: "#B4714C", roof: "#F6E6C6", tall: 1, trees: "round" },
  "satavahana-empire": { kind: "stupa", arch: "post", stone: "#DDB98D", trim: "#A9603F", roof: "#F2DDB6", tall: 1.15, trees: "round" },
  "kushan-empire": { kind: "stupa", arch: "horseshoe", stone: "#CFC0A6", trim: "#8E7B63", roof: "#EDE2CB", tall: 1.9, trees: "round" },
  "gupta-empire": { kind: "spire", arch: "horseshoe", stone: "#D88F66", trim: "#F0BC8E", roof: "#B5613F", tall: 1.5, trees: "round" },
  "pala-empire": { kind: "terrace", arch: "horseshoe", stone: "#C9724E", trim: "#E9A57A", roof: "#A9543A", tall: 1, trees: "palm", tank: true },
  "delhi-sultanate": { kind: "domes", arch: "pointed", stone: "#D37F5B", trim: "#F3D9B4", roof: "#E9DCC6", tall: 1, trees: "round" },
  "mughal-empire": { kind: "domes", arch: "pointed", stone: "#D0664A", trim: "#FBE9D2", roof: "#FFF7EA", tall: 1.2, trees: "round", tank: true },
  "sikh-empire": { kind: "gurdwara", arch: "scallop", stone: "#FFF3DE", trim: "#F2B632", roof: "#F6B52B", trees: "round", tank: true },
  "rajput-mewar": { kind: "fort", arch: "pointed", stone: "#DDB07C", trim: "#F6DBAC", roof: "#C98B58", tall: 1, trees: "round" },
  "amber-jaipur": { kind: "fort", arch: "scallop", stone: "#EBA98A", trim: "#FFE6CF", roof: "#D77F68", trees: "round", tank: true },
  "maratha-empire": { kind: "fort", arch: "pointed", stone: "#8F8379", trim: "#C9BBA6", roof: "#B4623F", trees: "round" },
};

/** Where the way in stands, and how large it is, in the model's own units. */
export const GATE = { z: 3.3, width: 0.86, height: 1.24 };
/** The model reaches this far from its middle. */
const REACH = 5.4;

type Three = typeof import("three");
type Point = [number, number];

/** The way in, from the left foot over to the right, 0 to 1 across and up. */
function archLine(arch: Arch): Point[] {
  if (arch === "post") return [[0, 0], [0, 1], [1, 1], [1, 0]];
  const left: Point[] = [[0, 0]];
  const n = 14;
  if (arch === "horseshoe") {
    left[0] = [0.07, 0];
    left.push([0.07, 0.52]);
    for (let i = 0; i <= n; i++) {
      const a = Math.PI * 1.16 - (i / n) * Math.PI * 0.66;
      left.push([0.5 + Math.cos(a) * 0.5, 0.67 + Math.sin(a) * 0.33]);
    }
  } else {
    left.push([0, 0.55]);
    for (let i = 1; i <= n; i++) {
      const t = i / n;
      const a = (t * Math.PI) / 2;
      // Four cusps for a cut arch; a plain one runs straight to its point.
      const dip = arch === "scallop" ? 1 - 0.09 * (1 - Math.abs(Math.sin(t * Math.PI * 4))) : 1;
      left.push([0.5 - Math.cos(a) * 0.5 * dip, 0.55 + Math.pow(Math.sin(a), 0.86) * 0.45 * dip]);
    }
  }
  return [...left, ...left.slice(0, -1).reverse().map(([x, y]): Point => [1 - x, y])];
}

/** Gathers coloured pieces into one mesh, so a whole town is a single draw. */
function mason(THREE: Three, seed: number) {
  const position: number[] = [];
  const colour: number[] = [];
  const lamps: number[] = [];
  const ink = new THREE.Color();
  let s = seed;
  const random = () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
  const v = new THREE.Vector3();
  const add = (geo: import("three").BufferGeometry, x: number, y: number, z: number, hex: string, turn = 0) => {
    const flat = geo.index ? geo.toNonIndexed() : geo;
    flat.computeBoundingBox();
    const { min, max } = flat.boundingBox!;
    const at = flat.getAttribute("position");
    const [c, sn] = [Math.cos(turn), Math.sin(turn)];
    ink.set(hex);
    const tone = 0.94 + random() * 0.1;
    for (let i = 0; i < at.count; i++) {
      v.fromBufferAttribute(at, i);
      position.push(x + v.x * c + v.z * sn, y + v.y, z - v.x * sn + v.z * c);
      // Each piece is a little darker at its foot, where it meets the next.
      const light = tone * (0.72 + 0.28 * ((v.y - min.y) / Math.max(0.0001, max.y - min.y)));
      colour.push(ink.r * light, ink.g * light, ink.b * light);
    }
    if (flat !== geo) flat.dispose();
    geo.dispose();
  };
  const tools = {
    random,
    /** `y` is always the foot of the piece. */
    box(x: number, y: number, z: number, w: number, h: number, d: number, hex: string, turn = 0) {
      add(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), x, y, z, hex, turn);
    },
    turned(x: number, y: number, z: number, profile: Point[], hex: string, sides = 16) {
      add(new THREE.LatheGeometry(profile.map(([r, up]) => new THREE.Vector2(r, up)), sides), x, y, z, hex);
    },
    pole(x: number, y: number, z: number, r: number, h: number, hex: string, sides = 7, top = r) {
      add(new THREE.CylinderGeometry(top, r, h, sides).translate(0, h / 2, 0), x, y, z, hex);
    },
    /** A tiled roof with its ridge along x, or along z when turned a quarter. */
    gable(x: number, y: number, z: number, w: number, h: number, d: number, hex: string, turn = 0, hip = 0.12) {
      const [a, b, r] = [w / 2, d / 2, w / 2 - w * hip];
      const p = [[-a, 0, b], [a, 0, b], [r, h, 0], [-a, 0, b], [r, h, 0], [-r, h, 0], [a, 0, -b], [-a, 0, -b], [-r, h, 0], [a, 0, -b], [-r, h, 0], [r, h, 0], [a, 0, b], [a, 0, -b], [r, h, 0], [-a, 0, -b], [-a, 0, b], [-r, h, 0]];
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(p.flat(), 3));
      add(geo, x, y, z, hex, turn);
    },
    dome(x: number, y: number, z: number, r: number, hex: string, swell = 0.12, gold = "#F2B632") {
      const line: Point[] = [[r * 0.92, 0]];
      for (let i = 1; i <= 12; i++) {
        const t = i / 12;
        const a = (t * Math.PI) / 2;
        line.push([r * Math.cos(a) * (1 + swell * Math.sin(t * Math.PI)) * 0.98 + 0.001, r * (Math.pow(Math.sin(a), 0.92) * 1.02 + t * t * t * 0.22)]);
      }
      this.turned(x, y, z, line, hex, 18);
      this.finial(x, y + r * 1.2, z, r * 0.16, gold);
    },
    finial(x: number, y: number, z: number, r: number, hex: string) {
      this.turned(x, y, z, [[r * 0.5, 0], [r, r * 1.1], [r * 0.4, r * 2], [r * 0.7, r * 2.7], [0.0001, r * 5]], hex, 8);
    },
    /** A small domed kiosk on four posts. */
    kiosk(x: number, y: number, z: number, s: number, stone: string, roof: string) {
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) this.pole(x + a * s * 0.4, y, z + b * s * 0.4, s * 0.07, s * 0.8, stone, 5);
      this.box(x, y + s * 0.8, z, s * 1.15, s * 0.1, s * 1.15, stone);
      this.dome(x, y + s * 0.9, z, s * 0.45, roof);
    },
    shape(outline: import("three").Shape, z: number, deep: number, hex: string) {
      add(new THREE.ExtrudeGeometry(outline, { depth: deep, bevelEnabled: false }), 0, 0, z, hex);
    },
    lamp(x: number, y: number, z: number) {
      lamps.push(x, y, z);
    },
  };
  return { ...tools, position, colour, lamps };
}
type Mason = ReturnType<typeof mason>;

/** A stepped southern tower: storey on storey, each ringed with little shrines, under a round cap. */
function tower(m: Mason, x: number, y: number, z: number, wide: number, deep: number, storeys: number, plan: Plan, rise = 0.27, narrow = 0.4) {
  const { stone, trim, roof } = plan;
  let at = y;
  for (let i = 0; i < storeys; i++) {
    const k = 1 - (i / storeys) * (1 - narrow);
    const [w, d, h] = [wide * k, deep * k, rise * (1 - (i / storeys) * 0.35)];
    m.box(x, at, z, w * 0.93, h * 0.74, d * 0.93, stone);
    m.box(x, at + h * 0.62, z, w, h * 0.14, d, trim);
    const n = Math.max(3, Math.round(w / 0.2));
    for (let j = 0; j < n; j++) {
      const off = ((j + 0.5) / n - 0.5) * w * 0.94;
      const size = (w / n) * 0.62;
      for (const side of [1, -1]) {
        m.box(x + off, at + h * 0.74, z + side * d * 0.44, size, h * 0.3, size * 0.7, j % 2 ? stone : trim);
        m.box(x + off, at + h * 0.08, z + side * d * 0.468, size * 0.42, h * 0.42, 0.012, "#6B3A2C");
      }
      if (off > -d * 0.47 && off < d * 0.47) for (const side of [1, -1]) m.box(x + side * w * 0.44, at + h * 0.74, z + off, size * 0.7, h * 0.3, size, trim);
    }
    if (i % 2 === 0) for (const side of [-1, 1]) m.lamp(x + side * w * 0.2, at + h * 0.4, z + d * 0.48);
    at += h;
  }
  return { top: at, wide: wide * narrow, deep: deep * narrow, roof };
}

/** A curved northern spire, ribbed, with its ribbed stone cushion and pot. */
function spire(m: Mason, x: number, y: number, z: number, w: number, h: number, plan: Plan) {
  const n = 20;
  for (let i = 0; i < n; i++) {
    const t = i / n;
    const k = Math.pow(1 - t * t * 0.86, 0.9) * (1 - t * 0.2);
    const size = w * k;
    m.box(x, y + t * h, z, size, (h / n) * 0.8, size, i % 5 === 4 ? plan.trim : plan.stone);
    m.box(x, y + t * h, z, size * 1.1, (h / n) * 0.62, size * 0.5, plan.stone);
    m.box(x, y + t * h, z, size * 0.5, (h / n) * 0.62, size * 1.1, plan.trim);
  }
  m.turned(x, y + h, z, [[w * 0.12, 0], [w * 0.28, h * 0.02], [w * 0.28, h * 0.06], [w * 0.1, h * 0.085]], plan.roof, 14);
  m.finial(x, y + h * 1.08, z, w * 0.07, "#F2B632");
}

/** Pillared hall in front of a shrine, roofed in shallow steps. */
function hall(m: Mason, x: number, y: number, z: number, w: number, d: number, plan: Plan, steps = 4) {
  const n = Math.max(3, Math.round(w / 0.24));
  for (let i = 0; i < n; i++) {
    const at = ((i + 0.5) / n - 0.5) * w * 0.94;
    m.pole(x + at, y, z + d * 0.46, 0.032, 0.42, plan.trim, 6);
    m.pole(x + at, y, z - d * 0.46, 0.032, 0.42, plan.trim, 6);
  }
  m.box(x, y, z, w * 0.72, 0.42, d * 0.72, plan.stone);
  m.lamp(x - w * 0.18, y + 0.24, z + d * 0.48);
  m.lamp(x + w * 0.18, y + 0.24, z + d * 0.48);
  for (let i = 0; i < steps; i++) m.box(x, y + 0.42 + i * 0.08, z, w * (1.04 - i * (0.8 / steps)), 0.066, d * (1.04 - i * (0.8 / steps)), i % 2 ? plan.stone : plan.trim);
}

function landmark(m: Mason, plan: Plan) {
  const { stone, trim, roof, tall = 1 } = plan;
  const z = -0.9;
  if (plan.kind === "vimana") {
    m.box(0, 0, z + 0.2, 2.9, 0.16, 3.1, trim);
    m.box(0, 0.16, z + 0.2, 2.7, 0.14, 2.9, stone);
    hall(m, 0, 0.3, z + 1.1, 1.5, 1.1, plan);
    const t = tower(m, 0, 0.3, z - 0.3, 1.5, 1.5, tall, plan, 0.29, 0.34);
    m.turned(0, t.top, z - 0.3, [[t.wide * 0.42, 0], [t.wide * 0.42, 0.12], [t.wide * 0.62, 0.16], [t.wide * 0.6, 0.28], [t.wide * 0.34, 0.46], [0.02, 0.54]], roof, 8);
    m.finial(0, t.top + 0.52, z - 0.3, 0.06, "#F2B632");
    for (const side of [-1, 1]) {
      const small = tower(m, side * 1.95, 0, z + 1.2, 0.62, 0.62, 3, plan, 0.22, 0.5);
      m.dome(side * 1.95, small.top, z + 1.2, 0.17, roof, 0.1);
    }
  } else if (plan.kind === "spire") {
    m.box(0, 0, z + 0.2, 3, 0.16, 2.9, trim);
    m.box(0, 0.16, z + 0.2, 2.7, 0.16, 2.6, stone);
    hall(m, 0, 0.32, z + 0.9, 1.4, 1, plan, 5);
    spire(m, 0, 0.32, z - 0.25, 0.95, tall * 1.55, plan);
    for (const side of [-1, 1]) spire(m, side * 1.0, 0.32, z + 0.05, 0.6, tall * 0.92, plan);
  } else if (plan.kind === "stupa") {
    m.turned(0, 0, z, [[1.75, 0], [1.75, 0.2], [1.6, 0.2], [1.6, 0.34], [0, 0.34]], trim, 40);
    const r = 1.28;
    const base = 0.34 + (tall - 1) * 0.55;
    for (let y = 0.34, i = 0; y < base; y += 0.18, i++) m.box(0, y, z, 2.5 - i * 0.14, 0.15, 2.5 - i * 0.14, i % 2 ? trim : stone);
    const line: Point[] = [[r, 0], [r * 1.02, 0.14]];
    for (let i = 1; i <= 12; i++) line.push([Math.cos((i / 12) * Math.PI * 0.44) * r * 1.02, 0.14 + Math.sin((i / 12) * Math.PI * 0.44) * r * 0.86]);
    line.push([0, line.at(-1)![1]]);
    m.turned(0, base, z, line, roof, 36);
    const top = base + 0.14 + r * 0.85;
    m.box(0, top, z, 0.44, 0.24, 0.44, trim);
    m.pole(0, top + 0.24, z, 0.03, 0.5 + tall * 0.42, trim);
    for (let i = 0; i < 2 + Math.round(tall * 2); i++) m.turned(0, top + 0.4 + i * 0.17, z, [[0.3 - i * 0.045, 0], [0.24 - i * 0.04, 0.05], [0.02, 0.07]], "#F2B632", 16);
    for (let i = 0; i < 44; i++) {
      const a = (i / 44) * Math.PI * 2;
      if (Math.abs(Math.sin(a * 2)) < 0.2) continue;
      m.pole(Math.cos(a) * 2.1, 0, z + Math.sin(a) * 2.1, 0.03, 0.34, stone, 4);
    }
    m.turned(0, 0.2, z, [[2.07, 0], [2.13, 0], [2.13, 0.05], [2.07, 0.05]], stone, 44);
    for (const [x, dz, turn] of [[0, 2.15, 0], [2.15, 0, Math.PI / 2], [-2.15, 0, Math.PI / 2]] as const) {
      const [c, s] = [Math.cos(turn), Math.sin(turn)];
      for (const side of [-0.26, 0.26]) m.box(x + side * c, 0, z + dz + side * s, 0.09, 0.86, 0.09, trim);
      for (let i = 0; i < 3; i++) m.box(x, 0.8 + i * 0.13, z + dz, 0.9 - i * 0.08, 0.05, 0.07, trim, turn);
    }
    for (let i = 0; i < 12; i++) m.lamp(Math.cos((i / 12) * 6.283) * 1.66, 0.42, z + Math.sin((i / 12) * 6.283) * 1.66);
  } else if (plan.kind === "domes" || plan.kind === "gurdwara") {
    const gold = plan.kind === "gurdwara";
    if (gold) {
      m.box(0, 0, z, 3.9, 0.05, 3.5, "#2FA7C4");
      m.box(0, 0.05, z + 1.4, 0.44, 0.07, 1.4, stone);
    }
    m.box(0, 0, z, 2.7, 0.22, 2.3, gold ? stone : trim);
    const h = 1.05 * tall;
    m.box(0, 0.22, z, 1.9, h, 1.6, gold ? stone : stone);
    m.box(0, 0.22 + h, z, 2.02, 0.09, 1.72, trim);
    // The tall arched front, with two storeys of niches either side.
    m.box(0, 0.22, z + 0.82, 0.86, h * 1.16, 0.12, trim);
    m.box(0, 0.22, z + 0.885, 0.54, h * 0.78, 0.02, "#5B2B2B");
    m.dome(0, 0.22 + h * 0.56, z + 0.86, 0.26, "#5B2B2B", 0, "#5B2B2B");
    m.lamp(0, 0.6, z + 0.92);
    for (const side of [-1, 1]) {
      for (let i = 0; i < 2; i++) {
        m.box(side * 0.68, 0.32 + i * h * 0.48, z + 0.805, 0.28, h * 0.34, 0.02, "#5B2B2B");
        m.lamp(side * 0.68, 0.42 + i * h * 0.48, z + 0.84);
      }
    }
    const lid = 0.31 + h;
    m.pole(0, lid, z, 0.5, 0.2, trim, 16);
    m.dome(0, lid + 0.2, z, 0.62, roof, gold ? 0.2 : 0.16);
    for (const a of [-1, 1]) {
      for (const b of [-1, 1]) {
        m.kiosk(a * 0.72, lid, z + b * 0.56, 0.34, trim, roof);
        if (!gold) {
          m.pole(a * 1.32, 0.22, z + b * 1.05, 0.1, h * 1.75, trim, 10, 0.07);
          m.box(a * 1.32, 0.22 + h * 1.2, z + b * 1.05, 0.24, 0.04, 0.24, stone);
          m.kiosk(a * 1.32, 0.22 + h * 1.75, z + b * 1.05, 0.2, trim, roof);
        }
      }
    }
  } else if (plan.kind === "fort") {
    // A rock in steps, walls on each, and the palace along the top.
    const steps = [[4.6, 3.3, 0.42], [3.7, 2.6, 0.48], [2.8, 1.9, 0.5]];
    let y = 0;
    steps.forEach(([w, d, h], i) => {
      m.box(0, y, z - 0.35, w, h, d, i === 0 ? "#A8845C" : stone);
      const n = Math.round(w / 0.17);
      for (let j = 0; j < n; j++) m.box(((j + 0.5) / n - 0.5) * w, y + h, z - 0.35 + d / 2 - 0.03, 0.1, 0.1, 0.06, trim);
      for (const side of [-1, 0, 1]) {
        const x = side * (w / 2 - 0.08);
        m.pole(x, y, z - 0.35 + d / 2, 0.24, h + 0.22, stone, 12, 0.19);
        m.lamp(x, y + h * 0.8, z - 0.35 + d / 2 + 0.24);
      }
      y += h;
    });
    m.box(0, y, z - 0.5, 2.1, 0.62, 0.9, trim);
    for (let i = 0; i < 7; i++) {
      const x = (i / 6 - 0.5) * 1.8;
      m.box(x, y + 0.14, z - 0.045, 0.16, 0.3, 0.05, "#7C3F35");
      m.lamp(x, y + 0.3, z - 0.01);
    }
    m.box(0, y + 0.62, z - 0.5, 2.24, 0.06, 1.02, stone);
    for (let i = 0; i < 5; i++) m.kiosk((i / 4 - 0.5) * 1.8, y + 0.68, z - 0.42, i === 2 ? 0.5 : 0.32, trim, roof);
    if (plan.tall) {
      // The nine-storey tower of victory.
      const t = tower(m, 1.75, 1.0, z - 0.1, 0.46, 0.46, 8, plan, 0.22, 0.86);
      m.dome(1.75, t.top, z - 0.1, 0.18, roof);
    }
  } else if (plan.kind === "terrace") {
    for (let i = 0; i < 4; i++) {
      const k = 1 - i * 0.2;
      m.box(0, i * 0.34, z, 3.4 * k, 0.34, 1.5 * k, i % 2 ? trim : stone);
      m.box(0, i * 0.34, z, 1.5 * k, 0.34, 3.1 * k, i % 2 ? trim : stone);
      m.box(0, i * 0.34 + 0.28, z, 3.5 * k, 0.05, 1.6 * k, roof);
      m.box(0, i * 0.34 + 0.28, z, 1.6 * k, 0.05, 3.2 * k, roof);
      for (const side of [-1, 1]) m.lamp(side * 0.4 * k, i * 0.34 + 0.18, z + 1.56 * k);
    }
    spire(m, 0, 1.36, z, 0.9, 1.3, plan);
    for (const [x, d] of [[1.35, 0], [-1.35, 0], [0, 1.2], [0, -1.2]]) m.dome(x, 0.34, z + d, 0.2, trim, 0.05);
  } else {
    // Timber: broad tiled roofs, one above another, on carved posts.
    m.box(0, 0, z, 3.1, 0.16, 2.3, "#B39A78");
    let y = 0.16;
    [[2.5, 1.7], [1.75, 1.2], [1.05, 0.75]].forEach(([w, d]) => {
      m.box(0, y, z, w * 0.8, 0.44, d * 0.78, stone);
      const n = Math.round(w / 0.22);
      for (let i = 0; i <= n; i++) {
        m.pole((i / n - 0.5) * w, y, z + d / 2, 0.03, 0.44, trim, 6);
        if (i % 3 === 1) m.lamp((i / n - 0.5) * w, y + 0.2, z + d * 0.42);
      }
      m.gable(0, y + 0.4, z, w * 1.24, 0.5, d * 1.34, roof);
      y += 0.72;
    });
    for (const side of [-0.32, 0.32]) m.finial(side, y + 0.1, z, 0.045, "#F2B632");
    for (const side of [-1, 1]) {
      m.box(side * 2.15, 0, z + 0.7, 0.9, 0.36, 1.3, stone);
      m.gable(side * 2.15, 0.34, z + 0.7, 1.7, 0.36, 1.2, roof, Math.PI / 2);
    }
  }
}

function townAround(m: Mason, plan: Plan) {
  const { random } = m;
  const plaster = [plan.stone, plan.kind === "gurdwara" ? "#E3B27E" : plan.trim, "#EBD3AE", "#D9A982"];
  const pitched = plan.kind === "timber" || plan.trees === "palm";
  for (let i = 0; i < 150; i++) {
    const a = random() * Math.PI * 2;
    const r = 2.65 + Math.pow(random(), 0.8) * 2.2;
    const [x, z] = [Math.cos(a) * r, Math.sin(a) * r];
    // Leave the road, the walls and the great building's court clear.
    if ((Math.abs(x) < 0.62 && z > 0) || Math.abs(z - GATE.z) < 0.38 || (Math.abs(x) < 2.5 && z < 2.4 && z > -2.7)) continue;
    const [w, d, h] = [0.2 + random() * 0.18, 0.2 + random() * 0.16, 0.15 + random() * 0.16];
    const turn = Math.round(random() * 3) * (Math.PI / 2) + (random() - 0.5) * 0.24;
    m.box(x, 0, z, w, h, d, plaster[i % 4], turn);
    if (pitched) m.gable(x, h, z, w * 1.34, 0.11, d * 1.44, i % 3 ? "#B8623F" : "#9C5236", turn);
    else m.box(x, h, z, w * 1.06, 0.025, d * 1.06, plan.kind === "gurdwara" ? plan.stone : plan.trim, turn);
    if (i % 2) m.lamp(x, h * 0.6, z + d * 0.55);
  }
  for (let i = 0; i < 90; i++) {
    const a = random() * Math.PI * 2;
    const r = 2.4 + Math.pow(random(), 0.6) * 2.7;
    const [x, z] = [Math.cos(a) * r, Math.sin(a) * r];
    if ((Math.abs(x) < 0.7 && z > 0) || Math.abs(z - GATE.z) < 0.3) continue;
    const size = 0.7 + random() * 0.6;
    if (plan.trees === "palm" && i % 4) {
      m.pole(x, 0, z, 0.018, 0.5 * size, "#8A6A48", 5, 0.012);
      for (let j = 0; j < 6; j++) {
        const t = (j / 6) * Math.PI * 2 + i;
        m.gable(x + Math.cos(t) * 0.1 * size, 0.47 * size, z - Math.sin(t) * 0.1 * size, 0.24 * size, 0.045, 0.06 * size, j % 2 ? "#4E8A4B" : "#3C7443", t, 0.3);
      }
    } else {
      m.pole(x, 0, z, 0.022, 0.16 * size, "#7A5A40", 5);
      m.turned(x, 0.1 * size, z, [[0.03, 0], [0.13 * size, 0.06 * size], [0.15 * size, 0.15 * size], [0.09 * size, 0.26 * size], [0.001, 0.3 * size]], ["#4F8B4E", "#3F7747", "#6A9A4C"][i % 3], 7);
    }
  }
}

/** The outer wall and its gate, with the way through left open for the painting. */
function wallAndGate(THREE: Three, m: Mason, plan: Plan) {
  const { stone, trim, roof } = plan;
  const { z, width, height } = GATE;
  const jamb = 0.3;
  const front = width / 2 + jamb;
  for (const side of [-1, 1]) {
    const long = 2.5;
    m.box(side * (front + long / 2), 0, z, long, 0.62, 0.2, stone);
    m.box(side * (front + long / 2), 0.62, z, long, 0.05, 0.25, trim);
    for (let i = 0; i < 15; i++) m.box(side * (front + ((i + 0.5) / 15) * long), 0.67, z, 0.1, 0.09, 0.12, trim);
    m.pole(side * (front + long), 0, z, 0.3, 0.86, stone, 12, 0.26);
    m.pole(side * (front + long), 0.86, z, 0.31, 0.06, trim, 12);
    m.lamp(side * (front + 0.5), 0.45, z + 0.13);
    m.lamp(side * (front + 1.6), 0.45, z + 0.13);
  }
  // One slab with the arch cut out of it.
  const line = archLine(plan.arch);
  const slab = new THREE.Shape();
  const top = height + 0.24;
  slab.moveTo(-front, 0);
  line.forEach(([x, y]) => slab.lineTo((x - 0.5) * width, y * height));
  slab.lineTo(front, 0);
  slab.lineTo(front, top);
  slab.lineTo(-front, top);
  slab.closePath();
  m.shape(slab, z - 0.2, 0.42, stone);
  for (const side of [-1, 1]) {
    m.box(side * (front - 0.05), 0, z + 0.24, 0.1, top, 0.06, trim);
    m.lamp(side * (front - 0.05), height * 0.6, z + 0.3);
  }
  m.box(0, top, z, front * 2.1, 0.08, 0.6, trim);
  if (plan.kind === "vimana") {
    const t = tower(m, 0, top + 0.08, z, front * 1.9, 0.56, 4, plan, 0.23, 0.6);
    m.gable(0, t.top, z, t.wide * 1.1, 0.16, 0.34, roof, 0, 0.04);
    for (let i = 0; i < 5; i++) m.finial((i / 4 - 0.5) * t.wide * 0.9, t.top + 0.14, z, 0.026, "#F2B632");
  } else if (plan.kind === "stupa" || plan.arch === "post") {
    for (let i = 1; i < 3; i++) m.box(0, top + 0.02 + i * 0.17, z, front * (2.5 - i * 0.12), 0.08, 0.2, trim);
    for (const side of [-1, 1]) m.box(side * front * 0.86, top, z, 0.12, 0.42, 0.16, stone);
    m.turned(0, top + 0.44, z, [[0.02, 0], [0.13, 0.05], [0.13, 0.12], [0.02, 0.17]], "#F2B632", 16);
  } else {
    m.box(0, top + 0.08, z, front * 1.9, 0.16, 0.42, stone);
    for (const x of [-front * 0.8, 0, front * 0.8]) m.kiosk(x, top + 0.24, z, x ? 0.26 : 0.36, trim, roof);
  }
}

export interface City {
  group: Group;
  /** 0 is a bare place on the map, 1 the town standing. */
  raise: (k: number) => void;
  /** 0 night, 1 day. */
  light: (day: number, time: number) => void;
  /** The picture in the gate, and which part across it matters most. */
  paint: (picture: Texture, focus: number) => void;
  /**
   * 0 shows the picture at the gate's own size; 1 shows it filling the window,
   * as TravelVeil does, with the gate only a hole it is seen through.
   */
  lock: (k: number, canvas: DOMRect) => void;
  dispose: () => void;
}

export function buildCity(THREE: Three, id: string, pixel: () => number): City {
  const plan = PLANS[id] ?? PLANS["gupta-empire"];
  const m = mason(THREE, [...id].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 2147483646, 7) + 1);
  landmark(m, plan);
  townAround(m, plan);
  wallAndGate(THREE, m, plan);

  const group = new THREE.Group();
  const made: { dispose: () => void }[] = [];
  const keep = <T extends { dispose: () => void }>(thing: T) => (made.push(thing), thing);
  const mesh = (geo: import("three").BufferGeometry, mat: Material) => new THREE.Mesh(keep(geo), keep(mat));

  const uDay = { value: 1 };
  const uTime = { value: 0 };
  const sun = new THREE.Vector3(-0.55, 0.62, 0.56).normalize();
  const built = keep(new THREE.BufferGeometry());
  built.setAttribute("position", new THREE.Float32BufferAttribute(m.position, 3));
  built.setAttribute("color", new THREE.Float32BufferAttribute(m.colour, 3));
  built.computeVertexNormals();
  const stoneMat = keep(new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    // Drawn after the mist round the fields, which ignores depth so the hills cannot slice it.
    transparent: true,
    vertexColors: true,
    uniforms: { uDay, uTime, uSun: { value: sun } },
    vertexShader: /* glsl */ `
      varying vec3 vN; varying vec3 vC; varying vec3 vP;
      void main() { vN = normal; vC = color; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: /* glsl */ `
      uniform float uDay; uniform float uTime; uniform vec3 uSun; varying vec3 vN; varying vec3 vC; varying vec3 vP;
      void main() {
        vec3 n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
        vec3 stone = pow(vC, vec3(0.4545));
        float sun = max(dot(n, uSun), 0.0);
        float up = n.y * 0.5 + 0.5;
        // Lavender in the shade by day, as the atlas has it; at night the town is lit from its own lamps below.
        vec3 day = stone * mix(vec3(0.60, 0.58, 0.74), vec3(1.12, 1.06, 0.96), smoothstep(0.0, 0.75, sun)) + stone * up * 0.06;
        float flick = 0.94 + 0.06 * sin(uTime * 7.0 + vP.x * 9.0 + vP.z * 7.0);
        float lamps = exp(-vP.y * 1.15) * (0.45 + 0.55 * max(n.z, 0.0)) * flick;
        vec3 night = stone * (vec3(0.13, 0.16, 0.36) + vec3(0.20, 0.25, 0.46) * sun) + stone * vec3(1.0, 0.56, 0.22) * lamps * 0.95;
        gl_FragColor = vec4(mix(night, day, uDay), 1.0);
      }`,
  }));
  const town = new THREE.Mesh(built, stoneMat);
  town.renderOrder = 3;
  group.add(town);

  // The ground it stands on, worn paths and all, melting into the map at its rim.
  const ground = mesh(
    new THREE.PlaneGeometry(REACH * 2.5, REACH * 2.5).rotateX(-Math.PI / 2),
    new THREE.ShaderMaterial({
      transparent: true,
      uniforms: { uDay, uTime, uTank: { value: plan.tank && plan.kind !== "gurdwara" ? 1 : 0 } },
      vertexShader: /* glsl */ `varying vec2 vAt; void main() { vAt = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */ `
        uniform float uDay; uniform float uTime; uniform float uTank; varying vec2 vAt;
        float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
        float noise(vec2 p) { vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y); }
        void main() {
          float r = length(vAt);
          float n = noise(vAt * 1.7) * 0.6 + noise(vAt * 6.0) * 0.4;
          vec2 plot = fract(vAt * vec2(0.9, 1.3) + floor(vAt.y * 1.3) * 0.37);
          float bank = smoothstep(0.0, 0.05, plot.x) * smoothstep(1.0, 0.95, plot.x) * smoothstep(0.0, 0.07, plot.y) * smoothstep(1.0, 0.93, plot.y);
          vec3 field = mix(vec3(0.44, 0.66, 0.38), vec3(0.78, 0.74, 0.40), hash(floor(vAt * vec2(0.9, 1.3) + vec2(floor(vAt.y * 1.3) * 0.37, 0.0))));
          field = mix(vec3(0.74, 0.62, 0.42), field, bank);
          vec3 earth = mix(vec3(0.86, 0.70, 0.48), vec3(0.93, 0.80, 0.58), n);
          vec3 col = mix(earth, field, smoothstep(3.6, 4.3, r + n * 0.6));
          float road = smoothstep(0.46, 0.38, abs(vAt.x + sin(vAt.y * 0.8) * 0.05 * step(3.6, vAt.y))) * step(0.4, vAt.y);
          col = mix(col, vec3(0.96, 0.86, 0.68), road * 0.8);
          // A stepped tank to one side of the road.
          vec2 t = abs(vAt - vec2(1.62, 1.72));
          float edge = max(t.x - 0.62, t.y - 0.5);
          float wet = smoothstep(0.0, -0.03, edge) * uTank;
          float steps = smoothstep(0.16, 0.13, edge) * uTank;
          col = mix(col, vec3(0.90, 0.76, 0.56) * (0.82 + 0.18 * step(0.5, fract(edge * 18.0))), steps);
          vec3 water = mix(vec3(0.13, 0.55, 0.66), vec3(0.52, 0.86, 0.90), noise(vAt * 9.0 + uTime * 0.6));
          vec3 night = col * (vec3(0.12, 0.15, 0.33) + vec3(0.95, 0.52, 0.20) * exp(-r * 0.38) * 0.62);
          vec3 darkWater = mix(vec3(0.05, 0.10, 0.26), vec3(1.0, 0.66, 0.30), smoothstep(0.62, 0.9, noise(vAt * vec2(16.0, 5.0) + uTime * 0.7)) * 0.6);
          col = mix(mix(night, darkWater, wet), mix(col, water, wet), uDay);
          gl_FragColor = vec4(col, smoothstep(${(REACH * 1.12).toFixed(2)}, ${(REACH * 0.72).toFixed(2)}, r + n * 0.8));
        }`,
    }),
  );
  ground.position.y = 0.002;
  ground.renderOrder = 2;
  group.add(ground);

  // The painting stands in the gate, a glimpse of what is inside.
  const shape = new THREE.Shape(archLine(plan.arch).map(([x, y]) => new THREE.Vector2((x - 0.5) * GATE.width, y * GATE.height)));
  const doorGeo = new THREE.ShapeGeometry(shape);
  const at = doorGeo.getAttribute("position");
  doorGeo.setAttribute("uv", new THREE.Float32BufferAttribute(Array.from({ length: at.count }, (_, i) => [at.getX(i) / GATE.width + 0.5, at.getY(i) / GATE.height]).flat(), 2));
  const uTex = { value: null as Texture | null };
  const uHas = { value: 0 };
  const uLock = { value: 0 };
  /** Left edge and width of the slice seen in the gate, and the picture's own shape. */
  const uCrop = { value: new THREE.Vector3(0, 1, 16 / 9) };
  /** The canvas in the window: left, foot, and its device pixels per CSS pixel. */
  const uCanvas = { value: new THREE.Vector3() };
  const uWindow = { value: new THREE.Vector2(1, 1) };
  const door = mesh(
    doorGeo,
    new THREE.ShaderMaterial({
      transparent: true,
      uniforms: { uTex, uHas, uLock, uCrop, uCanvas, uWindow },
      vertexShader: /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */ `
        uniform sampler2D uTex; uniform float uHas; uniform float uLock; uniform vec3 uCrop; uniform vec3 uCanvas; uniform vec2 uWindow; varying vec2 vUv;
        void main() {
          vec2 own = vec2(uCrop.x + vUv.x * uCrop.y, vUv.y);
          // object-fit: cover at 50% 25%, worked out in the window.
          vec2 at = (gl_FragCoord.xy / uCanvas.z + uCanvas.xy) / uWindow;
          float shape = uWindow.x / uWindow.y;
          vec2 part = vec2(min(1.0, shape / uCrop.z), min(1.0, uCrop.z / shape));
          vec2 full = vec2(0.5 * (1.0 - part.x), 0.75 * (1.0 - part.y)) + at * part;
          vec3 light = mix(vec3(1.0, 0.72, 0.34), texture2D(uTex, clamp(mix(own, full, uLock), 0.001, 0.999)).rgb, uHas);
          gl_FragColor = vec4(light, 1.0);
        }`,
    }),
  );
  door.position.set(0, 0, GATE.z - 0.1);
  door.renderOrder = 3;
  group.add(door);

  const lampGeo = new THREE.BufferGeometry();
  lampGeo.setAttribute("position", new THREE.Float32BufferAttribute(m.lamps, 3));
  const lampMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uDay, uTime, uPixel: { value: pixel() } },
    vertexShader: /* glsl */ `
      uniform float uDay; uniform float uTime; uniform float uPixel; varying float vA;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * mv;
        // Sized by the town, which is drawn small on the map.
        gl_PointSize = clamp(uPixel * 95.0 * length(modelMatrix[0].xyz) / -mv.z, 3.0 * uPixel, 40.0 * uPixel);
        vA = (1.0 - uDay) * (0.8 + 0.2 * sin(uTime * 6.0 + position.x * 31.0 + position.z * 17.0));
      }`,
    fragmentShader: /* glsl */ `
      varying float vA;
      void main() { float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(vec3(1.0, 0.70, 0.30) * (smoothstep(0.5, 0.0, d) * 0.45 + smoothstep(0.14, 0.04, d)) * vA, 1.0); }`,
  });
  const lamps = new THREE.Points(keep(lampGeo), keep(lampMat));
  lamps.frustumCulled = false;
  lamps.renderOrder = 4;
  group.add(lamps);

  return {
    group,
    raise(k) {
      const up = Math.max(0.001, k);
      town.scale.y = door.scale.y = lamps.scale.y = up;
    },
    paint(picture, focus) {
      const image = picture.image as { width: number; height: number };
      const shape = image.width / image.height;
      const cover = Math.min(1, GATE.width / GATE.height / shape);
      uCrop.value.set(Math.min(1 - cover, Math.max(0, focus - cover / 2)), cover, shape);
      uTex.value = picture;
      uHas.value = 1;
    },
    lock(k, canvas) {
      uLock.value = k;
      uWindow.value.set(window.innerWidth, window.innerHeight);
      uCanvas.value.set(canvas.left, window.innerHeight - canvas.bottom, pixel());
    },
    light(day, time) {
      uDay.value = day;
      uTime.value = time;
    },
    dispose: () => made.forEach((thing) => thing.dispose()),
  };
}
