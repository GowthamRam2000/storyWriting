"use client";

import { useEffect, useRef, useState } from "react";
import { cn } from "@/lib/utils";

const TRANSITION_S = 1.5;
const MAX_DPR = 1.5;
const EMBER_COUNT = 150;

export type Weather = "embers" | "petals" | "rain";
const FALL: Record<Weather, number> = { embers: -1, petals: 1, rain: 12 };
const CLEAR: [number, number, number] = [1, 1, 1];

const QUAD_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

// One full-screen quad. Two paintings are sampled "cover" style and blended
// through a noise field, so a change of selection reads as ink dissolving
// rather than a cross-fade, with a lit edge along the front.
const QUAD_FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform sampler2D uTexA;
  uniform sampler2D uTexB;
  uniform float uAspectA;
  uniform float uAspectB;
  uniform float uMix;
  uniform float uTime;
  uniform float uZoom;
  uniform vec2 uPointer;
  uniform vec2 uRes;
  uniform vec3 uTint;
  uniform vec2 uFocus;
  uniform float uSoft;
  uniform vec3 uGrade;

  float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }
  float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
  }
  float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++) {
      v += a * noise(p);
      p = p * 2.03 + 11.7;
      a *= 0.5;
    }
    return v;
  }

  vec2 coverUv(vec2 uv, float imgAspect, float zoom) {
    float screen = uRes.x / uRes.y;
    vec2 scale = screen > imgAspect ? vec2(1.0, imgAspect / screen) : vec2(screen / imgAspect, 1.0);
    vec2 c = (uv - 0.5) * scale / zoom;
    // Bias the crop toward the focus point (paintings keep their subject high).
    c += (uFocus - 0.5) * (1.0 - scale);
    return c + 0.5;
  }

  // Out-of-focus sample for ambient use: a jittered spiral, hidden by the grain.
  vec3 art(sampler2D tex, vec2 uv) {
    if (uSoft < 0.001) return texture2D(tex, uv).rgb;
    vec3 sum = vec3(0.0);
    float spin = hash(uv * uRes) * 6.283;
    for (int i = 0; i < 14; i++) {
      float r = sqrt((float(i) + 0.5) / 14.0) * uSoft;
      float a = float(i) * 2.399 + spin;
      sum += texture2D(tex, clamp(uv + vec2(cos(a), sin(a)) * r, 0.002, 0.998)).rgb;
    }
    return sum / 14.0;
  }
  float lum(sampler2D tex, vec2 uv) { return dot(texture2D(tex, uv).rgb, vec3(0.3, 0.6, 0.1)); }

  void main() {
    vec2 uv = vUv;
    float n = fbm(uv * vec2(3.0, 2.2) + uTime * 0.03);

    // Pointer parallax: the lower part of a painting is usually nearer, so it
    // travels further. Cheap, but it gives the flat art a sense of depth.
    float depth = mix(0.35, 1.0, 1.0 - uv.y);
    vec2 par = uPointer * 0.02 * depth;
    // Slow air movement so the frame is never perfectly still.
    vec2 haze = vec2(fbm(uv * 4.0 + uTime * 0.05) - 0.5, fbm(uv * 4.0 - uTime * 0.04 + 7.0) - 0.5) * 0.0035;

    float m = uMix;
    vec2 push = (vec2(n) - 0.5) * 0.14;
    vec2 uvA = coverUv(uv + par + haze + push * m, uAspectA, uZoom + m * 0.05);
    vec2 uvB = coverUv(uv + par + haze - push * (1.0 - m), uAspectB, 1.02 + (1.0 - m) * 0.06);
    vec3 a = art(uTexA, uvA);
    vec3 b = art(uTexB, uvB);

    float front = m * 1.3 - 0.15;
    float t = smoothstep(front - 0.14, front + 0.14, n * 0.6 + (1.0 - uv.x) * 0.4);
    vec3 col = mix(b, a, t);
    // The pointer is a lamp held up to the canvas: brush marks catch its light.
    if (uSoft < 0.001) {
      vec2 px = 2.0 / vec2(1280.0, 720.0);
      float here = lum(uTexA, uvA);
      vec2 slope = vec2(lum(uTexA, uvA + vec2(px.x, 0.0)) - here, lum(uTexA, uvA + vec2(0.0, px.y)) - here);
      vec2 toLamp = (uPointer * 0.5 + 0.5 - uv) * vec2(uRes.x / uRes.y, 1.0);
      float near = exp(-dot(toLamp, toLamp) * 5.0);
      float relief = clamp(dot(-slope * 9.0, normalize(toLamp + 0.0001)), -0.5, 1.0);
      col *= 0.9 + near * 0.3;
      col += (vec3(1.0, 0.78, 0.45) * 0.16 + col * 0.5) * relief * near * (1.0 - m);
    }
    col *= uGrade;

    // Lit edge on the dissolve front, only while it is moving.
    float edge = (1.0 - abs(t * 2.0 - 1.0)) * sin(m * 3.14159);
    col += uTint * edge * 0.55;

    // Low drifting light in the empire's colour, strongest near the floor.
    float fog = fbm(vec2(uv.x * 2.2 - uTime * 0.02, uv.y * 3.0 + uTime * 0.015));
    col += uTint * fog * smoothstep(0.75, 0.0, uv.y) * 0.10;

    // Animated grain: hides the upscale of 1280px art on large screens.
    float g = hash(uv * uRes + fract(uTime) * 91.7) - 0.5;
    col += g * 0.055;

    gl_FragColor = vec4(col, 1.0);
  }
