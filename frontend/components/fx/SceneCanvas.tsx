"use client";

import { useEffect, useRef, type RefObject } from "react";
import { cn } from "@/lib/utils";

const MAX_DPR = 2;
const MOTES = 70;

const VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

const LENS = /* glsl */ `
  uniform sampler2D uFront;
  uniform float uHasFront;
  uniform vec2 uScale;
  uniform vec2 uCentre;
  uniform vec2 uCam;
  uniform float uZoom;
  uniform float uIn;
  uniform float uTime;
  // The two greys sit side by side in one file: outline, then depth.
  float outline(vec2 p) { return texture2D(uFront, vec2(clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront; }
  float spread(vec2 p) { return texture2D(uFront, vec2(0.502 + clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront; }
  /** 0 far, 1 near. The ground comes towards you at the foot of a picture. */
  float depthAt(vec2 p) { return max(spread(p), smoothstep(0.5, -0.05, p.y) * 0.75); }
  vec2 throughLens(vec2 screen) {
    vec2 base = (screen - 0.5) * uScale / uZoom + uCentre;
    vec2 p = base;
    // What is near moves further than what is behind it, and swells as you lean in.
    for (int i = 0; i < 3; i++) {
      float d = depthAt(p);
      p = base + uCam * (d - 0.3) - (base - uCentre) * d * uIn * 0.05;
    }
    return p;
  }
`;

const FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform sampler2D uTex;
  uniform vec2 uRes;
  uniform vec2 uHand;
  uniform float uArt;
  uniform float uTouch;
  ${LENS}
  float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }
  float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
  }
  float lum(vec2 p) { return dot(texture2D(uTex, p).rgb, vec3(0.3, 0.6, 0.1)); }
  void main() {
    vec2 p = throughLens(vUv);
    vec3 art = texture2D(uTex, clamp(p, 0.002, 0.998)).rgb;
    float front = outline(p);

    // Everything below fades with uIn: at rest this is the plain picture, exactly.
    vec2 q = p * vec2(uArt, 1.0);
    float across = dot(q, normalize(vec2(0.86, 0.5)));
    float beam = smoothstep(0.45, 0.85, noise(vec2(across * 7.0 + uTime * 0.05, uTime * 0.07)) * 0.65 + noise(vec2(across * 17.0 - uTime * 0.04, 4.0)) * 0.35);
    beam *= smoothstep(0.0, 0.9, p.y) * (1.0 - front * 0.9);
    vec3 col = art + (1.0 - art) * vec3(1.0, 0.86, 0.58) * beam * 0.17 * uIn;

    // The shadow each figure throws on what is behind slides as you look round it.
    float shade = outline(p + uCam * 1.1 + vec2(0.012 / uArt, 0.008)) * (1.0 - front);
    col *= 1.0 - shade * 0.3 * uIn;

    // Brush marks catch the light where the hand is.
    vec2 px = vec2(1.6 / 960.0, 1.6 / (960.0 / uArt));
    float here = lum(p);
    vec2 slope = vec2(lum(p + vec2(px.x, 0.0)) - here, lum(p + vec2(0.0, px.y)) - here);
    vec2 toHand = (uHand - vUv) * vec2(uRes.x / uRes.y, 1.0);
    float near = exp(-dot(toHand, toHand) * 6.0) * uIn * uTouch;
    float relief = clamp(dot(-slope * 8.0, normalize(toHand + 0.0001)), -0.4, 1.0);
    col *= 1.0 + near * 0.1;
    col += (vec3(1.0, 0.78, 0.45) * 0.08 + col * 0.24) * relief * near;
    gl_FragColor = vec4(col, 1.0);
  }
`;

const MOTE_VERT = /* glsl */ `
  attribute vec4 aSeed;
  uniform float uPixel;
  uniform float uTall;
  ${LENS}
  varying float vAlpha;
  void main() {
    float z = aSeed.z;
    vec2 at = aSeed.xy;
    at.x += sin(uTime * (0.09 + aSeed.w * 0.12) + aSeed.y * 30.0) * 0.05;
    at.y = fract(at.y + uTime * mix(0.004, 0.014, z));
    at -= uCam * (0.5 + z * 3.0);
    gl_Position = vec4(at * 2.0 - 1.0, 0.0, 1.0);
    gl_PointSize = uPixel * uTall * mix(0.0025, 0.0075, z * z);
    // Dust passes behind the figures as well as in front of them.
    float hidden = outline(throughLens(at)) * step(z, 0.7);
    vAlpha = (0.55 + 0.45 * sin(uTime * (0.5 + aSeed.w * 1.4) + aSeed.x * 90.0)) * (1.0 - hidden) * smoothstep(0.0, 0.1, at.y) * smoothstep(1.0, 0.85, at.y) * uIn * 0.8;
  }
