"use client";

import { useEffect, useRef, useState, type RefObject } from "react";
import { AROUND, PAINTING_FOCUS, REACH, RELIEF, SEATS, WORLD_H, WORLD_W, lightOf, toWorld } from "@/lib/geo";
import {
  EMBER_FRAG,
  EMBER_VERT,
  HEIGHT_POWER,
  HEIGHT_SCALE,
  LAND_FRAG,
  LAND_VERT,
  MAX_FIRES,
  SKY_FRAG,
  SKY_VERT,
  TILE_SIZE,
  noiseTile,
} from "@/components/world/worldShaders";
import type { Ships } from "@/components/world/ships";
import type { Flight, Towns, startFlight } from "@/components/world/flight";
import { useThemeStore } from "@/stores/themeStore";
import { cn } from "@/lib/utils";

// The map shows the land from the snows of Ladakh and the Karakoram (37.1°N), as high as they
// stand, to the tip of Sri Lanka (5.8°N), with this many pixels of sea to spare.
const FIT_NORTH = toWorld(0, 37.9)[1];
const FIT_PEAKS = HEIGHT_SCALE * 0.6;
const FIT_SOUTH = toWorld(0, 5.8)[1];
/** The far side of Arunachal Pradesh, which an upright tablet would cut off. */
const FIT_EAST = toWorld(97.4, 27.5);
const FIT_AIR = 16;
/** How steeply the map is looked down on. Any flatter, and the Himalaya hides Kashmir behind it. */
const PITCH = 0.98;
const EMBERS_PER_FIRE = 26;
// Coasts and contour lines are drawn in the shader, where MSAA cannot help, so
// they need the screen's real pixels. Phones are 3x; past 2x the gain is invisible.
const MAX_DPR = 2;
/** How long a capital is looked at before its town is fetched. */
const READY_MS = { mouse: 500, touch: 1100 };

export interface WorldFire {
  id: string;
  color?: string;
  /** 0 (dark) to 1 (burning); the world eases towards it. */
  power: number;
  /** 0 to 1 of its widest reach (REACH in lib/geo.ts), drawn as a glow over the land. */
  reach?: number;
}

interface World3DProps {
  /** Stable order and length; at most MAX_FIRES. */
  fires: WorldFire[];
  /** Hex light for the sky and shoreline: the mood of the era. */
  mood: string;
  /** Turns the stars. Any number that grows with time. */
  spin?: number;
  focusId?: string | null;
  /** Set to fly down to a capital and in at its gate, just before leaving the page. */
  dive?: { id: string; image: string; seconds: number } | null;
  /** The flight is over. `inside`: the painting already fills the window, as TravelVeil draws it. */
  onLanded?: (inside: boolean) => void;
  /** DOM markers by empire id, moved every frame to sit on their fire. */
  markers: RefObject<Map<string, HTMLElement>>;
  /** Moves the map off centre, as a fraction of the viewport, to clear text. */
  shift?: { x: number; y: number };
  /** Lean in towards the focused capital, as the tour does. */
  close?: boolean;
  /** The clear strip the land must fit, in pixels from the top; for upright screens, where words cover the rest. */
  band?: { top: number; bottom: number } | null;
  /** 0 is high above the map, 1 is the usual place: the way down during the opening. */
  approach?: number;
  /** The year for the ships at sea; without one the sea stays empty. */
  seaYear?: number;
  /** The map can be seen, in 3D or flat. */
  onReady?: () => void;
  className?: string;
}

/**
 * The subcontinent in relief, lit by the capitals that are burning; in the
 * light theme, a printed atlas sheet of the same relief.
 * The canvas is decoration for assistive tech: the caller's real buttons are
 * passed in as `markers` and positioned over the terrain each frame. Without
 * WebGL the markers fall back to a flat projection over a drawn map.
 */
