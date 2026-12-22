"use client";

import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";

/** The painting takes this long to come out of the dark, or up through the paper. */
const OPENING_S = 6.4;
const LEAVING_S = 0.9;
const MAX_DPR = 1.75;
const MOTES = 120;

const VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

const SHARED = /* glsl */ `
  uniform sampler2D uFront;
  uniform float uHasFront;
  uniform vec2 uScale;
  uniform vec2 uBias;
  uniform vec2 uLamp;
  uniform vec2 uCam;
  uniform float uOpen;
  uniform float uLeave;
  uniform float uTime;
  uniform float uDay;
  uniform float uArt;

  // The two greys sit side by side in one file: outline, then depth.
  float outline(vec2 p) { return texture2D(uFront, vec2(clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront; }
  float spread(vec2 p) { return texture2D(uFront, vec2(0.502 + clamp(p.x, 0.0, 1.0) * 0.498, p.y)).r * uHasFront; }
  /** 0 far, 1 near. The ground comes towards you at the foot of a picture. */
  float depthAt(vec2 p) { return max(spread(p), smoothstep(0.42, -0.1, p.y) * 0.7); }

  /** From a place on screen to a place in the painting, seen by the moving camera. */
  vec2 throughLens(vec2 screen) {
    float away = 1.0 - uOpen;
    float zoom = 1.07 + away * 0.13 + uLeave * 0.3;
    vec2 base = (screen - 0.5) * uScale / zoom + 0.5 + uBias;
    base = mix(base, uLamp + (base - uLamp) * 0.94, away);
    vec2 p = base;
    // What is near moves further, and looms while the camera is close.
    for (int i = 0; i < 2; i++) {
      float d = depthAt(p);
      p = base + uCam * (d - 0.35) - (base - uLamp) * d * (away * 0.1 + uLeave * 0.16);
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
  uniform vec3 uTint;
  uniform vec3 uPaper;
  uniform float uPainted;
  ${SHARED}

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
  float lum(vec2 p) { return dot(texture2D(uTex, p).rgb, vec3(0.3, 0.6, 0.1)); }

  void main() {
    vec2 p = throughLens(vUv);
    vec3 art = texture2D(uTex, clamp(p, 0.002, 0.998)).rgb;
    float front = outline(p);

    vec2 toLamp = (uLamp - p) * vec2(uArt, 1.0);
    float far = length(toLamp);
    float cloud = fbm(p * vec2(uArt, 1.0) * 4.0 + 3.0);
    float flicker = 1.0 + 0.05 * (noise(vec2(uTime * 2.6, 1.0)) - 0.5) + 0.04 * (noise(vec2(uTime * 7.0, 9.0)) - 0.5);

    // Beams fall from the upper left and pass behind whoever stands in front.
    vec2 q = p * vec2(uArt, 1.0);
    float across = dot(q, normalize(vec2(0.86, 0.5)));
    float beam = smoothstep(0.42, 0.85, noise(vec2(across * 7.0 + uTime * 0.05, uTime * 0.07)) * 0.65 + noise(vec2(across * 17.0 - uTime * 0.04, 4.0)) * 0.35);
    beam *= smoothstep(-0.1, 0.9, p.y) * (0.65 + 0.7 * fbm(q * 3.0 + vec2(uTime * 0.05, -uTime * 0.03)));
    beam *= 1.0 - front * 0.88;

    // Night: a lamp is lit beside the figures, then its light reaches the rest.
    float reach = mix(0.16, 1.9, uOpen * uOpen);
    float lit = exp(-far * far / (reach * reach)) * smoothstep(0.0, 0.16, uOpen);
    lit = max(lit, front * smoothstep(0.06, 0.4, uOpen) * exp(-far * far / 0.5));
    lit = mix(lit, 1.0, smoothstep(0.75, 1.0, uOpen) * 0.6);
    vec3 dark = art * vec3(0.07, 0.1, 0.22);
    vec3 warm = art * mix(vec3(1.22, 0.92, 0.62), vec3(1.03, 0.98, 0.9), smoothstep(0.2, 1.0, uOpen));
    vec3 night = mix(dark, warm * flicker, clamp(lit, 0.0, 1.0));
    // The lamp stays, as a pool of warmer light with the corners falling away.
    night *= 0.74 + 0.4 * exp(-far * far * 1.5) * flicker;
    night += vec3(1.0, 0.72, 0.36) * beam * 0.2 * smoothstep(0.3, 1.0, uOpen);

    // Day: the colour soaks up through the paper, figures first.
    float order = far * 0.62 + cloud * 0.6 - front * 0.5;
    float soak = max(uOpen, uPainted) * 1.75 - 0.35;
    float wet = smoothstep(soak, soak - 0.24, order);
    float rim = smoothstep(0.0, 0.5, wet) * smoothstep(1.0, 0.5, wet);
    vec3 day = mix(uPaper, art * (1.0 - rim * 0.22), wet);
    day += (1.0 - day) * vec3(1.0, 0.9, 0.62) * beam * 0.3 * wet;

    vec3 col = mix(night, day, uDay);

    // Brush marks and edges catch the lamp, and the pointer once there is one.
    vec2 px = vec2(1.6 / 960.0, 1.6 / (960.0 / uArt));
    float here = lum(p);
    vec2 slope = vec2(lum(p + vec2(px.x, 0.0)) - here, lum(p + vec2(0.0, px.y)) - here);
    vec2 toHand = (uHand - vUv) * vec2(uRes.x / uRes.y, 1.0);
    float near = exp(-dot(toHand, toHand) * 7.0);
    float relief = clamp(dot(-slope * 8.0, normalize(toHand + 0.0001)), -0.4, 1.0);
    col *= 1.0 + near * mix(0.16, 0.05, uDay);
    col += (vec3(1.0, 0.78, 0.45) * 0.16 + col * 0.45) * relief * near * mix(1.0, 0.5, uDay);
    float edge = front * (1.0 - outline(p + normalize(toLamp + 0.0001) * vec2(0.012 / uArt, 0.012)));
    col += vec3(1.0, 0.76, 0.42) * edge * mix(0.3, 0.0, uDay) * smoothstep(0.1, 0.5, uOpen);

    // Mist lies on the ground behind them, in the empire's colour.
    float mist = fbm(vec2(q.x * 2.4 - uTime * 0.035, q.y * 4.0 + uTime * 0.012)) * smoothstep(0.42, 0.0, p.y) * (1.0 - front);
    col += uTint * mist * mix(0.2, 0.0, uDay) * uOpen;

    col += (hash(vUv * uRes + fract(uTime) * 91.7) - 0.5) * mix(0.045, 0.02, uDay);
    gl_FragColor = vec4(col, 1.0);
  }
`;

