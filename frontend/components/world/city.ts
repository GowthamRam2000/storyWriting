import type { BufferGeometry, Group, Mesh, ShaderMaterial, Texture, WebGLRenderTarget, WebGLRenderer } from "three";
import CITIES from "@/components/world/cities.json";
import { GRAIN_FRAG, SHADE_FRAG, SHADE_VERT, SHADOW_FRAG, SHADOW_VERT } from "@/components/world/cityShaders";

/**
 * The capitals as models, for the moment the map's camera comes down to one.
 * They are built and lit ahead of time by scripts/cities/build.py; this reads
 * them, colours them and adds the sun.
 */
type Arch = "post" | "horseshoe" | "pointed" | "scallop";

interface Plan {
  arch: Arch;
  /** Walls, carving, and domes or roofs. */
  stone: string;
  trim: string;
  roof: string;
}

const PLANS = CITIES as unknown as Record<string, Plan>;

/** Where the way in stands, and how large it is, in the model's own units. The same in places.py. */
export const GATE = { z: 3.3, width: 0.86, height: 1.24 };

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

/** One capital as it comes off the network, ready to hand to the graphics card. */
export interface CityFile {
  corners: number;
  place: Int16Array;
  normal: Int8Array;
  day: Uint8Array;
  night: Uint8Array;
  faces: Uint32Array;
  lamps: Float32Array;
}

const files = new Map<string, Promise<CityFile>>();
/** Unpacked, each fills a dozen megabytes, so only the last few are kept. */
const KEPT = 3;
/** Lets the page draw a frame between two stretches of unpacking. */
const breathe = () => new Promise((done) => setTimeout(done));