export function World3D({
  fires,
  mood,
  spin = 0,
  focusId = null,
  dive = null,
  onLanded,
  markers,
  shift = { x: 0, y: 0 },
  close = false,
  band = null,
  approach = 1,
  seaYear,
  onReady,
  className,
}: World3DProps) {
  const day = useThemeStore((s) => (s.theme === "light" ? 1 : 0));
  const hostRef = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"loading" | "live" | "flat">("loading");
  // The render loop reads the latest props from here, so nothing re-creates GL.
  const live = useRef({ fires, mood, spin, focusId, dive, shift, day, close, band, approach, seaYear, onReady, onLanded });
  useEffect(() => {
    live.current = { fires, mood, spin, focusId, dive, shift, day, close, band, approach, seaYear, onReady, onLanded };
  });

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let disposed = false;
    let cleanup = () => {};

    // Flat fallback: place markers over the shaded map image by percentage.
    const goFlat = () => {
      if (disposed) return;
      setState("flat");
      live.current.onReady?.();
      const place = () => {
        const box = host.getBoundingClientRect();
        const size = Math.min(box.width * 0.9, box.height * 0.8);
        const cx = box.width * (0.5 + live.current.shift.x);
        const cy = box.height * (0.46 + live.current.shift.y);
        markers.current?.forEach((el, id) => {
          const seat = SEATS[id];
          if (!seat) return;
          const [x, z] = toWorld(seat.lon, seat.lat);
          el.style.transform = `translate3d(${cx + (x / WORLD_W) * size * (WORLD_W / WORLD_H)}px, ${cy + (z / WORLD_H) * size}px, 0)`;
          el.style.visibility = "visible";
        });
      };
      place();
      const ro = new ResizeObserver(place);
      ro.observe(host);
      cleanup = () => ro.disconnect();
    };

    import("three")
      .then(async (THREE) => {
        if (disposed) return;
        let renderer: import("three").WebGLRenderer;
        try {
          renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
        } catch {
          goFlat();
          return;
        }
        const loader = new THREE.TextureLoader();
        const [relief, india] = await Promise.all([
          loader.loadAsync(RELIEF.src),
          // Without it the map still works, just with no outline.
          loader.loadAsync(RELIEF.india).catch(() => new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1)),
        ]);
        india.needsUpdate = true;
        if (disposed) {
          relief.dispose();
          india.dispose();
          renderer.dispose();
          return;
        }

        const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
        const coarse = window.matchMedia("(pointer: coarse)").matches;
        let dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR);
        renderer.setPixelRatio(dpr);
        const canvas = renderer.domElement;
        canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
        host.appendChild(canvas);

        const image = relief.image as HTMLImageElement;
        const heightAt = heightSampler(image);
        const terrain = new THREE.CanvasTexture(enlarge(image));
        terrain.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());

        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 200);

        const firePos = Array.from({ length: MAX_FIRES }, () => new THREE.Vector3(0, 0, 0));
        const fireColor = Array.from({ length: MAX_FIRES }, () => new THREE.Vector3(1, 0.7, 0.2));
        const fireY = new Array<number>(MAX_FIRES).fill(0);
        const seats = new Map<string, import("three").Vector3>();
        live.current.fires.slice(0, MAX_FIRES).forEach((fire, i) => {
          const seat = SEATS[fire.id];
          if (!seat) return;
          const [x, z] = toWorld(seat.lon, seat.lat);
          const y = heightAt((x + WORLD_W / 2) / WORLD_W, (z + WORLD_H / 2) / WORLD_H);
          firePos[i].set(x, z, 0);
          fireY[i] = y;
          const c = new THREE.Color(lightOf(fire.color));
          c.convertLinearToSRGB();
          fireColor[i].set(c.r, c.g, c.b);
          seats.set(fire.id, new THREE.Vector3(x, y, z));
        });

        const moodNow = new THREE.Color(live.current.mood).convertLinearToSRGB();
        const moodVec = new THREE.Vector3(moodNow.r, moodNow.g, moodNow.b);
        const moodGoal = moodVec.clone();
        const uTime = { value: 0 };
        const uDown = { value: 0 };
        const uMood = { value: moodVec };
        const uDay = { value: live.current.day };
        const uFirePos = { value: firePos };
        const uFireColor = { value: fireColor };
        const uReach = {
          value: Array.from({ length: MAX_FIRES }, (_, i) => {
            const area = REACH[live.current.fires[i]?.id];
            const [x, z] = area ? toWorld(area.lon, area.lat) : [0, 0];
            return new THREE.Vector4(x, z, 0.01, 0);
          }),
        };

        const landGeo = new THREE.PlaneGeometry(WORLD_W, WORLD_H, coarse ? 200 : 320, coarse ? 190 : 306);
        landGeo.rotateX(-Math.PI / 2);
        const grains = new THREE.DataTexture(noiseTile(), TILE_SIZE, TILE_SIZE, THREE.RedFormat);
        grains.wrapS = grains.wrapT = THREE.RepeatWrapping;
        grains.magFilter = THREE.LinearFilter;
        grains.minFilter = THREE.LinearMipmapLinearFilter;
        grains.generateMipmaps = true;
        grains.needsUpdate = true;
        const landMat = new THREE.ShaderMaterial({
          vertexShader: LAND_VERT,
          fragmentShader: LAND_FRAG,
          transparent: true,
          uniforms: {
            uRelief: { value: terrain },
            uIndia: { value: india },
            uSite: { value: new THREE.Vector4(0, 0, 0, 0) },
            uTexel: { value: new THREE.Vector2(1 / image.width, 1 / image.height) },
            uOuter: { value: 0 },
            uNoise: { value: grains },
            uAround: { value: 0 },
            uTime,
            uFar: { value: 40 },
            uDown,
            uMood,
            uDay,
            uFirePos,
            uFireColor,
            uReach,
            uSpread: { value: live.current.fires.some((f) => f.reach !== undefined) ? 1 : 0 },
          },
        });
        const land = new THREE.Mesh(landGeo, landMat);
        scene.add(land);

        // The lands beyond come once the map is up, so they never hold it back.
        let around: import("three").Mesh | null = null;
        const openAround = async () => {
          const wide = await loader.loadAsync(AROUND.src);
          const sheet = wide.image as HTMLImageElement;
          wide.dispose();
          if (torn) return;
          const [west, north] = toWorld(AROUND.lon0, AROUND.lat1);
          const [east, south] = toWorld(AROUND.lon1, AROUND.lat0);
          const geo = new THREE.PlaneGeometry(east - west, south - north, coarse ? 180 : 260, coarse ? 140 : 200);
          geo.rotateX(-Math.PI / 2);
          geo.translate((east + west) / 2, 0, (south + north) / 2);
          // Nothing is drawn where the finer sheet lies on top.
          const at = geo.attributes.position;
          const hidden = (i: number) => Math.abs(at.getX(i)) < WORLD_W * 0.46 && Math.abs(at.getZ(i)) < WORLD_H * 0.46;
          const faces = Array.from(geo.index!.array);
          geo.setIndex(faces.filter((_, k) => ![0, 1, 2].every((n) => hidden(faces[k - (k % 3) + n]))));
          const ground = new THREE.CanvasTexture(enlarge(sheet));
          ground.anisotropy = terrain.anisotropy;
          const mat = landMat.clone();
          // Everything but the picture is shared, so both sheets move and light up as one.
          mat.uniforms = {
            ...landMat.uniforms,
            uRelief: { value: ground },
            uOuter: { value: 1 },
            // The same step over the ground as the finer sheet, or slopes would look steeper here.
            uTexel: { value: new THREE.Vector2(WORLD_W / image.width / (east - west), WORLD_H / image.height / (south - north)) },
          };
          // Laid down first and left out of the depths: the finer sheet always covers it.
          mat.depthWrite = false;
          around = new THREE.Mesh(geo, mat);
          around.renderOrder = -0.5;
          around.frustumCulled = false;
          scene.add(around);
        };

        const skyMat = new THREE.ShaderMaterial({
          vertexShader: SKY_VERT,
          fragmentShader: SKY_FRAG,
          depthTest: false,
          depthWrite: false,
          uniforms: {
            uRes: { value: new THREE.Vector2(1, 1) },
            uTime,
            uSpin: { value: 0 },
            uWarp: { value: 0 },
            uHorizon: { value: 0.8 },
            uDown,
            uMood,
            uDay,
          },
        });
        const sky = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), skyMat);
        sky.frustumCulled = false;
        sky.renderOrder = -1;
        scene.add(sky);

        const count = MAX_FIRES * EMBERS_PER_FIRE;
        const seeds = new Float32Array(count * 4).map(() => Math.random());
        const owner = new Float32Array(count).map((_, i) => Math.floor(i / EMBERS_PER_FIRE));
        const emberGeo = new THREE.BufferGeometry();
        emberGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
        emberGeo.setAttribute("aSeed", new THREE.BufferAttribute(seeds, 4));
        emberGeo.setAttribute("aFire", new THREE.BufferAttribute(owner, 1));
        const emberMat = new THREE.ShaderMaterial({
          vertexShader: EMBER_VERT,
          fragmentShader: EMBER_FRAG,
          transparent: true,
          depthWrite: false,
          blending: THREE.AdditiveBlending,
          uniforms: { uFirePos, uFireColor, uFireY: { value: fireY }, uTime, uDay, uPixel: { value: dpr } },
        });
        const embers = new THREE.Points(emberGeo, emberMat);
        embers.frustumCulled = false;
        embers.renderOrder = 2;
        scene.add(embers);

        // Camera rig: a point on the ground, a distance and a pitch, all eased.
        const rig = { x: 0, z: 0, dist: 46, pitch: PITCH, yaw: 0 };
        const shiftNow = { x: live.current.shift.x, y: live.current.shift.y };
        const pointer = { x: 0, y: 0 };
        let w = 1;
        let h = 1;
        let homeDist = 40;
        const resize = () => {
          w = host.clientWidth || 1;
          h = host.clientHeight || 1;
          renderer.setSize(w, h, false);
          camera.aspect = w / h;
          skyMat.uniforms.uRes.value.set(w, h);
          // Fit the peninsula by whichever side of the screen is tighter.
          // A phone stands further back, or Delhi and Garhgaon fall off the edge.
          homeDist = camera.aspect < 0.75 ? 50 / camera.aspect : Math.max(45, 42 / Math.min(camera.aspect, 1.1));
        };
        resize();
        const ro = new ResizeObserver(() => {
          if (host.clientWidth === w && host.clientHeight === h) return;
          resize();
          // Resizing wipes the canvas; without this the map blinks out until the next frame.
          renderer.render(scene, camera);
        });
        ro.observe(host);
        rig.dist = homeDist * (reduce.matches ? 1 : camera.aspect < 0.75 ? 1.1 : 1.35 + 0.5 * (1 - live.current.approach));

        const onPointer = (e: PointerEvent) => {
          // A finger steers only while flying.
          if (e.pointerType !== "mouse" && !flight) return;
          pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
          pointer.y = (e.clientY / window.innerHeight) * 2 - 1;
        };
        window.addEventListener("pointermove", onPointer, { passive: true });

        let visible = true;
        const io = new IntersectionObserver(([entry]) => {
          visible = entry.isIntersecting;
        });
        io.observe(host);

        let ships: Ships | null = null;
        if (live.current.seaYear !== undefined) {
          import("@/components/world/ships").then((m) => {
            if (!torn) ships = m.launchShips(THREE, scene);
          }, () => undefined);
        }
        let flight: Flight | null = null;
        let left = false;
        let grounded = false;
        let torn = false;
        let towns: Towns | null = null;
        let asked = "";
        let askedAt = 0;
        let fly: typeof startFlight | null = null;
        const saving = Boolean((navigator as { connection?: { saveData?: boolean } }).connection?.saveData);
        let raf = 0;
        let last = performance.now();
        let spinNow = live.current.spin;
        let announced = false;
        let sampled = 0;
        let spent = 0;
        let sharpest: { dpr: number; mean: number } | null = null;
        let settled = false;
        let flown = 0;
        let late = 0;
        const pixels = (ratio: number) => {
          dpr = Math.max(1, ratio);
          renderer.setPixelRatio(dpr);
          emberMat.uniforms.uPixel.value = dpr;
          resize();
        };
        const projected = new THREE.Vector3();
        const look = new THREE.Vector3();

        const onLost = (e: Event) => {
          e.preventDefault();
          teardown();
          goFlat();
        };
        canvas.addEventListener("webglcontextlost", onLost);

        const frame = (now: number) => {
          raf = requestAnimationFrame(frame);
          const dt = Math.min((now - last) / 1000, 0.1);
          last = now;
          if (!visible || document.hidden) return;
          const still = reduce.matches;
          const p = live.current;

          // Never under fifty frames a second for want of a little sharpness. The first frames after
          // a change are left out, as they pay for it.
          if (announced && !settled && !p.dive && dt < 0.08 && ++sampled > 15) {
            spent += dt;
            if (sampled === 60) {
              const mean = spent / 45;
              sampled = spent = 0;
              sharpest ||= { dpr, mean };
              if (mean > 0.019 && dpr > 1) {
                if (sharpest.dpr - dpr >= 0.5 && mean > sharpest.mean * 0.92) {
                  // Far fewer pixels and no faster: the screen itself is slow, as when a phone saves power.
                  pixels(sharpest.dpr);
                  settled = true;
                } else pixels(dpr - 0.25);
              } else if (dpr === sharpest.dpr) sharpest = null;
            }
          }

          const ease = (rate: number) => (still ? 1 : 1 - Math.exp(-dt * rate));
          uTime.value += still ? 0 : dt;
          if (around) landMat.uniforms.uAround.value += (1 - landMat.uniforms.uAround.value) * ease(2);
          p.fires.slice(0, MAX_FIRES).forEach((fire, i) => {
            const boost = fire.id === p.focusId ? 1.3 : 1;
            firePos[i].z += (fire.power * boost - firePos[i].z) * ease(4.5);
            const spread = uReach.value[i];
            const wide = fire.reach ?? 0;
            spread.w += ((wide > 0 ? (fire.id === p.focusId ? 1 : 0.7) : 0) - spread.w) * ease(3);
            if (wide > 0) spread.z += (Math.max(0.6, (REACH[fire.id]?.r ?? 2) * wide) - spread.z) * ease(3);
          });
          const m = new THREE.Color(p.mood).convertLinearToSRGB();
          moodGoal.set(m.r, m.g, m.b);
          moodVec.lerp(moodGoal, ease(2));
          // At once: the switch already sweeps the new light across the screen.
          uDay.value = p.day;

          ships?.step(still ? 0 : dt, p.seaYear ?? NaN, p.day, camera.aspect < 0.75 ? 1.5 : 0.95, uDown.value > 0.4);

          const wasSpin = spinNow;
          spinNow += (p.spin - spinNow) * ease(6);
          skyMat.uniforms.uSpin.value = spinNow + uTime.value * 0.002;
          skyMat.uniforms.uWarp.value += (Math.min(Math.abs(spinNow - wasSpin) / Math.max(dt, 0.001), 4) - skyMat.uniforms.uWarp.value) * ease(8);

          if (p.dive && grounded && !left) {
            left = true;
            p.onLanded?.(false);
          }
          const seat = p.dive && !left ? seats.get(p.dive.id) : null;
          if (p.dive && seat && fly && towns) {
            flight ??= fly(THREE, {
              town: towns.take(p.dive.id),
              seat,
              image: p.dive.image,
              focus: PAINTING_FOCUS[p.dive.id] ?? 0.5,
              camera,
              scene,
              from: { dist: rig.dist, pitch: rig.pitch, yaw: rig.yaw, x: rig.x, y: 0.4, z: rig.z },
              seconds: p.dive.seconds,
            });
            // Judged while still in the clouds, where the change does not show.
            if (++flown <= 24 && dt > 0.021) late++;
            if (flown === 24 && late > 12 && dpr > 1) pixels(dpr - 0.5);
            const landed = flight.step(dt, pointer, p.day, canvas.getBoundingClientRect());
            const down = 1 - Math.min(1, flight.at() * 3);
            landMat.uniforms.uSite.value.set(seat.x, seat.z, seat.y, 1 - down);
            uDown.value = THREE.MathUtils.smoothstep(flight.at(), 0.1, 0.34);
            // The town has its own lamps; the bonfire that marked it goes out.
            p.fires.forEach((fire, i) => {
              if (fire.id === p.dive?.id && i < MAX_FIRES) firePos[i].z = Math.min(firePos[i].z, down);
            });
            camera.setViewOffset(w, h, -shiftNow.x * w * down, -shiftNow.y * h * down, w, h);
            camera.updateMatrixWorld();
            landMat.uniforms.uFar.value = flight.far() + 3;
            projected.set(camera.position.x, 0, around ? toWorld(0, AROUND.lat1 - 6)[1] : -WORLD_H / 2 + 1).project(camera);
            skyMat.uniforms.uHorizon.value = Math.min(1.2, projected.y * 0.5 + 0.5);
            renderer.render(scene, camera);
            if (landed) {
              left = true;
              p.onLanded?.(true);
            }
            return;
          }
          // The picture is on its way over the last frame; hold it.
          if (left) return;
          // Whoever stays on a capital may go in next, so its town is built meanwhile. The tour never stays.
          if (p.focusId !== asked) [asked, askedAt] = [p.focusId ?? "", now];
          else if (asked && towns && !p.close && !saving && !still && now - askedAt > (coarse ? READY_MS.touch : READY_MS.mouse)) {
            askedAt = Infinity;
            void towns.prepare(asked);
          }
          const focus = p.focusId ? seats.get(p.focusId) : null;
          const near = p.close && Boolean(focus) && camera.aspect >= 0.75;
          const strip = p.band ? Math.max(120, p.band.bottom - p.band.top) : 0;
          const upright = strip > 0 && camera.aspect < 1;
          // Near land looks bigger than far land, so the fit is measured on screen:
          // where the snows and the tip of Lanka fall now, and how far back fits both.
          let home = homeDist;
          let mid = 0;
          if (strip) {
            camera.clearViewOffset();
            camera.updateMatrixWorld();
            const north = ((1 - projected.set(rig.x, FIT_PEAKS, FIT_NORTH).project(camera).y) / 2) * h;
            const south = ((1 - projected.set(rig.x, 0, FIT_SOUTH).project(camera).y) / 2) * h;
            mid = (north + south) / 2 / h - 0.5;
            const east = (projected.set(FIT_EAST[0], 0, FIT_EAST[1]).project(camera).x / 2) * w;
            home = Math.max(homeDist * 0.93, (rig.dist * (south - north)) / (strip - FIT_AIR), (rig.dist * east) / (w * (0.5 - p.shift.x) - FIT_AIR));
          }
          const pull = camera.aspect < 0.75 ? 0.06 : 0.24;
          const above = still ? 0 : 1 - p.approach;
          const goal = {
            x: focus ? focus.x * pull : 0,
            z: focus ? focus.z * pull + 0.6 : 0.6,
            dist: strip ? home * (1 + (upright ? 0.08 : 0.55) * above) : home * ((near ? 0.8 : focus ? 0.93 : 1) + 0.55 * above),
            pitch: PITCH + 0.16 * above,
          };
          const rate = p.close ? 2.6 : 1.7;
          rig.x += (goal.x - rig.x) * ease(rate * 1.6);
          rig.z += (goal.z - rig.z) * ease(rate * 1.6);
          rig.dist += (goal.dist - rig.dist) * ease(rate);
          rig.pitch += (goal.pitch - rig.pitch) * ease(rate);
          rig.yaw += ((still ? 0 : pointer.x * 0.07 - (upright ? 0.12 : 0.5) * above) - rig.yaw) * ease(2.5);
          const sx = p.shift.x;
          const sy = p.band && strip ? (p.band.top + p.band.bottom) / 2 / h - 0.5 - mid : p.shift.y;
          shiftNow.x += (sx - shiftNow.x) * ease(rate);
          shiftNow.y += (sy - shiftNow.y) * ease(rate);

          const pitch = rig.pitch - (still ? 0 : pointer.y * 0.025);
          look.set(rig.x, 0.4, rig.z);
          camera.position.set(
            look.x + Math.sin(rig.yaw) * Math.cos(pitch) * rig.dist,
            look.y + Math.sin(pitch) * rig.dist,
            look.z + Math.cos(rig.yaw) * Math.cos(pitch) * rig.dist,
          );
          camera.lookAt(look);
          camera.setViewOffset(w, h, -shiftNow.x * w, -shiftNow.y * h, w, h);
          camera.updateMatrixWorld();
          landMat.uniforms.uFar.value = rig.dist;
          // Where the map's far edge meets the sky.
          projected.set(rig.x, 0, around ? toWorld(0, AROUND.lat1 - 6)[1] : -WORLD_H / 2 + 1).project(camera);
          skyMat.uniforms.uHorizon.value = Math.min(1.2, projected.y * 0.5 + 0.5);

          renderer.render(scene, camera);

          markers.current?.forEach((el, id) => {
            const seat = seats.get(id);
            if (!seat) return;
            projected.copy(seat);
            projected.y += 0.1;
            projected.project(camera);
            el.style.transform = `translate3d(${((projected.x + 1) / 2) * w}px, ${((1 - projected.y) / 2) * h}px, 0)`;
            el.style.visibility = "visible";
          });
          if (!announced) {
            announced = true;
            setState("live");
            openAround().catch((error) => console.warn("The lands round the map did not load", error));
            // Ready before anyone chooses a capital; without it the picture simply opens over the map.
            import("@/components/world/flight").then(
              (m) => {
                if (torn) return;
                fly = m.startFlight;
                towns = m.openTowns(THREE, renderer, camera, coarse);
              },
              () => (grounded = true),
            );
            p.onReady?.();
          }
        };
        raf = requestAnimationFrame(frame);

        const teardown = () => {
          if (torn) return;
          torn = true;
          cancelAnimationFrame(raf);
          ro.disconnect();
          io.disconnect();
          flight?.dispose();
          ships?.dispose();
          towns?.dispose();
          window.removeEventListener("pointermove", onPointer);
          canvas.removeEventListener("webglcontextlost", onLost);
          [landGeo, emberGeo, sky.geometry].forEach((g) => g.dispose());
          [landMat, emberMat, skyMat].forEach((mat) => mat.dispose());
          relief.dispose();
          grains.dispose();
          india.dispose();
          if (around) {
            around.geometry.dispose();
            const mat = around.material as import("three").ShaderMaterial;
            (mat.uniforms.uRelief.value as import("three").Texture).dispose();
            mat.dispose();
          }
          terrain.dispose();
          renderer.dispose();
          renderer.forceContextLoss();
          canvas.remove();
        };
        cleanup = teardown;
      })
      .catch((error) => {
        console.error("The 3D map could not start; using the flat map", error);
        goFlat();
      });

    return () => {
      disposed = true;
      cleanup();
    };
  }, [markers]);

  // A flat map has nowhere to fly.
  useEffect(() => {
    if (state !== "flat" || !dive) return;
    const go = setTimeout(() => live.current.onLanded?.(false), 200);
    return () => clearTimeout(go);
  }, [state, dive]);

  return (
    <div ref={hostRef} aria-hidden className={cn("absolute inset-0 overflow-hidden bg-indigo-night light:bg-[#C7E9F3]", className)}>
      {state === "flat" ? (
        // The relief data reads as a dim map on its own once tinted and feathered.
        // eslint-disable-next-line @next/next/no-img-element -- fixed-size data texture, no resizing wanted
        <img
          src={RELIEF.src}
          alt=""
          className="absolute aspect-[768/739] -translate-x-1/2 -translate-y-1/2 opacity-60 [filter:contrast(1.5)_sepia(1)_hue-rotate(195deg)_saturate(3)] [mask-image:radial-gradient(closest-side,#000_45%,transparent)]"
          style={{
            left: `${50 + shift.x * 100}%`,
            top: `${46 + shift.y * 100}%`,
            height: "min(80%, 90vw)",
          }}
        />
      ) : null}
      <div
        className={cn(
          "pointer-events-none absolute inset-0 z-10 bg-indigo-night light:bg-[#C7E9F3] transition-opacity duration-1000",
          state === "loading" ? "opacity-100" : "opacity-0",
        )}
      />
    </div>
  );
}

/**
 * The relief at twice its size, smoothed on the way up. The GPU only blends in
 * straight lines between texels, which shows as facets along every coast.
 */
function enlarge(image: HTMLImageElement): HTMLCanvasElement {
  const canvas = document.createElement("canvas");
  canvas.width = image.width * 2;
  canvas.height = image.height * 2;
  const ctx = canvas.getContext("2d");
  if (ctx) {
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
  }
  return canvas;
}

/** Reads heights back from the relief image so markers and fires sit on the ground. */
function heightSampler(image: HTMLImageElement): (u: number, v: number) => number {
  const canvas = document.createElement("canvas");
  canvas.width = image.width;
  canvas.height = image.height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return () => 0.3;
  ctx.drawImage(image, 0, 0);
  const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
  return (u, v) => {
    const x = Math.min(canvas.width - 1, Math.max(0, Math.round(u * canvas.width)));
    const y = Math.min(canvas.height - 1, Math.max(0, Math.round(v * canvas.height)));
    return Math.pow(data[(y * canvas.width + x) * 4] / 255, HEIGHT_POWER) * HEIGHT_SCALE;
  };
}