const MOTE_VERT = /* glsl */ `
  attribute vec4 aSeed;
  uniform float uPixel;
  uniform float uTall;
  ${SHARED}
  varying float vAlpha;
  varying float vSoft;
  void main() {
    float z = aSeed.z * aSeed.z;
    // A few hang close to the lens, large and out of focus.
    float close = step(0.94, aSeed.w);
    vec2 at = aSeed.xy;
    at.x += sin(uTime * (0.09 + aSeed.w * 0.12) + aSeed.y * 30.0) * 0.05;
    at.y = fract(at.y + uTime * mix(0.004, 0.014, z) + sin(uTime * 0.2 + aSeed.x * 40.0) * 0.012);
    at -= uCam * (0.4 + z * 2.0 + close * 5.0);
    gl_Position = vec4(at * 2.0 - 1.0, 0.0, 1.0);
    gl_PointSize = uPixel * uTall * mix(mix(0.0022, 0.0062, z), mix(0.03, 0.055, aSeed.x), close);
    vec2 p = throughLens(at);
    vec2 toLamp = (uLamp - p) * vec2(uArt, 1.0);
    float glow = 0.35 + 0.9 * exp(-dot(toLamp, toLamp) * 3.0);
    float hidden = outline(p) * step(aSeed.z, 0.7) * (1.0 - close);
    float twinkle = 0.55 + 0.45 * sin(uTime * (0.5 + aSeed.w * 1.4) + aSeed.x * 90.0);
    vAlpha = glow * twinkle * (1.0 - hidden) * smoothstep(0.0, 0.1, at.y) * smoothstep(1.0, 0.85, at.y);
    vAlpha *= mix(mix(0.35, 0.95, z), 0.1, close) * smoothstep(0.05, 0.45, uOpen) * mix(1.0, 0.8, uDay);
    vSoft = close;
  }
`;

const MOTE_FRAG = /* glsl */ `
  precision highp float;
  varying float vAlpha;
  varying float vSoft;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    float shape = mix(smoothstep(0.5, 0.0, d), smoothstep(0.5, 0.38, d) * (0.7 + d * 0.8), vSoft);
    gl_FragColor = vec4(vec3(1.0, 0.82, 0.5) * shape * vAlpha, 1.0);
  }
`;

