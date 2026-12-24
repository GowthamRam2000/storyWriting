"use client";

import { useEffect, useRef } from "react";
import type { Color } from "three";
import { buzz } from "@/lib/buzz";
import { tiltState, watchTilt } from "@/lib/tilt";
import { lightOf } from "@/lib/geo";
import { cn } from "@/lib/utils";

const MAX_DPR = 2;
/** How long the town takes to be built, and how long it goes on moving once nobody touches it. */
const BUILD_S = 2.9;
const AWAKE_S = 5;
/** The full moon the town stands under, beside the usual 1. */
const MOON = 6;
const REST = { yaw: 0.5, pitch: 0.3 };

/** Night over the plain, in the empire's own colour where the sun went down. */
const SKY = /* glsl */ `
  precision highp float;
  varying vec2 vUv; uniform vec3 uTint; uniform float uTurn; uniform float uShape; uniform float uTime;
  float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  void main() {
    float y = vUv.y;
    vec3 col = mix(vec3(0.027, 0.039, 0.122), vec3(0.055, 0.075, 0.23), smoothstep(0.35, 0.62, y));
    col = mix(col, vec3(0.02, 0.03, 0.10), smoothstep(0.62, 1.0, y));
    float glow = exp(-pow((y - 0.60) * 5.5, 2.0));
    col += uTint * glow * 0.34 * (0.7 + 0.3 * cos((vUv.x - 0.5) * 2.4));
    vec2 at = vec2(vUv.x / uShape + uTurn * 0.55, y) * 42.0;
    vec2 cell = floor(at);
    float star = step(0.93, hash(cell)) * smoothstep(0.11, 0.0, length(fract(at) - 0.3 - 0.4 * vec2(hash(cell + 3.0), hash(cell + 8.0))));
    col += star * smoothstep(0.6, 0.85, y) * (0.55 + 0.45 * sin(uTime * 1.7 + hash(cell) * 40.0));
    gl_FragColor = vec4(col, 1.0);
  }`;

/**
 * An empire's capital, held in the hand. It is laid course by course as the
 * page opens, turns under a thumb and leans with the phone.
 * It is drawn only while something moves.
 */
