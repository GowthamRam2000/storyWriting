import type { Group, Scene } from "three";
import { toWorld } from "@/lib/geo";

type Three = typeof import("three");

/**
 * Sea routes the stories' ports are known for, as places to sail between and
 * not surveyed tracks. A route is drawn only in the years its trade is best
 * known, which `note` tells the reader.
 */
export const LANES: { from: number; to: number; ships: number; note: string; way: [number, number][] }[] = [
  { from: -300, to: 700, ships: 3, note: "Ships sail from Tamralipti down to Sri Lanka", way: [[88, 21.4], [86.9, 19.2], [84.2, 16.6], [82.4, 13.2], [82.2, 9.6], [81.7, 8.5]] },
  { from: -50, to: 300, ships: 4, note: "Pepper leaves Muziris for the Red Sea", way: [[75.9, 10.1], [73.6, 10.6], [69.6, 11.2], [65.5, 12], [62.6, 12.6]] },
  { from: 950, to: 1300, ships: 4, note: "Chola ships cross from Nagapattinam to Southeast Asia", way: [[80.2, 10.7], [83.6, 9.7], [88.4, 8], [93.2, 6.6], [98, 5.8]] },
  { from: 1200, to: 1600, ships: 4, note: "Calicut sells pepper to ships from Arabia", way: [[75.4, 11.2], [72.8, 12.2], [69, 13.6], [65.4, 15.2], [62.6, 16.4]] },
  { from: 1570, to: 1750, ships: 4, note: "Cotton cloth leaves Surat for Arabia and Persia", way: [[72.3, 21], [70.6, 19.8], [68.2, 20.4], [65.4, 22], [62.6, 23]] },
];

export const lanesIn = (year: number) => LANES.filter((l) => year >= l.from && year <= l.to);

export interface Ships {
  /** `away` hides them: they are drawn far larger than life, and a flight comes down among them. */
  step: (dt: number, year: number, day: number, size: number, away: boolean) => void;
  dispose: () => void;
}

const DOTS = 90;
/** Seconds from port to port. */
const PASSAGE = 26;

/** A hull with one slanting sail, bow towards +x. */
function dhow(THREE: Three) {
  const hull = [
    [-0.5, 0.16, 0.13], [0.42, 0.14, 0.1], [0.3, 0, 0], [-0.5, 0.16, 0.13], [0.3, 0, 0], [-0.4, 0, 0],
    [-0.5, 0.16, -0.13], [0.3, 0, 0], [0.42, 0.14, -0.1], [-0.5, 0.16, -0.13], [-0.4, 0, 0], [0.3, 0, 0],
    [0.42, 0.14, 0.1], [0.72, 0.24, 0], [0.3, 0, 0], [0.42, 0.14, -0.1], [0.3, 0, 0], [0.72, 0.24, 0],
    [-0.5, 0.16, 0.13], [-0.5, 0.16, -0.13], [0.42, 0.14, 0.1], [0.42, 0.14, 0.1], [-0.5, 0.16, -0.13], [0.42, 0.14, -0.1],
  ];
  const sail = [[0.46, 0.24, 0.06], [-0.3, 1.16, 0], [-0.46, 0.26, 0.2], [0.02, 0.18, 0.02], [0.06, 0.18, 0], [0.06, 0.86, 0]];
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute([...hull, ...sail].flat(), 3));
  geo.setAttribute("aSail", new THREE.Float32BufferAttribute([...hull.map(() => 0), ...sail.map((_, i) => (i < 3 ? 1 : 0))], 1));
  return geo;
}