function rgb(hex: string): [number, number, number] {
  const v = parseInt(/^#?([0-9a-f]{6})$/i.exec(hex)?.[1] ?? "FFB627", 16);
  return [((v >> 16) & 255) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255];
}

/** The middle of what stands in front, a little above centre where faces are; 0-1 from the lower left. */
function lampFor(front: HTMLImageElement | null): [number, number] {
  if (!front) return [0.5, 0.58];
  const [w, h] = [32, 32];
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return [0.5, 0.58];
  ctx.drawImage(front, 0, 0, front.width / 2, front.height, 0, 0, w, h);
  const { data } = ctx.getImageData(0, 0, w, h);
  let [sum, sx, sy] = [0, 0, 0];
  for (let i = 0; i < w * h; i++) {
    const v = data[i * 4];
    sum += v;
    sx += v * ((i % w) + 0.5);
    sy += v * (Math.floor(i / w) + 0.5);
  }
  if (sum < 255 * 6) return [0.5, 0.58];
  return [sx / sum / w, Math.min(0.78, 1 - sy / sum / h + 0.1)];
}

function loadImage(src: string): Promise<HTMLImageElement> {
  const img = new Image();
  img.crossOrigin = "anonymous";
  img.src = src;
  return img.decode().then(() => img);
}

/**
 * A story's painting come to life: lit by a lamp (or soaking up through the
 * paper by day), with the figures standing clear of what is behind them and
 * light and dust passing between. It covers a plain copy of the picture, which
 * is what readers keep without WebGL, on a slow machine, or saving data.
 */
export function LivingPainting({
  src,
  front,
  color,
  day,
  play,
  quick,
  carried,
  late,
  hurry,
  leaving,
  onReady,
  className,
}: {
  src: string;
  /** Made by scripts/make-depth.mjs; without it the picture moves as one. */
  front: string | null;
  color?: string;
  day: boolean;
  /** The opening waits for this: the first-story notice, or a picture still flying in. */
  play: boolean;
  /** Already seen this visit: only the last moment of the opening. */
  quick: boolean;
  /** The reader has just seen the whole picture: it is not painted a second time by day. */
  carried: boolean;
  /** The plain picture is already up, so there is nothing left to reveal. */
  late: boolean;
  /** The reader pressed something: be ready now. */
  hurry: boolean;
  /** Reading has begun: go into the picture. */
  leaving: boolean;
  /** The canvas is drawing, or never will. */
  onReady: (live: boolean) => void;
  className?: string;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const live = useRef({ color, day, play, quick, carried, late, hurry, leaving, onReady });
  useEffect(() => {
    live.current = { color, day, play, quick, carried, late, hurry, leaving, onReady };
  });

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;
    let disposed = false;
    let cleanup = () => {};
    const giveUp = () => {
      if (!disposed) live.current.onReady(false);
    };
    if (saveData) {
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

        // Pictures stay in the colours they were saved in; the shader writes them straight out.
        const texture = (img: HTMLImageElement | null) => {
          const tex = img ? new THREE.Texture(img) : new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
          tex.minFilter = tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          tex.needsUpdate = true;
          return tex as import("three").Texture;
        };
        const artTex = texture(art);
        const frontTex = texture(mask);
        const aspect = art.naturalWidth / art.naturalHeight;
        const lampHome = lampFor(mask);
        const paper = getComputedStyle(host).getPropertyValue("--color-indigo-night").trim();

        const shared = {
          uFront: { value: frontTex },
          uHasFront: { value: mask ? 1 : 0 },
          uScale: { value: new THREE.Vector2(1, 1) },
          uBias: { value: new THREE.Vector2(0, 0) },
          uLamp: { value: new THREE.Vector2(...lampHome) },
          uCam: { value: new THREE.Vector2() },
          uOpen: { value: 0 },
          uLeave: { value: 0 },
          uTime: { value: 0 },
          uDay: { value: live.current.day ? 1 : 0 },
          uArt: { value: aspect },
        };
        const artUniforms = {
          ...shared,
          uTex: { value: artTex },
          uRes: { value: new THREE.Vector2(1, 1) },
          uHand: { value: new THREE.Vector2(...lampHome) },
          uTint: { value: new THREE.Vector3(...rgb(live.current.color ?? "")) },
          uPainted: { value: live.current.carried ? 1 : 0 },
          uPaper: { value: new THREE.Vector3(...rgb(/^#[0-9a-f]{6}$/i.test(paper) ? paper : "#E4F1F6")) },
        };
        const moteUniforms = { ...shared, uPixel: { value: dpr }, uTall: { value: 1 } };

        const scene = new THREE.Scene();
        const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
        const quad = new THREE.Mesh(
          new THREE.PlaneGeometry(2, 2),
          new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: artUniforms, depthTest: false }),
        );
        quad.frustumCulled = false;
        const dust = new THREE.BufferGeometry();
        dust.setAttribute("position", new THREE.BufferAttribute(new Float32Array(MOTES * 3), 3));
        dust.setAttribute("aSeed", new THREE.BufferAttribute(new Float32Array(MOTES * 4).map(() => Math.random()), 4));
        const motes = new THREE.Points(
          dust,
          new THREE.ShaderMaterial({
            vertexShader: MOTE_VERT,
            fragmentShader: MOTE_FRAG,
            uniforms: moteUniforms,
            transparent: true,
            depthTest: false,
            blending: THREE.CustomBlending,
            blendSrc: THREE.OneFactor,
            // Screen, not add: dust on a pale sky must not burn out.
            blendDst: THREE.OneMinusSrcColorFactor,
          }),
        );
        motes.frustumCulled = false;
        motes.renderOrder = 1;
        scene.add(quad, motes);

        const resize = () => {
          const w = host.clientWidth;
          const h = host.clientHeight;
          if (!w || !h) return;
          renderer.setSize(w, h, false);
          artUniforms.uRes.value.set(w * dpr, h * dpr);
          moteUniforms.uTall.value = Math.min(h, 900);
          moteUniforms.uPixel.value = dpr;
          const box = w / h;
          shared.uScale.value.set(box > aspect ? 1 : box / aspect, box > aspect ? aspect / box : 1);
          // Same crop as the plain copy underneath: object-position 50% 25%.
          shared.uBias.value.set(0, (1 - shared.uScale.value.y) * 0.25);
        };
        const ro = new ResizeObserver(resize);

        // From the middle of the painting: a pointer anywhere on the screen tips the view.
        const hand = new THREE.Vector2(...lampHome);
        const lean = new THREE.Vector2();
        const onPointer = (e: PointerEvent) => {
          if (e.pointerType !== "mouse") return;
          const box = host.getBoundingClientRect();
          hand.set((e.clientX - box.left) / box.width, 1 - (e.clientY - box.top) / box.height);
          lean.set((e.clientX / window.innerWidth) * 2 - 1, 1 - (e.clientY / window.innerHeight) * 2);
        };

        let raf = 0;
        let last = 0;
        let played = live.current.late ? 1 : 0;
        let left = 0;
        let sampled = 0;
        let slow = 0;
        let announced = false;
        const tilt = new THREE.Vector2();

        const teardown = () => {
          cancelAnimationFrame(raf);
          ro.disconnect();
          window.removeEventListener("pointermove", onPointer);
          canvas.removeEventListener("webglcontextlost", onLost);
          [artTex, frontTex].forEach((t) => t.dispose());
          [quad, motes].forEach((m) => {
            m.geometry.dispose();
            (m.material as import("three").Material).dispose();
          });
          renderer.dispose();
          renderer.forceContextLoss();
          canvas.remove();
        };
        const onLost = (e: Event) => {
          e.preventDefault();
          cancelAnimationFrame(raf);
          giveUp();
        };
        canvas.addEventListener("webglcontextlost", onLost);
        window.addEventListener("pointermove", onPointer, { passive: true });

        const frame = (now: number) => {
          raf = requestAnimationFrame(frame);
          const dt = last ? Math.min((now - last) / 1000, 0.1) : 0;
          last = now;
          if (document.hidden) return;
          const p = live.current;

          // A slow machine gets fewer pixels, then the plain picture: a stutter breaks the spell.
          if (announced && sampled < 90) {
            sampled++;
            if (dt > 0.045) slow++;
            if (sampled === 90 && slow > 30) {
              if (dpr <= 1) {
                cancelAnimationFrame(raf);
                giveUp();
                return;
              }
              dpr = Math.max(1, dpr - 0.5);
              renderer.setPixelRatio(dpr);
              resize();
              sampled = slow = 0;
            }
          }

          if (p.play) played += dt / (p.quick ? OPENING_S * 0.35 : OPENING_S);
          if (p.hurry) played += dt * 2.2;
          played = Math.min(1, played);
          // Quick to catch, slow to settle.
          shared.uOpen.value = 1 - Math.pow(1 - played, 1.6);
          if (p.leaving) left = Math.min(1, left + dt / LEAVING_S);
          shared.uLeave.value = left * left;

          const t = (shared.uTime.value += dt);
          tilt.lerp(lean, 1 - Math.exp(-dt * 3));
          shared.uCam.value.set(Math.sin(t * 0.32) * 0.014 + tilt.x * 0.018, Math.sin(t * 0.23 + 1) * 0.007 + tilt.y * 0.01);
          shared.uLamp.value.set(lampHome[0] + Math.sin(t * 0.4) * 0.012, lampHome[1] + Math.sin(t * 0.53) * 0.008);
          artUniforms.uHand.value.lerp(hand, 1 - Math.exp(-dt * 4));
          shared.uDay.value += ((p.day ? 1 : 0) - shared.uDay.value) * (1 - Math.exp(-dt * 6));

          renderer.render(scene, camera);
          if (!announced) {
            announced = true;
            host.appendChild(canvas);
            p.onReady(true);
          }
        };
        resize();
        ro.observe(host);
        raf = requestAnimationFrame(frame);
        cleanup = teardown;
      })
      .catch(giveUp);

    return () => {
      disposed = true;
      cleanup();
    };
  }, [src, front]);

  return <div ref={hostRef} aria-hidden className={cn("absolute inset-0", className)} />;
}
