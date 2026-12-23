"use client";

import { useEffect, useRef } from "react";
import type { EraBand } from "@/lib/empires";

/** What the flight needs to know about one empire. */
export interface FlightStop {
  id: string;
  image: string;
  focus: number;
  color: string;
  year: number;
  band: EraBand;
}

const MAX_DPR = 2;
const MOTES = 150;
/** The gate stands this far away when it first shows. */
const FAR = 24;
const FOV = 50;
/** The gate's middle, from the foot of the screen: in the sky's lower half, over the words. */
const EYE = 0.56;
/** Once nothing has moved for this long the air settles and drawing stops. */
const SETTLE_S = 4;

const VERT = /* glsl */ `
  void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
`;

/**
 * One empire's painting with its year standing in the sky, behind the
 * buildings. The same picture fills the screen or the opening of a gate: it is
 * placed by where the pixel is, not by the surface it is drawn on.
 */
const WORLD = /* glsl */ `
  precision highp float;
  uniform sampler2D uTex;
  uniform sampler2D uFront;
  uniform sampler2D uSky;
  uniform float uHasFront;
  uniform vec2 uRes;
  uniform vec2 uScale;
  uniform vec2 uBias;
  uniform vec2 uLean;
  uniform vec3 uShade;
  /** Year: its box from the top of the screen, and where buildings may cover it. */
  uniform vec3 uYear;
  /** How far into this painting the camera has pushed, 0 at rest. */
  uniform float uPush;
  /** Above 1 the painting is still a long way off, seen through the gate. */
  uniform float uAway;
  uniform float uTime;
  uniform float uNight;
  uniform float uGlow;
  uniform vec3 uTint;

  vec2 place(vec2 uv) { return uv * uScale + uBias; }
  float outline(vec2 p) { return texture2D(uFront, vec2(clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront; }
  float depthAt(vec2 p) {
    float spread = texture2D(uFront, vec2(0.502 + clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront;
    return max(spread, smoothstep(0.45, 0.0, p.y) * 0.7);
  }
  float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p) {
    vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
  }

  void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    vec2 eye = vec2(0.5, ${EYE});
    vec2 seen = eye + (uv - eye) * uAway;
    // What is near rushes outward first, so the picture opens up around the gate.
    vec2 p = place(seen);
    for (int i = 0; i < 2; i++) {
      float d = depthAt(p);
      vec2 at = eye + (seen - eye) / (1.0 + uPush * (0.35 + d * 1.5));
      p = place(at) + uLean * (d - 0.3);
    }
    vec3 col = texture2D(uTex, clamp(p, 0.002, 0.998)).rgb;
    float front = smoothstep(0.35, 0.65, outline(p));

    // Slow light from the upper left, behind whatever stands in front.
    vec2 q = p * vec2(1.78, 1.0);
    float across = dot(q, normalize(vec2(0.86, 0.5)));
    float beam = smoothstep(0.45, 0.85, noise(vec2(across * 6.0 + uTime * 0.06, uTime * 0.08)) * 0.7 + noise(vec2(across * 15.0, 4.0)) * 0.3);
    col += vec3(1.0, 0.85, 0.55) * beam * smoothstep(0.2, 0.9, uv.y) * (1.0 - front) * 0.13;

    // The sky darkens under the year, as the plain page has it.
    float down = 1.0 - uv.y;
    float dusk = down < 0.3 ? mix(0.62, 0.2, down / 0.3) : mix(0.2, 0.0, clamp((down - 0.3) / 0.16, 0.0, 1.0));
    float cover = front * smoothstep(uYear.y, uYear.z, down);
    vec2 ink = vec2(uv.x, 1.0 - down / uYear.x);
    vec4 year = ink.y > 0.0 ? texture2D(uSky, ink) : vec4(0.0);
    vec3 sky = mix(col, uShade, dusk);
    sky = sky * (1.0 - year.a) + year.rgb;
    col = mix(sky, mix(col, uShade, dusk * 0.55), cover);

    // While the years fall away on a first visit, only they are lit.
    vec3 dim = col * vec3(0.2, 0.22, 0.36);
    col = mix(col, mix(dim, col, year.a * (1.0 - cover)), uNight);
    col += (uTint * 0.35 + vec3(0.55, 0.36, 0.14)) * uGlow * exp(-dot(uv - eye, uv - eye) * 5.0);
    col += (hash(uv * uRes + 0.5) - 0.5) * 0.022;
    gl_FragColor = vec4(col, 1.0);
  }
`;