`;

const EMBER_VERT = /* glsl */ `
  attribute vec4 aSeed;
  uniform float uTime;
  uniform float uPixel;
  uniform vec2 uPointer;
  uniform float uFall;
  varying float vAlpha;
  varying float vSpin;
  void main() {
    float speed = mix(0.012, 0.045, aSeed.z);
    // uFall: -1 rises (embers, fireflies), 1 drifts down (petals, dust), 12 pours (rain).
    float y = fract(aSeed.y - uTime * speed * uFall);
    float sway = sin(uTime * (0.3 + aSeed.w) + aSeed.x * 40.0) * 0.03;
    float x = aSeed.x + sway + uPointer.x * 0.02 * aSeed.z;
    gl_Position = vec4(x * 2.0 - 1.0, y * 2.0 - 1.0 - uPointer.y * 0.02 * aSeed.z, 0.0, 1.0);
    gl_PointSize = mix(1.5, 6.0, aSeed.z * aSeed.z) * uPixel * (uFall > 2.0 ? 5.0 : uFall > 0.0 ? 2.2 : 1.0);
    vSpin = uTime * (0.4 + aSeed.w) + aSeed.x * 20.0;
    float twinkle = 0.6 + 0.4 * sin(uTime * (1.0 + aSeed.w * 3.0) + aSeed.x * 90.0);
    // Fade in from the floor and out before the top so nothing pops.
    vAlpha = smoothstep(0.0, 0.12, y) * smoothstep(0.85, 0.45, y) * twinkle * mix(0.25, 0.9, aSeed.z);
  }
`;

const EMBER_FRAG = /* glsl */ `
  precision highp float;
  uniform vec3 uTint;
  uniform float uFall;
  varying float vAlpha;
  varying float vSpin;
  void main() {
    vec2 q = gl_PointCoord - 0.5;
    float core;
    if (uFall > 2.0) {
      core = smoothstep(0.035, 0.0, abs(q.x + q.y * 0.12)) * smoothstep(0.5, 0.1, abs(q.y)) * 0.55;
    } else if (uFall > 0.0) {
      // A petal turning as it falls.
      q = mat2(cos(vSpin), -sin(vSpin), sin(vSpin), cos(vSpin)) * q;
      q.x *= 1.6 + abs(sin(vSpin * 1.3)) * 2.4;
      core = smoothstep(0.42, 0.3, length(q)) * 0.7;
    } else {
      core = smoothstep(0.5, 0.0, length(q));
    }
    gl_FragColor = vec4(mix(uTint, vec3(1.0, 0.92, 0.75), core * 0.6) * core * vAlpha, core * vAlpha);
  }