`;

const MOTE_FRAG = /* glsl */ `
  precision highp float;
  varying float vAlpha;
  void main() {
    gl_FragColor = vec4(vec3(1.0, 0.85, 0.58) * smoothstep(0.5, 0.0, length(gl_PointCoord - 0.5)) * vAlpha, 1.0);
  }
`;

/** Where the reader is looking from. Written by whoever owns the canvas, read every frame. */
export interface Look {
  /** Lean, -1 to 1: right and up. */
  x: number;
  y: number;
  /** What is in the middle, in shares of the picture from its lower left. Kept inside the picture here. */
  at?: { x: number; y: number };
  zoom: number;
  /** Where a pointer lights the paint, 0 to 1 from the lower left of the canvas. */
  hand?: { x: number; y: number };
}

function loadImage(src: string): Promise<HTMLImageElement> {
  const img = new Image();
  img.crossOrigin = "anonymous";
  img.src = src;
  return img.decode().then(() => img);
}

/**
 * A story picture you can look into: figures stand clear of what is behind
 * them, the ground runs back, dust drifts between. While `active` is false it
 * eases back to the plain picture beneath it, cropped the same way.
 */
export function SceneCanvas({
  src,
  front,
  active,
  look,
  onReady,
  className,
}: {
  /** A copy WebGL may read. */
  src: string;
  /** See sceneFile. A picture without one still moves, as a single sheet with a floor. */
  front: string | null;
  active: boolean;
  look: RefObject<Look>;
  /** Drawing, or never will be: the plain picture stays. */
  onReady: (live: boolean) => void;
  className?: string;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const live = useRef({ active, onReady });
  useEffect(() => {
    live.current = { active, onReady };
  });

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let disposed = false;
    let cleanup = () => {};
    const giveUp = () => {
      if (!disposed) live.current.onReady(false);
    };
    if ((navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData) {
      giveUp();
      return;
    }
    Promise.all([import("three"), loadImage(src), front ? loadImage(front).catch(() => null) : null])
      .then(([THREE, art, mask]) => {
        if (disposed) return;
        const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, powerPreference: "high-performance" });
        let dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR);
        renderer.setPixelRatio(dpr);
        const canvas = renderer.domElement;
        canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
        const texture = (img: HTMLImageElement | null) => {
          const tex = img ? new THREE.Texture(img) : new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
          tex.minFilter = tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          tex.needsUpdate = true;
          return tex as import("three").Texture;
        };
        const [artTex, frontTex] = [texture(art), texture(mask)];
        const aspect = art.naturalWidth / art.naturalHeight;
        const lens = {
          uFront: { value: frontTex },
          uHasFront: { value: mask ? 1 : 0 },
          uScale: { value: new THREE.Vector2(1, 1) },
          uCentre: { value: new THREE.Vector2(0.5, 0.5) },
          uCam: { value: new THREE.Vector2() },
          uZoom: { value: 1 },
          uIn: { value: 0 },
          uTime: { value: 0 },
        };
        const painted = { ...lens, uTex: { value: artTex }, uRes: { value: new THREE.Vector2(1, 1) }, uHand: { value: new THREE.Vector2(0.5, 0.6) }, uTouch: { value: 0 }, uArt: { value: aspect } };
        const dusty = { ...lens, uPixel: { value: dpr }, uTall: { value: 1 } };

        const scene = new THREE.Scene();
        const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
        const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: painted, depthTest: false }));
        const dust = new THREE.BufferGeometry();
        dust.setAttribute("position", new THREE.BufferAttribute(new Float32Array(MOTES * 3), 3));
        dust.setAttribute("aSeed", new THREE.BufferAttribute(new Float32Array(MOTES * 4).map(() => Math.random()), 4));
        const motes = new THREE.Points(
          dust,
          new THREE.ShaderMaterial({
            vertexShader: MOTE_VERT,
            fragmentShader: MOTE_FRAG,
            uniforms: dusty,
            transparent: true,
            depthTest: false,
            blending: THREE.CustomBlending,
            blendSrc: THREE.OneFactor,
            blendDst: THREE.OneMinusSrcColorFactor,
          }),
        );
        quad.frustumCulled = motes.frustumCulled = false;
        motes.renderOrder = 1;
        scene.add(quad, motes);

        const home = new THREE.Vector2(0.5, 0.5);
        const resize = () => {
          const [w, h] = [host.clientWidth, host.clientHeight];
          if (!w || !h) return;
          stale = true;
          renderer.setSize(w, h, false);
          painted.uRes.value.set(w * dpr, h * dpr);
          dusty.uTall.value = Math.min(h, 1100);
          dusty.uPixel.value = dpr;
          const box = w / h;
          lens.uScale.value.set(box > aspect ? 1 : box / aspect, box > aspect ? aspect / box : 1);
          // Same crop as the plain copy underneath: object-position 50% 25%.
          home.set(0.5, 0.5 + (1 - lens.uScale.value.y) * 0.25);
        };
        const ro = new ResizeObserver(resize);

        let raf = 0;
        let last = 0;
        let announced = false;
        let stale = true;
        let sampled = 0;
        let slow = 0;
        const [centre, aim, cam, lean, spot] = [home.clone(), home.clone(), new THREE.Vector2(), new THREE.Vector2(), new THREE.Vector2(0.5, 0.6)];
        const onLost = (e: Event) => {
          e.preventDefault();
          cancelAnimationFrame(raf);
          giveUp();
        };
        canvas.addEventListener("webglcontextlost", onLost);

        const frame = (now: number) => {
          raf = requestAnimationFrame(frame);
          const dt = last ? Math.min((now - last) / 1000, 0.1) : 0;
          last = now;
          if (document.hidden) return;
          if (announced && sampled < 60) {
            sampled++;
            if (dt > 0.045) slow++;
            if (sampled === 60 && slow > 24) {
              if (dpr <= 1) {
                cancelAnimationFrame(raf);
                return giveUp();
              }
              dpr = Math.max(1, dpr - 0.5);
              renderer.setPixelRatio(dpr);
              resize();
              sampled = slow = 0;
            }
          }
          const on = live.current.active;
          // Asleep it is exactly the plain picture, so there is nothing to draw.
          if (!on && announced && !stale && lens.uIn.value === 0) return;
          stale = false;
          const { x, y, at, zoom, hand } = look.current;
          const ease = (k: number) => 1 - Math.exp(-dt * k);
          lens.uIn.value += ((on ? 1 : 0) - lens.uIn.value) * ease(on ? 3.2 : 6);
          if (!on && lens.uIn.value < 0.002) lens.uIn.value = 0;
          const t = (lens.uTime.value += dt);
          lean.set(on ? x : 0, on ? y : 0);
          cam.lerp(lean, ease(5));
          // It breathes a little even when nobody moves.
          lens.uCam.value.set(cam.x * 0.042 + Math.sin(t * 0.5) * 0.006 * lens.uIn.value, cam.y * 0.026 + Math.sin(t * 0.37 + 1) * 0.003 * lens.uIn.value);
          // Never quite the whole picture while leaning, or its edge would show.
          lens.uZoom.value += ((on ? Math.max(1.05, zoom) : 1) - lens.uZoom.value) * ease(6);
          aim.set(on && at ? at.x : home.x, on && at ? at.y : home.y);
          const [halfX, halfY] = [lens.uScale.value.x / lens.uZoom.value / 2, lens.uScale.value.y / lens.uZoom.value / 2];
          aim.set(Math.min(1 - halfX, Math.max(halfX, aim.x)), Math.min(1 - halfY, Math.max(halfY, aim.y)));
          centre.lerp(aim, ease(9));
          lens.uCentre.value.copy(centre);
          if (hand) spot.set(hand.x, hand.y);
          painted.uHand.value.lerp(spot, ease(6));
          painted.uTouch.value += ((hand ? 1 : 0) - painted.uTouch.value) * ease(3);
          renderer.render(scene, camera);
          if (!announced) {
            announced = true;
            host.appendChild(canvas);
            live.current.onReady(true);
          }
        };
        resize();
        centre.copy(home);
        ro.observe(host);
        raf = requestAnimationFrame(frame);
        cleanup = () => {
          cancelAnimationFrame(raf);
          ro.disconnect();
          canvas.removeEventListener("webglcontextlost", onLost);
          [artTex, frontTex].forEach((tex) => tex.dispose());
          [quad, motes].forEach((m) => {
            m.geometry.dispose();
            (m.material as import("three").Material).dispose();
          });
          renderer.dispose();
          renderer.forceContextLoss();
          canvas.remove();
        };
      })
      .catch(giveUp);
    return () => {
      disposed = true;
      cleanup();
    };
  }, [src, front, look]);

  return <div ref={hostRef} aria-hidden className={cn("absolute inset-0", className)} />;
}