function rgb(hex: string): [number, number, number] {
  const v = parseInt(/^#?([0-9a-f]{6})$/i.exec(hex)?.[1] ?? "FFB627", 16);
  return [((v >> 16) & 255) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255];
}

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

type Three = typeof import("three");

/** Half the width of the way through a gate, at a height from 0 (sill) to 3.7 (crown). */
const HALF = 1;
const SPRING = 2.5;
const CROWN = 3.7;

/**
 * Each age built its doorways differently: post and beam at Sanchi, the
 * horseshoe of the rock-cut halls, then arches cut into scallops. Points run up
 * the left side, over, and down the right.
 */
function opening(band: EraBand): [number, number][] {
  const side: [number, number][] = [];
  if (band === "ancient") {
    side.push([-HALF, 0], [-HALF, 2.9], [-HALF * 0.82, 3.15], [-HALF * 0.82, 3.4], [-HALF * 0.55, 3.6], [0, 3.66]);
  } else if (band === "classical") {
    side.push([-HALF * 0.86, 0], [-HALF * 0.86, 2.2]);
    for (let i = 0; i <= 14; i++) {
      const a = Math.PI * 1.17 - (i / 14) * (Math.PI * 0.67);
      side.push([Math.cos(a) * HALF * 1.02, 2.72 + Math.sin(a) * HALF * (i > 11 ? 1.02 + (i - 11) * 0.03 : 1.02)]);
    }
  } else {
    // Scallops along a pointed arch.
    side.push([-HALF, 0], [-HALF, SPRING]);
    const cusps = 4;
    for (let c = 0; c < cusps; c++) {
      for (let i = 0; i <= 6; i++) {
        const t = (c + i / 6) / cusps;
        const a = t * (Math.PI / 2);
        const dip = 1 - 0.13 * (1 - Math.abs(Math.sin((i / 6) * Math.PI)));
        side.push([-Math.cos(a) * HALF * dip, SPRING + Math.pow(Math.sin(a), 0.92) * (CROWN - SPRING) * dip]);
      }
    }
    side.push([0, CROWN]);
  }
  const right = side.slice(0, -1).reverse().map(([x, y]): [number, number] => [-x, y]);
  return [...side, ...right];
}

/** Weathered stone with a carved band of lotuses, drawn once and repeated. */
function carving(THREE: Three) {
  const size = 512;
  const make = (relief: boolean) => {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = size;
    const pen = canvas.getContext("2d")!;
    pen.fillStyle = relief ? "#808080" : "#E9DCCB";
    pen.fillRect(0, 0, size, size);
    for (let i = 0; i < 2600; i++) {
      const v = Math.random();
      pen.fillStyle = v > 0.5 ? `rgba(255,248,235,${v * 0.1})` : `rgba(60,35,25,${v * 0.22})`;
      pen.beginPath();
      pen.arc(Math.random() * size, Math.random() * size, 1 + Math.random() * 7, 0, 7);
      pen.fill();
    }
    const cut = relief ? "#1c1c1c" : "rgba(92,54,34,0.4)";
    const lit = relief ? "#e8e8e8" : "rgba(255,244,222,0.4)";
    const mark = (draw: () => void, width: number) => {
      for (const [style, off] of [[lit, 2.5], [cut, 0]] as const) {
        pen.save();
        pen.translate(off, off);
        pen.strokeStyle = style;
        pen.lineWidth = width;
        draw();
        pen.restore();
      }
    };
    for (const y of [10, 118, 138, 374, 394, 502]) mark(() => { pen.beginPath(); pen.moveTo(-4, y); pen.lineTo(size + 4, y); pen.stroke(); }, 6);
    // Lotuses in the broad band, beads and petals in the narrow ones.
    for (let i = 0; i < 2; i++) {
      const [cx, cy] = [128 + i * 256, 256];
      for (let k = 0; k < 12; k++) {
        const a = (k / 12) * Math.PI * 2;
        mark(() => { pen.beginPath(); pen.ellipse(cx + Math.cos(a) * 58, cy + Math.sin(a) * 58, 32, 13, a, 0, 7); pen.stroke(); }, 5);
      }
      mark(() => { pen.beginPath(); pen.arc(cx, cy, 24, 0, 7); pen.stroke(); }, 7);
      mark(() => { pen.beginPath(); pen.arc(cx, cy, 104, 0, 7); pen.stroke(); }, 5);
    }
    for (let i = 0; i < 8; i++) {
      for (const y of [64, 448]) mark(() => { pen.beginPath(); pen.moveTo(i * 64, y + 36); pen.quadraticCurveTo(i * 64 + 4, y - 34, i * 64 + 32, y - 40); pen.quadraticCurveTo(i * 64 + 60, y - 34, i * 64 + 64, y + 36); pen.stroke(); }, 5);
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.anisotropy = 4;
    if (!relief) tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  };
  return { map: make(false), bumpMap: make(true) };
}

/** A carved gateway with a row of lamps lit around its opening, and the opening itself to look through. */
function buildGate(THREE: Three, band: EraBand, portal: import("three").Material, stone: import("three").Material, flame: import("three").Material, halo: import("three").Material) {
  const gate = new THREE.Group();
  const points = opening(band).map(([x, y]) => new THREE.Vector2(x, y));
  const add = (geometry: import("three").BufferGeometry, x: number, y: number, z: number, material = stone) => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    gate.add(mesh);
    return mesh;
  };

  const extrude = (wide: number, top: number, depth: number, z: number) => {
    const wall = new THREE.Shape([
      new THREE.Vector2(-wide, 0),
      new THREE.Vector2(wide, 0),
      new THREE.Vector2(wide, top),
      new THREE.Vector2(-wide, top),
    ]);
    wall.holes.push(new THREE.Path(points));
    add(new THREE.ExtrudeGeometry(wall, { depth, bevelEnabled: true, bevelSize: 0.035, bevelThickness: 0.035, bevelSegments: 1, curveSegments: 4 }), 0, 0, z);
  };
  // Two walls, one behind the other, so the doorway has a reveal to fly past.
  extrude(1.42, 4.1, 0.3, 0);
  extrude(1.62, 4.35, 0.34, -0.42);

  // Pillars: turned stone, with rings, on square feet.
  const profile = [[0.2, 0], [0.2, 0.18], [0.13, 0.24], [0.13, 0.7], [0.17, 0.76], [0.17, 0.86], [0.12, 0.92], [0.115, 1.9], [0.16, 1.97], [0.16, 2.08], [0.12, 2.14], [0.12, 2.75], [0.18, 2.86], [0.24, 3.02], [0.24, 3.12]].map(([r, y]) => new THREE.Vector2(r, y));
  const pillar = new THREE.LatheGeometry(profile, 14);
  for (const side of [-1, 1]) {
    add(pillar, side * 1.36, 0.25, 0.52);
    add(new THREE.BoxGeometry(0.54, 0.25, 0.54), side * 1.36, 0.125, 0.52);
    add(new THREE.BoxGeometry(0.6, 0.16, 0.6), side * 1.36, 3.45, 0.52);
  }

  // The top: long curved beams for the oldest, stepped courses for the rest.
  if (band === "ancient") {
    for (let i = 0; i < 3; i++) {
      const w = 2.25 - i * 0.14;
      const beam = new THREE.Shape();
      beam.moveTo(-w, 0.06);
      beam.quadraticCurveTo(0, 0.26, w, 0.06);
      beam.lineTo(w, 0.3);
      beam.quadraticCurveTo(0, 0.5, -w, 0.3);
      add(new THREE.ExtrudeGeometry(beam, { depth: 0.36, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 1 }), 0, 3.98 + i * 0.6, 0.2);
      for (const side of [-1, 1]) {
        const scroll = add(new THREE.CylinderGeometry(0.2, 0.2, 0.44, 18), side * w, 4.16 + i * 0.6, 0.38);
        scroll.rotation.x = Math.PI / 2;
        if (i < 2) add(new THREE.BoxGeometry(0.16, 0.34, 0.24), side * 0.72, 4.46 + i * 0.6, 0.38);
      }
    }
    add(new THREE.TorusGeometry(0.24, 0.06, 8, 24), 0, 6.02, 0.38);
  } else {
    const steps = band === "classical" ? 4 : 5;
    for (let i = 0; i < steps; i++) {
      add(new THREE.BoxGeometry(3.7 - i * 0.62, 0.2, 0.95 - i * 0.12), 0, 4.45 + i * 0.32, 0.12);
      add(new THREE.BoxGeometry(3.4 - i * 0.62, 0.13, 0.78 - i * 0.1), 0, 4.61 + i * 0.32, 0.12);
      for (const side of [-1, 1]) add(new THREE.SphereGeometry(0.11, 10, 8), side * (1.7 - i * 0.31), 4.62 + i * 0.32, 0.4);
    }
    const crown = 4.45 + steps * 0.32;
    const dome = band === "modern" ? new THREE.SphereGeometry(0.42, 18, 12) : new THREE.SphereGeometry(0.34, 14, 10);
    add(dome, 0, crown + 0.2, 0.12).scale.y = band === "modern" ? 1.15 : 0.62;
    add(new THREE.ConeGeometry(0.08, 0.5, 8), 0, crown + 0.72, 0.12);
  }

  // A causeway up to it, so it stands somewhere, with lamps along both sides.
  const lamps: import("three").Vector3[] = [];
  const road = new THREE.PlaneGeometry(2.5, 26);
  const uv = road.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2, uv.getY(i) * 20);
  add(road, 0, -0.02, 13.4).rotation.x = -Math.PI / 2;
  for (const side of [-1, 1]) {
    const kerb = new THREE.BoxGeometry(0.22, 0.2, 26);
    add(kerb, side * 1.36, 0.02, 13.8);
    for (let i = 0; i < 12; i++) lamps.push(new THREE.Vector3(side * 1.36, 0.2, 1.6 + i * 1.9));
  }
  // And on the edge of the way through.
  const path = new THREE.CurvePath<import("three").Vector2>();
  for (let i = 1; i < points.length; i++) path.add(new THREE.LineCurve(points[i - 1], points[i]));
  const count = 23;
  for (let i = 0; i <= count; i++) {
    const at = path.getPointAt(0.06 + (i / count) * 0.88);
    lamps.push(new THREE.Vector3(at.x * 1.07, 0.12 + at.y * 1.018, 0.4));
  }
  const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(0.034, 8, 6), flame, lamps.length);
  const m = new THREE.Matrix4();
  lamps.forEach((lamp, i) => bulbs.setMatrixAt(i, m.makeTranslation(lamp)));
  gate.add(bulbs);
  gate.add(new THREE.Points(new THREE.BufferGeometry().setFromPoints(lamps), halo));

  const through = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(points)), portal);
  through.position.z = -0.4;
  gate.add(through);
  return gate;
}