export function CityInHand({
  id,
  color,
  still,
  shown,
  onReady,
  onFail,
  className,
}: {
  id: string;
  color?: string;
  still: boolean;
  /** False while another screen has its place: nothing is drawn. */
  shown: boolean;
  onReady: () => void;
  onFail: () => void;
  className?: string;
}) {
  const host = useRef<HTMLDivElement>(null);
  const live = useRef({ shown, onReady, onFail });
  const wake = useRef<() => void>(() => {});
  useEffect(() => {
    live.current = { shown, onReady, onFail };
    wake.current();
  });

  useEffect(() => {
    const el = host.current;
    if (!el) return;
    let gone = false;
    let cleanup = () => {};
    const { connection } = navigator as Navigator & { connection?: { saveData?: boolean } };
    if (connection?.saveData) {
      live.current.onFail();
      return;
    }
    Promise.all([import("three"), import("@/components/world/city").then(async (m) => ({ m, file: await m.loadCity(id) }))])
      .then(async ([THREE, { m, file }]) => {
        if (gone) return;
        const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
        let dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR);
        renderer.setPixelRatio(dpr);
        const canvas = renderer.domElement;
        canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(30, 0.5, 0.5, 60);
        const city = m.buildCity(THREE, id, file, renderer, true);
        scene.add(city.group);

        const tint: Color = new THREE.Color().setStyle(lightOf(color));
        const sky = {
          uTint: { value: tint },
          uTurn: { value: 0 },
          uShape: { value: 1 },
          uTime: { value: 0 },
        };
        const back = new THREE.Mesh(
          new THREE.PlaneGeometry(2, 2),
          new THREE.ShaderMaterial({ vertexShader: "varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }", fragmentShader: SKY, uniforms: sky, depthTest: false, depthWrite: false }),
        );
        back.frustumCulled = false;
        back.renderOrder = -1;
        scene.add(back);

        // Moonlight only: a capital here may be a real monument, and is never shown lit up.
        city.moonlit(MOON);
        city.light(0, 0);

        let far = 20;
        const resize = () => {
          const [w, h] = [el.clientWidth, el.clientHeight];
          if (!w || !h) return;
          renderer.setSize(w, h, false);
          camera.aspect = w / h;
          sky.uShape.value = h / w;
          // Wide enough for the walls, and no taller than the sky has room for.
          const half = Math.tan((camera.fov * Math.PI) / 360);
          far = Math.max(3.35 / (half * camera.aspect), (city.top * 0.5 + 0.8) / (half * 0.42));
          // The town stands in the upper part, clear of the words at the foot.
          camera.setViewOffset(w, h, 0, h * 0.115, w, h);
          camera.updateProjectionMatrix();
          awake = 0.4;
          start();
        };

        const turn = { yaw: REST.yaw - 2.1, pitch: REST.pitch + 0.34, speed: 0 };
        const lean = { x: 0, y: 0, toX: 0, toY: 0 };
        let grab: { id: number; x: number; y: number; at: number } | null = null;
        let built = still ? 1 : 0;
        if (still) Object.assign(turn, REST);
        let awake = AWAKE_S;
        let raf = 0;
        let last = 0;
        let ready = false;
        let sampled = 0;
        let slow = 0;
        const start = () => {
          if (raf || gone || !live.current.shown) return;
          last = 0;
          raf = requestAnimationFrame(frame);
        };
        const frame = (now: number) => {
          raf = 0;
          const dt = last ? Math.min((now - last) / 1000, 0.05) : 0;
          const real = last ? now - last : 0;
          last = now;
          if (!live.current.shown || document.hidden) return;
          if (ready && real && sampled < 70) {
            sampled++;
            if (real > 26) slow++;
            if (sampled === 70 && slow > 30 && dpr > 1) {
              dpr = Math.max(1, dpr - 0.5);
              renderer.setPixelRatio(dpr);
              sampled = slow = 0;
              resize();
            }
          }
          if (!still) sky.uTime.value += dt;
          if (built < 1) {
            built = Math.min(1, built + dt / BUILD_S);
            if (built === 1) buzz(12);
            awake = AWAKE_S;
          }
          const ease = 1 - Math.pow(1 - built, 1.6);
          city.build(ease);
          city.light(0, sky.uTime.value);
          if (!grab) {
            turn.yaw += turn.speed * dt;
            turn.speed *= Math.exp(-dt * 2.6);
            // Comes round to its front as it is built; after that it stays where it was left.
            if (built < 1) {
              turn.yaw += (REST.yaw - turn.yaw) * (1 - Math.exp(-dt * 1.7));
              turn.pitch += (REST.pitch - turn.pitch) * (1 - Math.exp(-dt * 1.4));
            }
          }
          const k = 1 - Math.exp(-dt * 5);
          lean.x += (lean.toX - lean.x) * k;
          lean.y += (lean.toY - lean.y) * k;
          const yaw = turn.yaw + lean.x * 0.32;
          const pitch = Math.min(1.1, Math.max(0.1, turn.pitch + lean.y * 0.14));
          const mid = Math.min(1.15, city.top * 0.36);
          camera.position.set(Math.sin(yaw) * Math.cos(pitch) * far, mid + Math.sin(pitch) * far, Math.cos(yaw) * Math.cos(pitch) * far);
          camera.lookAt(0, mid, 0);
          sky.uTurn.value = yaw;
          renderer.render(scene, camera);
          if (!ready) {
            ready = true;
            el.appendChild(canvas);
            live.current.onReady();
          }
          awake -= dt || 0.016;
          if (still ? grab : grab || awake > 0) raf = requestAnimationFrame(frame);
        };

        const down = (e: PointerEvent) => {
          if (grab) return;
          grab = { id: e.pointerId, x: e.clientX, y: e.clientY, at: e.timeStamp };
          el.setPointerCapture(e.pointerId);
          turn.speed = 0;
          start();
        };
        const move = (e: PointerEvent) => {
          if (grab?.id !== e.pointerId) return;
          const [dx, dy] = [e.clientX - grab.x, e.clientY - grab.y];
          const dt = Math.max(1, e.timeStamp - grab.at) / 1000;
          turn.yaw -= dx * 0.0085;
          turn.pitch = Math.min(1.1, Math.max(0.1, turn.pitch + dy * 0.004));
          turn.speed = turn.speed * 0.5 + ((-dx * 0.0085) / dt) * 0.5;
          grab = { id: e.pointerId, x: e.clientX, y: e.clientY, at: e.timeStamp };
          start();
        };
        const up = (e: PointerEvent) => {
          if (grab?.id !== e.pointerId) return;
          // A thumb that had stopped before it lifted leaves the town where it is.
          if (still || e.timeStamp - grab.at > 60) turn.speed = 0;
          turn.speed = Math.max(-5, Math.min(5, turn.speed));
          grab = null;
          awake = AWAKE_S;
          start();
        };
        el.addEventListener("pointerdown", down);
        el.addEventListener("pointermove", move);
        el.addEventListener("pointerup", up);
        el.addEventListener("pointercancel", up);
        const stopTilt =
          !still && tiltState() === "free"
            ? watchTilt((l) => {
                const moved = Math.abs(l.x - lean.toX) + Math.abs(l.y - lean.toY);
                if (moved < 0.04) return;
                // Two statements, for the same reason as in LivePainting.
                lean.toX = l.x;
                lean.toY = l.y;
                awake = Math.max(awake, 1.2);
                start();
              })
            : () => {};
        const onLost = (e: Event) => {
          e.preventDefault();
          live.current.onFail();
        };
        canvas.addEventListener("webglcontextlost", onLost);
        const onSeen = () => {
          if (!document.hidden) {
            awake = Math.max(awake, 1);
            start();
          }
        };
        document.addEventListener("visibilitychange", onSeen);
        wake.current = () => {
          awake = Math.max(awake, 1.5);
          start();
        };
        const ro = new ResizeObserver(resize);
        cleanup = () => {
          wake.current = () => {};
          cancelAnimationFrame(raf);
          ro.disconnect();
          stopTilt();
          document.removeEventListener("visibilitychange", onSeen);
          canvas.removeEventListener("webglcontextlost", onLost);
          el.removeEventListener("pointerdown", down);
          el.removeEventListener("pointermove", move);
          el.removeEventListener("pointerup", up);
          el.removeEventListener("pointercancel", up);
          city.dispose();
          back.geometry.dispose();
          back.material.dispose();
          renderer.dispose();
          renderer.forceContextLoss();
          canvas.remove();
        };
        await renderer.compileAsync(scene, camera).catch(() => undefined);
        if (gone) return;
        ro.observe(el);
        resize();
      })
      .catch((error) => {
        console.warn("This capital's model did not load; its painting stands in", error);
        if (!gone) live.current.onFail();
      });
    return () => {
      gone = true;
      cleanup();
    };
  }, [id, color, still]);

  return <div ref={host} aria-hidden className={cn("touch-none", className)} />;
}
