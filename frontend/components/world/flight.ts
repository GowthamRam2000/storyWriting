import type { PerspectiveCamera, Scene, Sprite, Texture, Vector3, WebGLRenderer } from "three";
import { GATE, buildCity, loadCity, type City } from "@/components/world/city";

type Three = typeof import("three");

/** Where the camera is: how far from the point it looks at, how high, and from which side. */
export interface View {
  dist: number;
  pitch: number;
  yaw: number;
  x: number;
  y: number;
  z: number;
}

export interface Flight {
  /** Moves the camera on; true once the gate's painting covers the screen. */
  step: (dt: number, steer: { x: number; y: number }, day: number, box: DOMRect) => boolean;
  /** 0 to 1. */
  at: () => number;
  /** How far the camera is from what it looks at. */
  far: () => number;
  dispose: () => void;
}

/** The town's size on the map. */
const SCALE = 0.17;
const LIFT = 0.015;
const PUFFS = 15;
const MIST = 16;
/** How far down the thickest cloud is. */
const CLOUDS = 0.3;
/** Seconds a flight can wait there; less than useCapitalFlight's patience. */
const LATE = 1.4;

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export interface Towns {
  /** Gets one capital ready, in place of the last one asked for. */
  prepare: (id: string) => Promise<City | null>;
  /** Hands over the capital, which then belongs to the caller. Waits if it is still on its way. */
  take: (id: string) => Promise<City | null>;
  dispose: () => void;
}

/**
 * Keeps the capital the reader is looking at built and ready, so that choosing
 * it does not start with a wait. Only one: each fills some megabytes.
 */
export function openTowns(THREE: Three, renderer: WebGLRenderer, camera: PerspectiveCamera, coarse: boolean): Towns {
  let now: { id: string; city: Promise<City | null>; dropped: boolean } | null = null;
  const drop = () => {
    if (!now) return;
    now.dropped = true;
    void now.city.then((city) => city?.dispose());
    now = null;
  };
  const prepare = (id: string) => {
    if (now?.id === id) return now.city;
    drop();
    const mine = { id, dropped: false, city: Promise.resolve<City | null>(null) };
    mine.city = loadCity(id)
      .then(async (file) => {
        if (mine.dropped) return null;
        const city = buildCity(THREE, id, file, renderer, coarse);
        const scene = new THREE.Scene();
        scene.add(city.group);
        await renderer.compileAsync(scene, camera).catch(() => undefined);
        scene.remove(city.group);
        return city;
      })
      .catch((error) => {
        console.warn("This capital's model did not load; the picture opens over the map instead", error);
        if (now === mine) now = null;
        return null;
      });
    now = mine;
    return mine.city;
  };
  return {
    prepare,
    take(id) {
      const city = prepare(id);
      now = null;
      return city;
    },
    dispose: drop,
  };
}

/**
 * One soft heap of cloud, worked out once and shared by every puff. Not drawn
 * on a canvas: Safari adds noise to what it reads back from one, and in the
 * faint edges of a cloud that shows as coloured speckle.
 */
function cloudTexture(THREE: Three): Texture {
  const n = 128;
  const thick = new Float32Array(n * n);
  let s = 11;
  const random = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 46; i++) {
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(random()) * 37;
    const [cx, cy, size] = [64 + Math.cos(a) * r, 60 + Math.sin(a) * r * 0.55, 10 + random() * 17];
    for (let y = Math.max(0, Math.floor(cy - size)); y < Math.min(n, cy + size); y++) {
      for (let x = Math.max(0, Math.floor(cx - size)); x < Math.min(n, cx + size); x++) {
        const puff = 0.34 * Math.max(0, 1 - Math.hypot(x - cx, y - cy) / size);
        thick[y * n + x] += (1 - thick[y * n + x]) * puff;
      }
    }
  }
  const pixels = new Uint8Array(n * n * 4).fill(255);
  thick.forEach((v, i) => (pixels[i * 4 + 3] = Math.round(v * 255)));
  const texture = new THREE.DataTexture(pixels, n, n);
  texture.magFilter = texture.minFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