/** Little ships on the sea, and the dotted line each route leaves on a chart. */
export function launchShips(THREE: Three, scene: Scene): Ships {
  const hull = dhow(THREE);
  const uDay = { value: 0 };
  const uTime = { value: 0 };
  const lanes = LANES.map((lane, n) => {
    const curve = new THREE.CatmullRomCurve3(lane.way.map(([lon, lat]) => { const [x, z] = toWorld(lon, lat); return new THREE.Vector3(x, 0.03, z); }));
    const uShown = { value: 0 };
    const paint = new THREE.ShaderMaterial({
      side: THREE.DoubleSide,
      transparent: true,
      uniforms: { uDay, uShown },
      vertexShader: /* glsl */ `attribute float aSail; varying float vSail; varying float vUp; void main() { vSail = aSail; vUp = position.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */ `
        uniform float uDay; uniform float uShown; varying float vSail; varying float vUp;
        void main() {
          vec3 day = mix(vec3(0.42, 0.21, 0.13), vec3(1.0, 0.97, 0.90) - vUp * 0.10, vSail);
          // A lamp at the foot of the mast lights the sail from below.
          vec3 night = mix(vec3(0.16, 0.09, 0.16), mix(vec3(1.0, 0.72, 0.36), vec3(0.74, 0.50, 0.52), vUp), vSail);
          gl_FragColor = vec4(mix(night, day, uDay), uShown);
        }`,
    });
    const dots = new THREE.BufferGeometry();
    dots.setAttribute("position", new THREE.Float32BufferAttribute(curve.getSpacedPoints(DOTS).flatMap((p) => p.toArray()), 3));
    dots.setAttribute("aAt", new THREE.Float32BufferAttribute(Array.from({ length: DOTS + 1 }, (_, i) => i / DOTS), 1));
    const ink = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { uDay, uTime, uShown, uPixel: { value: Math.min(window.devicePixelRatio || 1, 2) } },
      vertexShader: /* glsl */ `
        attribute float aAt; uniform float uTime; uniform float uPixel; uniform float uShown; varying float vA;
        void main() {
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          gl_PointSize = 2.6 * uPixel;
          // The line draws itself out from the port, and a brighter stretch runs along it.
          vA = smoothstep(aAt - 0.02, aAt + 0.02, uShown * 1.05) * (0.5 + 0.5 * smoothstep(0.82, 1.0, cos((aAt - uTime * 0.05) * 18.85)));
        }`,
      fragmentShader: /* glsl */ `
        uniform float uDay; varying float vA;
        void main() { float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(mix(vec3(1.0, 0.86, 0.62), vec3(0.09, 0.27, 0.46), uDay), vA * smoothstep(0.5, 0.3, d)); }`,
    });
    const group: Group = new THREE.Group();
    const track = new THREE.Points(dots, ink);
    track.renderOrder = 1;
    group.add(track);
    const fleet = Array.from({ length: lane.ships }, (_, i) => {
      const ship = new THREE.Mesh(hull, paint);
      ship.renderOrder = 2;
      group.add(ship);
      return { ship, phase: (i + n * 0.37) / lane.ships };
    });
    group.visible = false;
    scene.add(group);
    return { lane, curve, uShown, paint, dots, ink, group, fleet };
  });

  const at = new THREE.Vector3();
  const ahead = new THREE.Vector3();
  return {
    step(dt, year, day, size, away) {
      uTime.value += dt;
      uDay.value = day;
      for (const { lane, curve, uShown, group, fleet } of lanes) {
        const goal = year >= lane.from && year <= lane.to ? 1 : 0;
        uShown.value += (goal - uShown.value) * (dt ? 1 - Math.exp(-dt * 1.8) : 1);
        group.visible = uShown.value > 0.01 && !away;
        if (!group.visible) continue;
        for (const { ship, phase } of fleet) {
          // Out and home again, slowing into each port.
          const lap = (uTime.value / (PASSAGE * 2) + phase) % 1;
          const out = lap < 0.5;
          const run = out ? lap * 2 : 2 - lap * 2;
          const u = 0.02 + 0.96 * (run * run * (3 - 2 * run));
          curve.getPointAt(u, at);
          curve.getPointAt(Math.min(1, Math.max(0, u + (out ? 0.01 : -0.01))), ahead);
          ship.position.copy(at);
          ship.rotation.set(Math.sin(uTime.value * 1.3 + phase * 9) * 0.07, Math.atan2(-(ahead.z - at.z), ahead.x - at.x), Math.sin(uTime.value * 1.7 + phase * 20) * 0.05);
          ship.scale.setScalar(size * (0.75 + 0.25 * uShown.value));
        }
      }
    },
    dispose() {
      hull.dispose();
      for (const l of lanes) {
        scene.remove(l.group);
        [l.paint, l.dots, l.ink].forEach((thing) => thing.dispose());
      }
    },
  };
}