`;

function hexToRgb(hex: string | undefined): [number, number, number] {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex ?? "");
  const v = parseInt(m ? m[1] : "F2B441", 16);
  return [((v >> 16) & 255) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255];
}

/**
 * WebGL key art: paintings blended through a noise dissolve, with pointer
 * parallax, drifting coloured light, grain and rising embers. Purely an
 * enhancement layer: the caller keeps its own <Image> stack underneath and
 * hides it via onReady, so no-WebGL, reduced-motion and data-saver visitors
 * still get the art. Decorative, so it is aria-hidden and takes no input.
 */
export function KeyArtCanvas({
  images,
  index,
  tint,
  focus = [0.5, 0.35],
  embers = true,
  weather = "embers",
  soft = 0,
  grade = CLEAR,
  onReady,
  className,
}: {
  images: string[];
  index: number;
  /** Hex colour for the atmosphere, usually the empire's own colour. */
  tint?: string;
  /** Where the subject sits in the painting, 0–1 from the top-left. */
  focus?: [number, number];
  embers?: boolean;
  weather?: Weather;
  /** Blur radius as a fraction of the picture, for using art as ambient light. */
  soft?: number;
  /** Multiplies the picture, eased when it changes: the colour of the hour. */
  grade?: [number, number, number];
  onReady?: () => void;
  className?: string;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [live, setLive] = useState(false);
  // The render loop reads these; refs keep prop changes from tearing down GL.
  const targetRef = useRef({ index, tint, grade });
  const imagesRef = useRef(images);
  const readyRef = useRef(onReady);
  useEffect(() => {
    targetRef.current = { index, tint, grade };
    imagesRef.current = images;
    readyRef.current = onReady;
  });

  const hasImages = images.length > 0;
  const [focusX, focusY] = focus;

  useEffect(() => {
    const host = hostRef.current;
    if (!host || !hasImages) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;
    if (reduce || saveData) return;

    let disposed = false;
    let cleanup = () => {};

    // three.js is ~150 kB gzipped: load it after first paint, off the critical path.
    import("three").then((THREE) => {
      if (disposed) return;
      let renderer: import("three").WebGLRenderer;
      try {
        renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, powerPreference: "high-performance" });
      } catch {
        return; // No WebGL: the image stack underneath stays.
      }
      // Phones get one fragment per CSS pixel: the shader runs full-screen and
      // the grain hides the difference.
      const coarse = window.matchMedia("(pointer: coarse)").matches;
      let dpr = Math.min(window.devicePixelRatio || 1, coarse ? 1 : MAX_DPR);
      renderer.setPixelRatio(dpr);
      const canvas = renderer.domElement;
      canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
      host.appendChild(canvas);

      const scene = new THREE.Scene();
      const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
      const blank = new THREE.DataTexture(new Uint8Array([6, 6, 8, 255]), 1, 1);
      blank.needsUpdate = true;

      const [r, g, b] = hexToRgb(targetRef.current.tint);
      const tintNow = new THREE.Vector3(r, g, b);
      const tintGoal = tintNow.clone();
      const uniforms = {
        uTexA: { value: blank as import("three").Texture },
        uTexB: { value: blank as import("three").Texture },
        uAspectA: { value: 16 / 9 },
        uAspectB: { value: 16 / 9 },
        uMix: { value: 0 },
        uTime: { value: 0 },
        uZoom: { value: 1.02 },
        uPointer: { value: new THREE.Vector2() },
        uRes: { value: new THREE.Vector2(1, 1) },
        uTint: { value: tintNow },
        uSoft: { value: soft },
        uGrade: { value: new THREE.Vector3(...targetRef.current.grade) },
        uFocus: { value: new THREE.Vector2(focusX, 1 - focusY) },
      };
      // Textures stay in NoColorSpace and the shader writes them straight
      // out, so the paintings are not gamma-shifted on the way through.
      const quad = new THREE.Mesh(
        new THREE.PlaneGeometry(2, 2),
        new THREE.ShaderMaterial({ vertexShader: QUAD_VERT, fragmentShader: QUAD_FRAG, uniforms, depthTest: false }),
      );
      quad.frustumCulled = false;
      scene.add(quad);

      let emberUniforms: { uTime: { value: number }; uPixel: { value: number }; uPointer: { value: import("three").Vector2 }; uFall: { value: number }; uTint: { value: import("three").Vector3 } } | null = null;
      let points: import("three").Points | null = null;
      if (embers) {
        const seeds = new Float32Array(EMBER_COUNT * 4);
        for (let i = 0; i < seeds.length; i++) seeds[i] = Math.random();
        const geo = new THREE.BufferGeometry();
        geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(EMBER_COUNT * 3), 3));
        geo.setAttribute("aSeed", new THREE.BufferAttribute(seeds, 4));
        emberUniforms = {
          uTime: uniforms.uTime,
          uPixel: { value: renderer.getPixelRatio() },
          uPointer: uniforms.uPointer,
          uFall: { value: FALL[weather] },
          uTint: uniforms.uTint,
        };
        points = new THREE.Points(
          geo,
          new THREE.ShaderMaterial({
            vertexShader: EMBER_VERT,
            fragmentShader: EMBER_FRAG,
            uniforms: emberUniforms,
            transparent: true,
            depthTest: false,
            blending: THREE.AdditiveBlending,
          }),
        );
        points.frustumCulled = false;
        points.renderOrder = 1;
        scene.add(points);
      }

      const loader = new THREE.TextureLoader();
      const cache = new Map<string, import("three").Texture | "loading" | "failed">();
      const aspectOf = (tex: import("three").Texture) => {
        const img = tex.image as { width?: number; height?: number } | undefined;
        return img?.width && img?.height ? img.width / img.height : 16 / 9;
      };
      const load = (url: string | undefined) => {
        if (!url || cache.has(url)) return;
        cache.set(url, "loading");
        loader.load(
          url,
          (tex) => {
            if (disposed) return tex.dispose();
            tex.minFilter = THREE.LinearFilter;
            tex.generateMipmaps = false;
            cache.set(url, tex);
          },
          undefined,
          // Leave it marked, or every frame would ask for it again.
          () => cache.set(url, "failed"),
        );
      };

      let shown = -1; // index currently on uTexA
      let goal = -1; // index on uTexB during a transition
      let mixStart = 0;
      let zoomStart = 0;
      let announced = false;
      const pointerGoal = new THREE.Vector2();
      const gradeGoal = new THREE.Vector3();

      const resize = () => {
        const w = host.clientWidth;
        const h = host.clientHeight;
        if (!w || !h) return;
        renderer.setSize(w, h, false);
        uniforms.uRes.value.set(w * renderer.getPixelRatio(), h * renderer.getPixelRatio());
      };
      const ro = new ResizeObserver(resize);
      ro.observe(host);
      resize();

      const onPointer = (e: PointerEvent) => {
        if (e.pointerType !== "mouse") return;
        pointerGoal.set((e.clientX / window.innerWidth) * 2 - 1, 1 - (e.clientY / window.innerHeight) * 2);
      };
      window.addEventListener("pointermove", onPointer, { passive: true });

      let visible = true;
      const io = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
      });
      io.observe(host);

      // Hand the screen back to the image stack if the GPU gives up or cannot
      // keep pace; a stuttering backdrop is worse than a still one.
      let stopped = false;
      const fallBack = () => {
        stopped = true;
        cancelAnimationFrame(raf);
        setLive(false);
      };
      const onContextLost = (e: Event) => {
        e.preventDefault();
        fallBack();
      };
      canvas.addEventListener("webglcontextlost", onContextLost);

      const clock = performance.now();
      let raf = 0;
      let lastFrame = 0;
      let slowFrames = 0;
      let sampled = 0;
      const frame = () => {
        if (stopped) return;
        raf = requestAnimationFrame(frame);
        if (!visible || document.hidden) {
          lastFrame = 0;
          return;
        }
        const now = (performance.now() - clock) / 1000;
        if (lastFrame && sampled < 120) {
          sampled++;
          if (now - lastFrame > 0.05) slowFrames++;
          if (sampled === 120 && slowFrames > 40) {
            if (dpr > 0.75) {
              dpr = 0.75;
              renderer.setPixelRatio(dpr);
              resize();
              sampled = 0;
              slowFrames = 0;
            } else {
              fallBack();
              return;
            }
          }
        }
        lastFrame = now;
        const list = imagesRef.current;
        const want = Math.min(Math.max(targetRef.current.index, 0), list.length - 1);
        load(list[want]);
        load(list[(want + 1) % list.length]);

        const wanted = cache.get(list[want]);
        if (shown === -1) {
          if (wanted && typeof wanted !== "string") {
            uniforms.uTexA.value = wanted;
            uniforms.uAspectA.value = aspectOf(wanted);
            shown = want;
            zoomStart = now;
          }
        } else if (goal === -1 && want !== shown && wanted && typeof wanted !== "string") {
          uniforms.uTexB.value = wanted;
          uniforms.uAspectB.value = aspectOf(wanted);
          goal = want;
          mixStart = now;
        }

        if (goal !== -1) {
          const p = Math.min((now - mixStart) / TRANSITION_S, 1);
          uniforms.uMix.value = p * p * (3 - 2 * p);
          if (p >= 1) {
            uniforms.uTexA.value = uniforms.uTexB.value;
            uniforms.uAspectA.value = uniforms.uAspectB.value;
            uniforms.uMix.value = 0;
            shown = goal;
            goal = -1;
            zoomStart = now;
          }
        }

        const [tr, tg, tb] = hexToRgb(targetRef.current.tint);
        tintGoal.set(tr, tg, tb);
        tintNow.lerp(tintGoal, 0.03);
        const [gr, gg, gb] = targetRef.current.grade;
        gradeGoal.set(gr, gg, gb);
        uniforms.uGrade.value.lerp(gradeGoal, 0.02);
        uniforms.uPointer.value.lerp(pointerGoal, 0.05);
        uniforms.uTime.value = now;
        // Push-in eases out and holds, like the CSS ken-burns it replaces.
        uniforms.uZoom.value = 1.02 + 0.1 * (1 - Math.exp(-(now - zoomStart) / 9));

        renderer.render(scene, camera);
        if (!announced && shown !== -1) {
          announced = true;
          setLive(true);
          readyRef.current?.();
        }
      };
      raf = requestAnimationFrame(frame);

      cleanup = () => {
        cancelAnimationFrame(raf);
        ro.disconnect();
        io.disconnect();
        window.removeEventListener("pointermove", onPointer);
        canvas.removeEventListener("webglcontextlost", onContextLost);
        cache.forEach((tex) => typeof tex !== "string" && tex.dispose());
        blank.dispose();
        quad.geometry.dispose();
        (quad.material as import("three").Material).dispose();
        if (points) {
          points.geometry.dispose();
          (points.material as import("three").Material).dispose();
        }
        renderer.dispose();
        // Browsers cap live WebGL contexts; release this one on navigation.
        renderer.forceContextLoss();
        canvas.remove();
      };
    });

    return () => {
      disposed = true;
      cleanup();
    };
  }, [hasImages, embers, focusX, focusY, soft, weather]);

  return (
    <div
      ref={hostRef}
      aria-hidden
      className={cn(
        "pointer-events-none absolute inset-0 transition-opacity duration-700",
        live ? "opacity-100" : "opacity-0",
        className,
      )}
    />
  );
}