/**
 * From high over the map down to one capital: through the clouds, once round
 * the town while it rises, and along the road in at its gate. The painting in
 * the gate ends up exactly where TravelVeil draws it, so the two can be swapped
 * without a seam.
 */
export function startFlight(
  THREE: Three,
  { town, seat, image, focus, camera, scene, from, seconds }: {
    town: Promise<City | null>;
    seat: Vector3;
    image: string;
    focus: number;
    camera: PerspectiveCamera;
    scene: Scene;
    from: View;
    seconds: number;
  },
): Flight {
  let city: City | null = null;
  let time = 0;
  let gone = false;
  let painting: Texture | null = null;
  void town.then((built) => {
    if (gone || !built) return built?.dispose();
    // Too late to fly in properly: the picture is about to open over the clouds.
    if (time > seconds * CLOUDS + LATE) return built.dispose();
    city = built;
    city.group.scale.setScalar(SCALE);
    city.group.position.set(seat.x, seat.y + LIFT, seat.z);
    city.raise(0);
    if (painting) city.paint(painting, focus);
    scene.add(city.group);
  });
  new THREE.TextureLoader()
    .loadAsync(image)
    .then((texture) => {
      if (gone) return texture.dispose();
      painting = texture;
      city?.paint(texture, focus);
    })
    // The gate keeps its plain light, and TravelVeil shows the picture itself.
    .catch(() => undefined);

  const side = seat.x > 0 ? -1 : 1;
  // An upright screen sees a narrow slice, so it stands further off.
  const back = Math.max(1, 1.1 / camera.aspect);
  const ground = seat.y + LIFT;
  const stops: { t: number; view: View }[] = [
    { t: 0, view: from },
    { t: 0.42, view: { dist: 2.15 * back, pitch: 0.56, yaw: 1.05 * side, x: seat.x, y: ground + 0.12, z: seat.z } },
    { t: 0.73, view: { dist: 1.2 * Math.sqrt(back), pitch: 0.2, yaw: 0.3 * side, x: seat.x, y: ground + 0.17, z: seat.z + 0.22 } },
    { t: 1, view: { dist: 0.4 * SCALE * Math.min(1, 1.5 / camera.aspect), pitch: 0.01, yaw: 0, x: seat.x, y: ground + 0.36 * SCALE, z: seat.z + (GATE.z - 0.1) * SCALE } },
  ];
  // Distance is followed by ratio, or the fall would crawl at the top and slam at the bottom.
  const values = stops.map(({ view }) => [Math.log(view.dist), view.pitch, view.yaw, view.x, view.y, view.z]);
  const slopes = values.map((v, i) =>
    v.map((_, k) => {
      if (i === 0) return 0;
      const [a, b] = [Math.max(0, i - 1), Math.min(stops.length - 1, i + 1)];
      return (values[b][k] - values[a][k]) / (stops[b].t - stops[a].t);
    }),
  );
  const viewAt = (t: number): View => {
    let i = 0;
    while (i < stops.length - 2 && t > stops[i + 1].t) i++;
    const span = stops[i + 1].t - stops[i].t;
    const s = (t - stops[i].t) / span;
    const [s2, s3] = [s * s, s * s * s];
    const [dist, pitch, yaw, x, y, z] = values[i].map(
      (v, k) =>
        (2 * s3 - 3 * s2 + 1) * v + (s3 - 2 * s2 + s) * span * slopes[i][k] + (3 * s2 - 2 * s3) * values[i + 1][k] + (s3 - s2) * span * slopes[i + 1][k],
    );
    const view = { dist: Math.exp(dist), pitch, yaw, x, y, z };
    if (i > 0) return view;
    // Still falling: the capital moves to the middle as it grows, instead of sliding out of the picture first.
    const left = Math.pow(view.dist / from.dist, 1.5) * (1 - s2 * s);
    return { ...view, x: seat.x + (from.x - seat.x) * left, y: stops[1].view.y + (from.y - stops[1].view.y) * left, z: seat.z + (from.z - seat.z) * left };
  };
  const look = new THREE.Vector3();
  const place = (v: View, to: Vector3) =>
    to.set(v.x + Math.sin(v.yaw) * Math.cos(v.pitch) * v.dist, v.y + Math.sin(v.pitch) * v.dist, v.z + Math.cos(v.yaw) * Math.cos(v.pitch) * v.dist);

  const heap = cloudTexture(THREE);
  const puffs: { sprite: Sprite; size: number; low: boolean }[] = [];
  let s = 5;
  const random = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const addPuff = (size: number, low: boolean) => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: heap, transparent: true, depthWrite: false, depthTest: !low, opacity: 0, rotation: (random() - 0.5) * 0.7 }));
    sprite.scale.set(size * 1.5, size, 1);
    sprite.renderOrder = low ? 1 : 5;
    scene.add(sprite);
    puffs.push({ sprite, size, low });
    return sprite.position;
  };
  const right = new THREE.Vector3();
  for (let i = 0; i < PUFFS; i++) {
    // Strung along the way down, close enough to be flown through.
    const v = viewAt(0.13 + (i / PUFFS) * 0.27);
    const p = place(v, addPuff(v.dist * (0.34 + random() * 0.3), false));
    right.set(Math.cos(v.yaw), 0, -Math.sin(v.yaw));
    const across = (i % 2 ? 1 : -1) * (0.08 + random() * 0.3) * v.dist * Math.min(1, camera.aspect);
    p.addScaledVector(right, across);
    p.y -= v.dist * (0.02 + random() * 0.16);
  }
  for (let i = 0; i < MIST; i++) {
    // Low mist lies round the fields, open towards the road.
    const a = Math.PI * (-0.28 + (i / (MIST - 1)) * 1.56);
    const r = 0.98 + random() * 0.34;
    addPuff(0.42 + random() * 0.3, true).set(seat.x + Math.cos(a) * r, ground + 0.06 + random() * 0.05, seat.z - Math.sin(a) * r);
  }
  const night = new THREE.Color("#4A5796");
  const white = new THREE.Color("#FFFFFF");

  let t = 0;
  let far = from.dist;
  let risen = 0;
  const hand = { x: 0, y: 0 };
  return {
    at: () => t,
    far: () => far,
    step(dt, steer, day, box) {
      time += dt;
      // A town still on its way over the network is waited for in the clouds. If it does not come, useCapitalFlight's patience ends this.
      t = Math.min(city ? 1 : CLOUDS, t + dt / seconds);
      const rate = 1 - Math.exp(-dt * 4);
      hand.x += (steer.x - hand.x) * rate;
      hand.y += (steer.y - hand.y) * rate;
      const free = smooth(0.1, 0.4, t) * (1 - smooth(0.66, 0.92, t));
      const v = viewAt(t);
      v.yaw += hand.x * 0.6 * free;
      v.pitch = Math.max(0.01, v.pitch + hand.y * 0.26 * free);
      far = v.dist;
      place(v, camera.position);
      camera.near = Math.max(0.004, v.dist * 0.05);
      camera.lookAt(look.set(v.x, v.y, v.z));

      if (city) {
        risen = Math.min(smooth(0.2, 0.52, t), risen + dt * 1.6);
        city.raise(risen);
        city.light(day, time);
        city.lock(smooth(0.72, 0.92, t), box);
      }
      for (const { sprite, size, low } of puffs) {
        const away = sprite.position.distanceTo(camera.position);
        const near = smooth(low ? 0.2 : 0.08, low ? 0.75 : 0.7, away / size);
        sprite.material.opacity = near * (low ? 0.8 * smooth(0.24, 0.45, t) : 0.92 * smooth(0.02, 0.14, t) * (1 - smooth(0.4, 0.56, t)));
        sprite.material.color.lerpColors(night, white, day);
      }
      // By now the picture covers the window whatever the shape of the gate.
      return t >= 0.955;
    },
    dispose() {
      gone = true;
      if (city) scene.remove(city.group);
      city?.dispose();
      painting?.dispose();
      for (const { sprite } of puffs) {
        scene.remove(sprite);
        sprite.material.dispose();
      }
      heap.dispose();
    },
  };
}