/**
 * The phone home in three dimensions. Between one empire and the next stands a
 * gateway: a swipe carries the camera into the painting, through the gate, and
 * out into the next. It draws over the plain stage under it, which stays for
 * readers without WebGL, on a slow phone, or who asked for less motion or data.
 */
export function TimeFlight({
  stops,
  place,
  fallingYear,
  falling,
  diving,
  light,
  onLive,
}: {
  stops: FlightStop[];
  /** Where the list has been scrolled to, in stops. */
  place: React.RefObject<number>;
  /** The year shown while time falls away on a first visit. */
  fallingYear: React.RefObject<number>;
  falling: boolean;
  /** An empire was chosen: go into its painting. */
  diving: boolean;
  light: boolean;
  /** The canvas has something to show, or has not. */
  onLive: (live: boolean) => void;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const live = useRef({ stops, falling, diving, onLive });
  const wake = useRef<() => void>(() => {});
  const recolour = useRef<() => void>(() => {});
  useEffect(() => {
    live.current = { stops, falling, diving, onLive };
    wake.current();
  });
  useEffect(() => recolour.current(), [light]);

  useEffect(() => {
    const host = hostRef.current;
    const stage = host?.parentElement;
    if (!host || !stage) return;
    const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;
    if (saveData) return;
    let disposed = false;
    let cleanup = () => {};

    const start = async () => {
      const [THREE] = await Promise.all([import("three"), document.fonts.ready]);
      if (disposed) return;
      const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
      let dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR);
      renderer.setPixelRatio(dpr);
      const canvas = renderer.domElement;
      canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(FOV, 1, 0.05, 60);
      const plain = (source: TexImageSource) => {
        const tex = new THREE.Texture(source as HTMLImageElement);
        tex.minFilter = tex.magFilter = THREE.LinearFilter;
        tex.generateMipmaps = false;
        tex.needsUpdate = true;
        return tex;
      };
      const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
      blank.needsUpdate = true;

      // The year is written once for both sides of the gate.
      const sheet = document.createElement("canvas");
      const pen = sheet.getContext("2d")!;
      let sky = plain(sheet);
      sky.premultiplyAlpha = true;

      const both = {
        uSky: { value: sky },
        uRes: { value: new THREE.Vector2(1, 1) },
        uLean: { value: new THREE.Vector2() },
        uShade: { value: new THREE.Vector3() },
        uYear: { value: new THREE.Vector3(0.3, 0.2, 0.25) },
        uTime: { value: 0 },
        uNight: { value: 0 },
      };
      const world = () => {
        const uniforms = {
          ...both,
          uTex: { value: blank as import("three").Texture },
          uFront: { value: blank as import("three").Texture },
          uHasFront: { value: 0 },
          uScale: { value: new THREE.Vector2(1, 1) },
          uBias: { value: new THREE.Vector2() },
          uPush: { value: 0 },
          uAway: { value: 1 },
          uGlow: { value: 0 },
          uTint: { value: new THREE.Vector3() },
        };
        return { uniforms, material: new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: WORLD, uniforms }) };
      };
      const near = world();
      const next = world();

      // The painting around the gate: a sheet across the far end of the view.
      const back = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), near.material);
      back.position.z = -50;
      scene.add(back);

      const carved = carving(THREE);
      const stone = new THREE.MeshStandardMaterial({ ...carved, bumpScale: 7, color: "#C9A582", roughness: 0.88, metalness: 0 });
      const flame = new THREE.MeshBasicMaterial({ color: "#FFE0A0" });
      const dot = document.createElement("canvas");
      dot.width = dot.height = 64;
      const dotPen = dot.getContext("2d")!;
      const glow = dotPen.createRadialGradient(32, 32, 0, 32, 32, 32);
      glow.addColorStop(0, "rgba(255,214,140,1)");
      glow.addColorStop(0.25, "rgba(255,170,70,0.5)");
      glow.addColorStop(1, "rgba(255,140,40,0)");
      dotPen.fillStyle = glow;
      dotPen.fillRect(0, 0, 64, 64);
      const dotTex = new THREE.CanvasTexture(dot);
      const halo = new THREE.PointsMaterial({ map: dotTex, size: 0.34, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
      const ambient = new THREE.HemisphereLight("#C9D6FF", "#7A5238", 1.25);
      const sun = new THREE.DirectionalLight("#FFE6C4", 2.3);
      sun.position.set(-4, 6, 8);
      const lamp = new THREE.PointLight("#FFB565", 5, 9, 1.6);
      lamp.position.set(0, 0, 1);
      scene.add(ambient, sun, lamp);

      const gates = new Map<EraBand, import("three").Group>();
      const gateFor = (band: EraBand) => {
        let gate = gates.get(band);
        if (!gate) {
          gate = buildGate(THREE, band, next.material, stone, flame, halo);
          gate.visible = false;
          gates.set(band, gate);
          scene.add(gate);
        }
        return gate;
      };

      // Dust in the air between: points at rest, streaks at speed.
      const seeds = Array.from({ length: MOTES }, () => new THREE.Vector3((Math.random() - 0.5) * 9, (Math.random() - 0.5) * 14, Math.random()));
      const specks = new THREE.BufferGeometry();
      specks.setAttribute("position", new THREE.BufferAttribute(new Float32Array(MOTES * 3), 3));
      const streaks = new THREE.BufferGeometry();
      streaks.setAttribute("position", new THREE.BufferAttribute(new Float32Array(MOTES * 6), 3));
      const speckMat = new THREE.PointsMaterial({ map: dotTex, size: 0.09, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending });
      const streakMat = new THREE.LineBasicMaterial({ color: "#FFCB7A", transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
      const dust = new THREE.Points(specks, speckMat);
      const lines = new THREE.LineSegments(streaks, streakMat);
      dust.frustumCulled = lines.frustumCulled = false;
      dust.renderOrder = lines.renderOrder = 5;
      scene.add(dust, lines);

      // Paintings: taken from the plain stage, which has already fetched them.
      type Picture = { art: import("three").Texture; front: import("three").Texture | null; aspect: number };
      const pictures = new Map<string, Picture>();
      const files = new Map<string, HTMLImageElement>();
      /** Null until it has arrived. */
      const fetched = (src: string) => {
        let img = files.get(src);
        if (!img) {
          img = new Image();
          img.decoding = "async";
          img.onload = img.onerror = () => wake.current();
          img.src = src;
          files.set(src, img);
        }
        return img.complete ? img : null;
      };
      const pictureOf = (i: number): Picture | null => {
        const stop = live.current.stops[i];
        if (!stop) return null;
        const have = pictures.get(stop.id);
        if (have) return have;
        // Its address only: the element on the page reports the size it is laid out at, not its own.
        const src = stage.querySelector<HTMLImageElement>(`[data-stop="${i}"] img`)?.currentSrc;
        const img = src ? fetched(src) : null;
        const mask = fetched(stop.image.replace(/\.jpg$/, "-front.webp"));
        if (!src || !img?.naturalWidth || !mask) return null;
        files.delete(src);
        const picture = { art: plain(img), front: mask.naturalWidth ? plain(mask) : null, aspect: img.naturalWidth / img.naturalHeight };
        renderer.initTexture(picture.art);
        pictures.set(stop.id, picture);
        return picture;
      };
      const forget = (at: number) => {
        for (const [id, picture] of pictures) {
          const i = live.current.stops.findIndex((s) => s.id === id);
          if (Math.abs(i - at) <= 3) continue;
          picture.art.dispose();
          picture.front?.dispose();
          pictures.delete(id);
        }
      };

      let [w, h] = [0, 0];
      /** The same crop as .stream-art, so changing over does not move the picture. */
      const dress = (side: ReturnType<typeof world>, i: number, picture: Picture) => {
        const stop = live.current.stops[i];
        const boxH = h * 1.18;
        const boxW = (boxH * 16) / 9;
        const left = Math.min(0, Math.max(w - boxW, w / 2 - boxW * stop.focus));
        const sx = w / boxW / 1.02;
        const sy = h / boxH / 1.02;
        const bx = (-left / boxW - 0.5) / 1.02 + 0.5;
        const topAt = (0.09 / 1.18 - 0.5) / 1.02 + 0.5;
        const by = 1 - topAt - sy;
        // The picture covers its box.
        const over = picture.aspect / (16 / 9);
        const [cx, cy] = over > 1 ? [1 / over, 1] : [1, over];
        side.uniforms.uScale.value.set(sx * cx, sy * cy);
        side.uniforms.uBias.value.set((bx - 0.5) * cx + 0.5, (by - 0.5) * cy + 0.5);
        side.uniforms.uTex.value = picture.art;
        side.uniforms.uFront.value = picture.front ?? blank;
        side.uniforms.uHasFront.value = picture.front ? 1 : 0;
        side.uniforms.uTint.value.set(...rgb(stop.color));
      };

      let written = "";
      let type = { size: 0, top: 0, family: "serif", ink: "#fff", shade: "7 10 31" };
      const readType = () => {
        const year = stage.querySelector<HTMLElement>(".stream-year");
        if (!year) return;
        const css = getComputedStyle(year);
        type = { size: parseFloat(css.fontSize), top: parseFloat(css.top), family: css.fontFamily, ink: css.color, shade: css.getPropertyValue("--shade").trim() || "7 10 31" };
        const [r, g, b] = type.shade.split(/\s+/).map((n) => Number(n) / 255);
        both.uShade.value.set(r, g, b);
        written = "";
      };
      const write = (value: number) => {
        const digits = String(Math.max(1, Math.abs(Math.round(value))));
        const age = value < 0 ? "BCE" : "CE";
        if (written === digits + age) return;
        written = digits + age;
        const s = sheet.width / w;
        pen.setTransform(s, 0, 0, s, 0, 0);
        pen.clearRect(0, 0, w, h);
        pen.textAlign = "center";
        pen.textBaseline = "alphabetic";
        pen.fillStyle = type.ink;
        pen.shadowColor = `rgb(${type.shade} / 0.5)`;
        const line = (text: string, size: number, top: number, leading: number, spacing: number) => {
          pen.font = `400 ${size}px ${type.family}`;
          if ("letterSpacing" in pen) pen.letterSpacing = `${size * spacing}px`;
          const box = pen.measureText(text);
          const up = box.fontBoundingBoxAscent;
          pen.shadowBlur = type.size * 0.14 * s;
          pen.shadowOffsetY = type.size * 0.02 * s;
          pen.fillText(text, w / 2 + (size * spacing) / 2, top + (size * leading - up - box.fontBoundingBoxDescent) / 2 + up);
        };
        line(digits, type.size, type.top, 0.9, -0.03);
        const small = type.size * 0.16;
        line(age, small, type.top - small * 1.2, 1.2, 0.02);
        sky.needsUpdate = true;
      };

      const resize = () => {
        w = host.clientWidth;
        h = host.clientHeight;
        if (!w || !h) return;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        both.uRes.value.set(w * dpr, h * dpr);
        readType();
        const foot = Math.min(h, type.top + type.size * 1.15);
        const s = Math.min(dpr, 2);
        // A texture cannot change size once it is on the card.
        sky.dispose();
        sheet.width = Math.round(w * s);
        sheet.height = Math.round(foot * s);
        sky = plain(sheet);
        sky.premultiplyAlpha = true;
        both.uSky.value = sky;
        written = "";
        const yearFoot = type.top + type.size * 0.82;
        both.uYear.value.set(foot / h, (yearFoot - type.size * 0.3) / h, (yearFoot - type.size * 0.12) / h);
        const tall = 2 * Math.tan((FOV * Math.PI) / 360) * 50;
        back.scale.set(tall * camera.aspect * 1.02, tall * 1.02, 1);
        wake.current();
      };

      let raf = 0;
      let last = 0;
      let still = 0;
      let at = place.current;
      let dive = 0;
      let sampled = 0;
      let slow = 0;
      let shown = false;
      const tone = new THREE.Color();
      const lean = new THREE.Vector2();
      const leanGoal = new THREE.Vector2();
      const show = (yes: boolean) => {
        if (shown === yes) return;
        shown = yes;
        if (yes && !canvas.isConnected) host.appendChild(canvas);
        live.current.onLive(yes);
      };
      const giveUp = () => {
        show(false);
        disposed = true;
        cleanup();
      };

      const frame = (now: number) => {
        raf = requestAnimationFrame(frame);
        const dt = last ? Math.min((now - last) / 1000, 0.1) : 0.016;
        last = now;
        const p = live.current;
        const end = p.stops.length - 1;
        const goal = Math.min(end, Math.max(0, place.current));

        // A slow phone gets fewer pixels, then the plain stage: a stutter breaks the spell.
        if (shown && sampled < 80) {
          sampled++;
          if (dt > 0.034) slow++;
          if (sampled === 80 && slow > 28) {
            if (dpr <= 1) return giveUp();
            dpr = Math.max(1, dpr - 0.5);
            renderer.setPixelRatio(dpr);
            resize();
            sampled = slow = 0;
          }
        }

        // The camera has weight: it follows the thumb and glides on after a flick.
        const before = at;
        at = Math.abs(goal - at) > 1.6 ? goal : at + (goal - at) * (1 - Math.exp(-dt * 11));
        if (Math.abs(goal - at) < 0.0006) at = goal;
        const speed = Math.abs(at - before) / dt;
        lean.lerp(leanGoal, 1 - Math.exp(-dt * 5));
        both.uNight.value += ((p.falling ? 1 : 0) - both.uNight.value) * (1 - Math.exp(-dt * (p.falling ? 9 : 2.4)));
        dive = p.diving ? Math.min(1, dive + dt / 0.55) : 0;

        const moving = at !== before || p.falling || both.uNight.value > 0.01 || p.diving || lean.distanceTo(leanGoal) > 0.002;
        still = moving ? 0 : still + dt;
        const breath = 1 - smooth(SETTLE_S - 1.5, SETTLE_S, still);
        const waiting = !pictureOf(Math.round(at));
        if (still > SETTLE_S && shown && !waiting) {
          cancelAnimationFrame(raf);
          raf = 0;
          return;
        }
        both.uTime.value += dt * breath;
        const t = both.uTime.value;

        const from = Math.min(end, Math.floor(at));
        const part = at - from;
        const here = pictureOf(from);
        const there = pictureOf(from + 1);
        if (part < 0.02) pictureOf(from - 1);
        if (!here || (part > 0.001 && !there)) return show(false);
        forget(from);

        const a = p.stops[from];
        const b = p.stops[Math.min(end, from + 1)];
        write(p.falling ? fallingYear.current : a.year + (b.year - a.year) * smooth(0.15, 0.85, part));
        both.uLean.value.set(-lean.x * 0.03 + Math.sin(t * 0.35) * 0.006, lean.y * 0.012 + Math.sin(t * 0.27 + 1) * 0.004);

        // Into this painting, slowly and then all at once.
        const flight = smooth(0, 1, part) * 0.35 + part * 0.65;
        dress(near, from, here);
        near.uniforms.uPush.value = flight * flight * 2.6 + dive * dive * 1.6;
        near.uniforms.uGlow.value = dive * 0.7;
        const through = part > 0.001 && there !== null;
        gates.forEach((g) => (g.visible = false));
        if (through && there) {
          dress(next, from + 1, there);
          next.uniforms.uAway.value = 1 + 0.75 * Math.pow(1 - flight, 1.5);
          next.uniforms.uGlow.value = Math.exp(-((flight - 0.72) ** 2) / 0.02) * 0.6;
          const gate = gateFor(b.band);
          gate.visible = true;
          const depth = 0.08 + FAR * Math.pow(1 - smooth(0, 0.97, flight) * 0.35 - flight * 0.65, 1.7);
          const tall = 2 * Math.tan((FOV * Math.PI) / 360) * depth;
          // It rises out of the haze rather than popping in.
          const grown = smooth(0.17, 0.36, flight);
          gate.scale.setScalar(grown);
          gate.position.set(-lean.x * 0.25 * depth * 0.1, (EYE - 0.5) * tall - 2.05 * grown, -depth);
          gate.rotation.y = lean.x * 0.16 + Math.sin(from * 2.4) * 0.22 * smooth(0, 1, (depth - 1) / 10);
          stone.color.set("#CBAA88").lerp(tone.set(b.color), 0.14);
          lamp.position.set(0, (EYE - 0.5) * tall, -depth + 1.3);
          halo.size = 0.32 + Math.sin(t * 9) * 0.02;
          // Past the gate there is only the next painting.
          if (flight > 0.985) gate.visible = false;
        }
        back.material = through && flight > 0.985 ? next.material : near.material;

        // Dust streams past as fast as the camera goes.
        const rush = p.falling ? 1.6 : Math.min(2.2, speed);
        const run = at * 1.7 + (p.falling ? t * 1.1 : 0) + t * 0.012;
        const spots = specks.attributes.position.array as Float32Array;
        const tails = streaks.attributes.position.array as Float32Array;
        seeds.forEach((seed, i) => {
          // Never right at the eye, where one speck would cover a figure of the year.
          const z = -14 + ((((seed.z + run) % 1) + 1) % 1) * 11.6;
          const x = seed.x + Math.sin(t * 0.4 + i) * 0.12;
          const y = seed.y + Math.sin(t * 0.3 + i * 1.7) * 0.16;
          spots.set([x, y, z], i * 3);
          tails.set([x, y, z, x, y, z - rush * 1.1], i * 6);
        });
        specks.attributes.position.needsUpdate = streaks.attributes.position.needsUpdate = true;
        streakMat.opacity = Math.min(0.5, rush * 0.24);

        renderer.render(scene, camera);
        show(true);
      };

      wake.current = () => {
        still = 0;
        if (raf || disposed || document.hidden) return;
        last = 0;
        raf = requestAnimationFrame(frame);
      };
      const onHidden = () => {
        if (document.hidden) {
          cancelAnimationFrame(raf);
          raf = 0;
        } else wake.current();
      };
      const onScroll = () => wake.current();

      // A thumb pulled sideways, or the phone tipped in the hand, looks around the painting.
      let grip: number | null = null;
      const onDown = (e: PointerEvent) => {
        grip = e.clientX;
        wake.current();
      };
      const onMove = (e: PointerEvent) => {
        if (grip === null) return;
        leanGoal.x = Math.max(-1, Math.min(1, ((e.clientX - grip) / w) * 2.2));
        wake.current();
      };
      const onUp = () => {
        grip = null;
        leanGoal.x = 0;
        wake.current();
      };
      let level: { beta: number; gamma: number } | null = null;
      const onTilt = (e: DeviceOrientationEvent) => {
        if (e.beta === null || e.gamma === null || grip !== null) return;
        level ??= { beta: e.beta, gamma: e.gamma };
        // What counts as level drifts to however the phone is being held.
        level.beta += (e.beta - level.beta) * 0.01;
        level.gamma += (e.gamma - level.gamma) * 0.01;
        const x = Math.max(-1, Math.min(1, (e.gamma - level.gamma) / 22));
        const y = Math.max(-1, Math.min(1, (e.beta - level.beta) / 22));
        if (Math.hypot(x - leanGoal.x, y - leanGoal.y) < 0.04) return;
        leanGoal.set(x, y);
        wake.current();
      };
      // iPhones ask permission for this with a dialog, which no opening is worth.
      const tilts = typeof DeviceOrientationEvent !== "undefined" && !("requestPermission" in DeviceOrientationEvent);

      const section = stage.parentElement!;
      const ro = new ResizeObserver(resize);
      const onLost = (e: Event) => {
        e.preventDefault();
        giveUp();
      };
      canvas.addEventListener("webglcontextlost", onLost);
      document.addEventListener("visibilitychange", onHidden);
      section.addEventListener("scroll", onScroll, { passive: true, capture: true });
      section.addEventListener("pointerdown", onDown);
      window.addEventListener("pointermove", onMove, { passive: true });
      window.addEventListener("pointerup", onUp);
      window.addEventListener("pointercancel", onUp);
      if (tilts) window.addEventListener("deviceorientation", onTilt);
      recolour.current = () => {
        readType();
        wake.current();
      };

      cleanup = () => {
        cancelAnimationFrame(raf);
        raf = 0;
        wake.current = recolour.current = () => {};
        ro.disconnect();
        canvas.removeEventListener("webglcontextlost", onLost);
        document.removeEventListener("visibilitychange", onHidden);
        section.removeEventListener("scroll", onScroll, { capture: true });
        section.removeEventListener("pointerdown", onDown);
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        window.removeEventListener("pointercancel", onUp);
        window.removeEventListener("deviceorientation", onTilt);
        pictures.forEach((x) => (x.art.dispose(), x.front?.dispose()));
        scene.traverse((o) => (o as import("three").Mesh).geometry?.dispose());
        [near.material, next.material, stone, flame, halo, speckMat, streakMat, dotTex, carved.map, carved.bumpMap, sky, blank].forEach((x) => x.dispose());
        renderer.dispose();
        renderer.forceContextLoss();
        canvas.remove();
      };

      resize();
      ro.observe(host);
      // Built before the first swipe needs them, a little at a time.
      for (const band of new Set(live.current.stops.map((s) => s.band))) {
        await new Promise((r) => setTimeout(r, 60));
        if (disposed) return;
        const gate = gateFor(band);
        gate.visible = true;
        renderer.compile(scene, camera);
        gate.visible = false;
      }
      wake.current();
    };

    // After the page itself has settled.
    const timer = setTimeout(() => start().catch((err) => console.warn("The 3D stage could not start", err)), 200);
    return () => {
      disposed = true;
      clearTimeout(timer);
      live.current.onLive(false);
      cleanup();
    };
    // Everything that changes is read through refs.
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return <div ref={hostRef} aria-hidden className="stream-flight" />;
}