/** Fetches a capital once. A failed try is forgotten, so the next one may work. */
export function loadCity(id: string): Promise<CityFile> {
  const known = files.get(id);
  if (known) {
    files.delete(id);
    files.set(id, known);
    return known;
  }
  const file = (async () => {
    const res = await fetch(`/models/cities/${id in PLANS ? id : "gupta-empire"}.city`);
    if (!res.ok || !res.body) throw new Error(`No model of ${id}: ${res.status}`);
    const raw = await new Response(res.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    const [corners, indices, lamps] = new Uint32Array(raw, 4, 3);
    const bytes = new Uint8Array(raw);
    let at = 16;
    // Each column is kept as the change from one row to the next, its bytes in planes.
    const column = (into: Int16Array | Int8Array | Uint8Array, from: number, every: number, rows: number, width: number) => {
      let v = 0;
      for (let i = 0; i < rows; i++) {
        for (let b = 0; b < width; b++) v += bytes[at + b * rows + i] << (8 * b);
        into[from + i * every] = v;
      }
      at += rows * width;
    };
    const place = new Int16Array(corners * 4);
    const normal = new Int8Array(corners * 4);
    const day = new Uint8Array(corners * 4);
    const night = new Uint8Array(corners * 4);
    const faces = new Uint32Array(indices);
    for (let i = 0; i < 4; i++) column(place, i, 4, corners, 2);
    await breathe();
    for (let i = 0; i < 3; i++) column(normal, i, 4, corners, 1);
    const tint = new Int8Array(corners * 3);
    for (const light of [day, night]) {
      await breathe();
      for (let i = 0; i < 3; i++) column(tint, i, 3, corners, 1);
      for (let i = 0; i < corners; i++) {
        const [y, warm, green] = [tint[i * 3] / 63, tint[i * 3 + 1] / 60, tint[i * 3 + 2] / 60];
        const [g, rest] = [y + green / 2, y - green / 2];
        light[i * 4] = Math.min(255, Math.max(0, (rest + warm / 2) * 255));
        light[i * 4 + 1] = Math.min(255, Math.max(0, g * 255));
        light[i * 4 + 2] = Math.min(255, Math.max(0, (rest - warm / 2) * 255));
      }
      column(light, 3, 4, corners, 1);
    }
    await breathe();
    // Faces count back from the newest corner so far.
    for (let i = 0, high = 0; i < indices; i++) {
      const back = bytes[at + i] | (bytes[at + indices + i] << 8) | (bytes[at + indices * 2 + i] << 16);
      faces[i] = high - back;
      if (!back) high++;
    }
    at += indices * 3;
    return { corners, place, normal, day, night, faces, lamps: new Float32Array(raw.slice(at), 0, lamps * 3) };
  })();
  files.set(id, file);
  if (files.size > KEPT) files.delete(files.keys().next().value!);
  file.catch(() => files.delete(id));
  return file;
}

/** Towards the sun, in the model. The same in build.py, whose daylight leaves the sun itself out. */
const SUN: [number, number, number] = [-0.55, 0.62, 0.56];
/** Half the width the sun's shadows are worked out for. */
const SHADE_REACH = 6.4;

/** Masonry, roof tiles, weathering and carving, drawn once into a texture so they stay clean at any distance. */
function grainOf(THREE: Three, renderer: WebGLRenderer): WebGLRenderTarget {
  const size = 1024;
  const target = new THREE.WebGLRenderTarget(size, size, {
    depthBuffer: false,
    generateMipmaps: true,
    minFilter: THREE.LinearMipmapLinearFilter,
    magFilter: THREE.LinearFilter,
    wrapS: THREE.RepeatWrapping,
    wrapT: THREE.RepeatWrapping,
    anisotropy: Math.min(8, renderer.capabilities.getMaxAnisotropy()),
  });
  const mat = new THREE.ShaderMaterial({ vertexShader: "varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }", fragmentShader: GRAIN_FRAG, depthTest: false, depthWrite: false, blending: THREE.NoBlending });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  quad.frustumCulled = false;
  drawInto(renderer, target, quad, new THREE.Camera());
  quad.geometry.dispose();
  mat.dispose();
  return target;
}

function drawInto(renderer: WebGLRenderer, target: WebGLRenderTarget, thing: Mesh, camera: import("three").Camera) {
  const before = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  renderer.clear();
  renderer.render(thing, camera);
  renderer.setRenderTarget(before);
}

/** What the sun reaches. The town never moves, so once is enough. */
function shadowOf(THREE: Three, renderer: WebGLRenderer, built: BufferGeometry, size: number) {
  const target = new THREE.WebGLRenderTarget(size, size, { depthTexture: new THREE.DepthTexture(size, size, THREE.UnsignedIntType) });
  const depth = target.depthTexture!;
  depth.compareFunction = THREE.LessEqualCompare;
  depth.minFilter = depth.magFilter = THREE.LinearFilter;
  const sun = new THREE.OrthographicCamera(-SHADE_REACH, SHADE_REACH, SHADE_REACH, -SHADE_REACH, 1, 26);
  sun.position.set(...SUN).normalize().multiplyScalar(13);
  sun.lookAt(0, 0.6, 0);
  sun.updateMatrixWorld();
  const mat = new THREE.ShaderMaterial({ vertexShader: SHADOW_VERT, fragmentShader: SHADOW_FRAG, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 });
  const caster = new THREE.Mesh(built, mat);
  caster.frustumCulled = false;
  drawInto(renderer, target, caster, sun);
  mat.dispose();
  const matrix = new THREE.Matrix4().makeTranslation(0.5, 0.5, 0.5).scale(new THREE.Vector3(0.5, 0.5, 0.5)).multiply(sun.projectionMatrix).multiply(sun.matrixWorldInverse);
  return { target, depth, matrix };
}

export interface City {
  group: Group;
  /** How high its tallest roof stands, in the model's own units. */
  top: number;
  /** 0 is a bare place on the map, 1 the town standing. */
  raise: (k: number) => void;
  /** Lays the town course by course: 0 is bare ground, 1 the finished town. */
  build: (k: number) => void;
  /** How many of its lamps and windows are alight at night, 0 to 1, and how bright the moon is beside the usual 1. */
  kindle: (share: number, moon?: number) => void;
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

/** The colours of everything that is not the empire's own stone, in the order kit.py numbers them. */
function palette(THREE: Three, plan: Plan) {
  return [
    plan.stone, plan.trim, plan.roof, "#2C1C1A", "#E3A22C", "#7A4F33", "#BC6440", "#DCC49E", "#5A7F43", "#8F6E4B", "#C93A2C",
    "#D98F26", "#2E7396", "#3A2620", "#8F5C3E", "#8E7C6C", "#DDBE90", "#2E93A8", plan.trim, plan.stone, "#FBF5EA", "#C99468",
  ].map((c) => new THREE.Color(c));
}

export function buildCity(THREE: Three, id: string, file: CityFile, renderer: WebGLRenderer, coarse = false): City {
  const plan = PLANS[id] ?? PLANS["gupta-empire"];
  const pixel = () => renderer.getPixelRatio();
  const group = new THREE.Group();
  const made: { dispose: () => void }[] = [];
  const keep = <T extends { dispose: () => void }>(thing: T) => (made.push(thing), thing);
  const mesh = (geo: BufferGeometry, mat: ShaderMaterial) => new THREE.Mesh(keep(geo), keep(mat));

  const uDay = { value: 1 };
  const uTime = { value: 0 };
  // Far above any roof: a town is whole unless somebody asks to see it built.
  const uCourse = { value: 1e3 };
  const uLit = { value: 1 };
  const uMoon = { value: 1 };
  const built = keep(new THREE.BufferGeometry());
  const place = new THREE.InterleavedBuffer(file.place, 4);
  built.setAttribute("position", new THREE.InterleavedBufferAttribute(place, 3, 0));
  built.setAttribute("aLeaf", new THREE.InterleavedBufferAttribute(place, 1, 3));
  built.setAttribute("normal", new THREE.BufferAttribute(file.normal, 4, true));
  built.setAttribute("aDay", new THREE.BufferAttribute(file.day, 4, true));
  built.setAttribute("aNight", new THREE.BufferAttribute(file.night, 4, true));
  built.setIndex(new THREE.BufferAttribute(file.faces, 1));
  const grain = keep(grainOf(THREE, renderer));
  const shadow = shadowOf(THREE, renderer, built, coarse ? 2048 : 4096);
  keep(shadow.target);
  const stoneMat = keep(
    new THREE.ShaderMaterial({
      side: THREE.DoubleSide,
      // Drawn after the mist round the fields, which ignores depth so the hills cannot slice it.
      transparent: true,
      uniforms: {
        uDay,
        uTime,
        uCourse,
        uLit,
        uMoon,
        uSun: { value: new THREE.Vector3(...SUN).normalize() },
        uGrain: { value: grain.texture },
        uShade: { value: shadow.depth },
        uShadeAt: { value: shadow.matrix },
        uShadeTexel: { value: 1 / shadow.target.width },
        uInk: { value: palette(THREE, plan) },
      },
      vertexShader: SHADE_VERT,
      fragmentShader: SHADE_FRAG,
    }),
  );
  const town = new THREE.Mesh(built, stoneMat);
  town.frustumCulled = false;
  town.renderOrder = 3;
  group.add(town);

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
  lampGeo.setAttribute("position", new THREE.BufferAttribute(file.lamps, 3));
  const lampMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uDay, uTime, uCourse, uLit, uPixel: { value: pixel() } },
    vertexShader: /* glsl */ `
      uniform float uDay; uniform float uTime; uniform float uPixel; uniform float uCourse; uniform float uLit; varying float vA;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * mv;
        // Sized by the town, which is drawn small on the map.
        gl_PointSize = clamp(uPixel * 95.0 * length(modelMatrix[0].xyz) / -mv.z, 3.0 * uPixel, 40.0 * uPixel);
        vA = (1.0 - uDay) * (0.8 + 0.2 * sin(uTime * 6.0 + position.x * 31.0 + position.z * 17.0));
        vA *= step(position.y, uCourse) * step(fract(sin(dot(position.xz, vec2(12.9898, 78.233))) * 43758.5453), uLit);
      }`,
    fragmentShader: /* glsl */ `
      varying float vA;
      void main() { float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(vec3(1.0, 0.70, 0.30) * (smoothstep(0.5, 0.0, d) * 0.45 + smoothstep(0.14, 0.04, d)) * vA, 1.0); }`,
  });
  const lamps = new THREE.Points(keep(lampGeo), keep(lampMat));
  lamps.frustumCulled = false;
  lamps.renderOrder = 4;
  group.add(lamps);

  let top = 0;
  for (let i = 1; i < file.place.length; i += 4) top = Math.max(top, file.place[i]);
  top *= 8 / 32766;

  return {
    group,
    top,
    build(k) {
      uCourse.value = k >= 1 ? 1e3 : k * (top + 0.5) - 0.1;
      door.visible = k > 0.35;
    },
    kindle(share, moon = 1) {
      uLit.value = share;
      uMoon.value = moon;
    },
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
