/** How the capitals are drawn. Positions arrive packed: see `write` in scripts/cities/build.py. */
const UNPACK = /* glsl */ `
  attribute float aLeaf;
  varying vec2 vLeaf;
  vec3 unpacked() {
    // Leaves carry their own place on the leaf, from 1; everything else has 0.
    vLeaf = (vec2(mod(aLeaf, 128.0), floor(aLeaf / 128.0)) - 1.0) / 99.0;
    return position * (8.0 / 32766.0);
  }`;

/** A card of foliage cut to its outline: a spray of leaves for a tree, a comb of blades for a palm. */
const CUT = /* glsl */ `
  varying vec2 vLeaf;
  bool beyondLeaf() {
    if (vLeaf.x < -0.005) return false;
    if (vLeaf.x > 1.1) return vLeaf.y > 0.04 && fract(vLeaf.x * 90.0 + vLeaf.y * 2.0) > 0.6;
    vec2 p = vLeaf * 2.0 - 1.0;
    float r = length(p), a = atan(p.y, p.x);
    return r > 0.42 + 0.56 * pow(abs(cos(a * 3.5 + r * 0.8)), 0.8);
  }`;

export const SHADOW_VERT = /* glsl */ `
  ${UNPACK}
  void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(unpacked(), 1.0); }`;

export const SHADOW_FRAG = /* glsl */ `
  ${CUT}
  void main() { if (beyondLeaf()) discard; gl_FragColor = vec4(1.0); }`;

/**
 * One repeating square of everything that is too fine to model.
 * r: courses of cut stone. g: rows of round roof tiles. b: weathering. a: carving, a star lattice below and a petal frieze above.
 */
export const GRAIN_FRAG = /* glsl */ `
  varying vec2 vUv;
  float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p, float wrap) {
    vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
    #define H(o) hash(mod(i + o, wrap) + 7.0)
    return mix(mix(H(vec2(0.0)), H(vec2(1.0, 0.0)), u.x), mix(H(vec2(0.0, 1.0)), H(vec2(1.0)), u.x), u.y);
  }
  float worn(vec2 uv) {
    float v = 0.0, a = 0.5, s = 5.0;
    for (int i = 0; i < 6; i++) { v += a * noise(uv * s, s); s *= 2.0; a *= 0.52; }
    return v;
  }
  void main() {
    vec2 uv = vUv;
    float w = worn(uv);
    // Eight courses; each is cut into blocks of its own lengths.
    float row = floor(uv.y * 8.0);
    float along = uv.x * 4.0 + hash(vec2(row, 3.0));
    float block = floor(along);
    float cut = 0.32 + 0.36 * hash(vec2(mod(block, 4.0), row));
    float x = fract(along), y = fract(uv.y * 8.0);
    float left = step(x, cut);
    float edge = min(min(abs(x - cut), min(x, 1.0 - x)) * 0.25, min(y, 1.0 - y) * 0.125);
    float stone = smoothstep(0.0, 0.0034, edge) * (0.56 + 0.34 * hash(vec2(mod(block, 4.0) + left * 9.0, row + 2.0))) + (w - 0.5) * 0.62;
    // Tiles: channels down the slope, lapped in rows.
    float barrel = abs(sin(uv.x * 3.14159265 * 16.0));
    float lap = fract(uv.y * 10.0);
    float tiles = sqrt(barrel) * 0.62 + (1.0 - lap) * 0.3 + (hash(vec2(floor(uv.x * 16.0), floor(uv.y * 10.0))) - 0.5) * 0.14;
    // Eight-pointed stars, cut right through.
    vec2 q = abs(fract(uv * vec2(6.0, 6.0)) - 0.5);
    float star = max(max(q.x, q.y) , (q.x + q.y) * 0.7071);
    float star2 = min(max(q.x, q.y), (q.x + q.y) * 0.7071);
    vec2 c = 0.5 - q;
    float cross_ = min(max(c.x, c.y), (c.x + c.y) * 0.7071);
    float lattice = smoothstep(0.325, 0.355, star2 + 0.045) * smoothstep(0.10, 0.13, cross_);
    lattice = max(lattice, smoothstep(0.03, 0.02, abs(star - 0.40)));
    gl_FragColor = vec4(clamp(stone, 0.0, 1.0), clamp(tiles, 0.0, 1.0), w, lattice);
  }`;

export const SHADE_VERT = /* glsl */ `
  attribute vec4 aDay; attribute vec4 aNight;
  uniform float uCourse;
  varying vec3 vN; varying vec3 vP; varying vec3 vSky; varying vec3 vLamp; varying vec2 vKind; varying vec3 vEye;
  ${UNPACK}
  void main() {
    vP = unpacked();
    vN = normal;
    // Stored as square roots, which keeps the shadows fine.
    vSky = aDay.rgb * aDay.rgb * 3.0;
    vLamp = aNight.rgb * aNight.rgb * 3.0;
    vKind = vec2(aDay.a * 255.0, aNight.a);
    vEye = (cameraPosition - modelMatrix[3].xyz) / length(modelMatrix[0].xyz);
    // While the town is being built, stones come down onto the course being laid.
    vec3 at = vP;
    if (vKind.x < 15.5 || vKind.x > 17.5) at.y += 0.9 * pow(smoothstep(uCourse - 0.45, uCourse + 0.25, vP.y), 2.0);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(at, 1.0);
  }`;

export const SHADE_FRAG = /* glsl */ `
  uniform float uDay; uniform float uTime; uniform vec3 uSun; uniform sampler2D uGrain;
  uniform highp sampler2DShadow uShade; uniform mat4 uShadeAt; uniform float uShadeTexel; uniform vec3 uInk[22];
  uniform float uCourse; uniform float uLit; uniform float uMoon;
  varying vec3 vN; varying vec3 vP; varying vec3 vSky; varying vec3 vLamp; varying vec2 vKind; varying vec3 vEye;

  ${CUT}
  float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

  float sunlit(vec3 n) {
    vec3 at = (uShadeAt * vec4(vP + n * 0.012, 1.0)).xyz;
    if (abs(at.x - 0.5) > 0.5 || abs(at.y - 0.5) > 0.5) return 1.0;
    float s = 0.0;
    for (int i = 0; i < 9; i++) {
      vec2 o = vec2(float(i % 3) - 1.0, float(i / 3) - 1.0) * uShadeTexel * 1.1;
      s += texture(uShade, vec3(at.xy + o, at.z - 0.0004));
    }
    return s / 9.0;
  }

  vec3 skyAt(vec3 d) {
    vec3 day = mix(vec3(0.80, 0.86, 0.84), vec3(0.24, 0.52, 0.86), smoothstep(-0.05, 0.7, d.y)) + vec3(2.6, 2.1, 1.4) * pow(max(dot(d, uSun), 0.0), 60.0);
    vec3 night = mix(vec3(0.20, 0.12, 0.16), vec3(0.02, 0.03, 0.10), smoothstep(0.0, 0.5, d.y));
    return mix(night, day, uDay);
  }

  void main() {
    int kind = int(vKind.x + 0.5);
    if (beyondLeaf()) discard;
    // The course being laid is ragged, and pale with dust.
    bool lies = kind == 16 || kind == 17;
    float laid = lies ? 1.0 : uCourse - vP.y + (hash(floor(vP.xz * 7.0) + floor(vP.y * 9.0)) - 0.5) * 0.34;
    if (laid < 0.0) discard;
    float tone = vKind.y;
    // Never quite black: some light finds its way under any eave.
    vec3 sky = max(vSky, vec3(0.085, 0.09, 0.10));
    vec3 flatN = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
    vec3 n = flatN;
    vec3 look = normalize(vEye - vP);
    float away = length(vEye - vP);
    vec3 ink = uInk[kind];

    // Laid on from whichever side the wall faces.
    vec3 a = abs(flatN);
    vec3 across = a.x > a.z ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    bool lying = a.y > 0.72;
    vec3 up = lying ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
    if (lying) across = vec3(1.0, 0.0, 0.0);
    vec2 uv = vec2(dot(vP, across), dot(vP, up));

    bool masonry = kind == 0;
    bool rock = kind == 15;
    bool thatch = kind == 9 && flatN.y > 0.25;
    bool tiled = kind == 6;
    bool lattice = kind == 18;
    bool frieze = kind == 19;
    bool plaster = kind == 7 || kind == 21;
    bool smooth_ = kind == 1 || kind == 2 || kind == 20;
    float scale = masonry ? 2.5 : tiled ? 2.4 : lattice ? 3.0 : frieze ? 4.0 : 1.9;
    vec4 mask = masonry ? vec4(1.0, 0.0, 0.0, 0.0) : tiled ? vec4(0.0, 1.0, 0.0, 0.0) : (lattice || frieze) ? vec4(0.0, 0.0, 0.0, 1.0) : vec4(0.0, 0.0, 1.0, 0.0);
    float deep = masonry ? 0.0042 : rock ? 0.03 : thatch ? 0.0 : tiled ? 0.022 : lattice ? 0.02 : frieze ? 0.012 : plaster ? 0.006 : 0.004;
    if (kind == 16 || kind == 17 || kind == 8 || kind == 3 || kind == 13) deep = 0.0;
    vec4 g = texture2D(uGrain, uv * scale);
    float h = dot(g, mask);
    if (deep > 0.0) {
      float e = 0.0016;
      float hx = dot(texture2D(uGrain, uv * scale + vec2(e, 0.0)), mask) - h;
      float hy = dot(texture2D(uGrain, uv * scale + vec2(0.0, e)), mask) - h;
      n = normalize(n - (across * hx + up * hy) * deep * scale / e);
    }
    float straw = 0.0;
    if (thatch) {
      // Straw runs down the slope; its lower ends make ragged rows.
      vec2 run = vec2(dot(vP, normalize(cross(flatN, vec3(0.0, 1.0, 0.0)) + 1e-5)), vP.y);
      straw = texture2D(uGrain, vec2(run.x * 19.0, run.y * 0.7)).b;
      float row = fract(run.y * 11.0 + (texture2D(uGrain, vec2(run.x * 9.0, 0.4)).b - 0.5) * 0.7);
      straw = clamp((straw - 0.5) * 1.5 + 0.55, 0.0, 1.0) * mix(0.72, 1.0, smoothstep(0.0, 0.5, row));
      n = normalize(n + (texture2D(uGrain, vec2(run.x * 19.0 + 0.003, run.y * 0.7)).b - texture2D(uGrain, vec2(run.x * 19.0 - 0.003, run.y * 0.7)).b) * 1.0 * cross(flatN, vec3(0.0, 1.0, 0.0)));
    }
    float wear = texture2D(uGrain, uv * 0.43 + 0.31).b;
    float fine = g.b;

    vec3 base = ink * (0.86 + 0.28 * tone);
    float gloss = 0.04, rough = 24.0;
    if (masonry) {
      base *= 0.58 + 0.56 * h;
      // Up close the face of a block is pitted and scratched.
      vec4 near = texture2D(uGrain, uv * 9.7 + 0.13);
      float close = smoothstep(2.6, 0.7, away);
      base *= 1.0 + (near.b - 0.5) * 1.1 * close;
      n = normalize(n + (across * (near.b - texture2D(uGrain, uv * 9.7 + vec2(0.133, 0.13)).b) + up * (near.b - texture2D(uGrain, uv * 9.7 + vec2(0.13, 0.133)).b)) * 2.2 * close);
      // Each part of a wall has weathered its own way, and soot gathers under ledges.
      base = mix(base, base * vec3(1.12, 0.92, 0.78), smoothstep(0.42, 0.62, wear) * 0.8);
      base = mix(base, base * vec3(0.62, 0.60, 0.62), smoothstep(0.54, 0.74, texture2D(uGrain, vec2(uv.x * 1.3, uv.y * 0.31)).b) * 0.7);
    } else if (thatch) {
      base = mix(vec3(0.17, 0.10, 0.04), vec3(0.62, 0.42, 0.17), straw) * (0.8 + 0.4 * tone);
      base = mix(base, base * vec3(0.66, 0.68, 0.66), smoothstep(0.46, 0.68, wear) * 0.8);
    } else if (rock) {
      float strata = texture2D(uGrain, vec2(uv.x * 0.35, vP.y * 2.4 + wear * 0.5)).b;
      base = mix(ink * vec3(0.55, 0.50, 0.46), ink * vec3(1.15, 1.02, 0.88), smoothstep(0.3, 0.7, strata * 0.6 + fine * 0.4));
      base = mix(base, vec3(0.13, 0.19, 0.06), smoothstep(0.62, 0.85, flatN.y) * smoothstep(0.42, 0.58, wear) * 0.8);
    } else if (tiled) {
      base *= 0.55 + 0.6 * h;
      base = mix(base, base * vec3(0.72, 0.70, 0.66), smoothstep(0.48, 0.66, wear));
    } else if (lattice) {
      base = mix(vec3(0.030, 0.018, 0.016), base, h);
    } else if (frieze) {
      base = mix(base * 0.55, mix(base, uInk[1], 0.55), h);
    } else if (plaster) {
      base *= 0.86 + 0.24 * fine;
      // Damp climbs a plastered wall from its foot.
      base = mix(base * vec3(0.72, 0.64, 0.56), base, smoothstep(0.0, 0.10, vP.y + (wear - 0.5) * 0.12));
    } else if (smooth_) {
      base *= 0.90 + 0.18 * fine;
      // Old rain has left its streaks.
      float streak = texture2D(uGrain, vec2(uv.x * 2.6, uv.y * 0.22)).b;
      base *= 1.0 - 0.20 * smoothstep(0.50, 0.72, streak) * (lying ? 0.4 : 1.0);
      gloss = kind == 20 ? 0.10 : 0.05;
      rough = 40.0;
    } else if (kind == 4) {
      gloss = 0.85; rough = 90.0;
    } else if (kind == 8) {
      base = mix(ink * vec3(0.42, 0.55, 0.36), ink * vec3(1.05, 0.92, 0.50), tone) * (0.70 + 0.5 * hash(floor(vLeaf * 5.0) + floor(vP.xz * 12.0)));
    }

    float alpha = 1.0;
    if (kind == 16) {
      float r = length(vP.xz);
      float big = texture2D(uGrain, vP.xz * 0.11).b;
      float mid = texture2D(uGrain, vP.xz * 0.6).b;
      float small = texture2D(uGrain, vP.xz * 3.1).b;
      vec3 earth = mix(vec3(0.50, 0.33, 0.18), vec3(0.72, 0.53, 0.32), mid) * (0.72 + 0.5 * small);
      vec2 cell = vP.xz * vec2(0.9, 1.3); cell.x += floor(cell.y) * 0.37;
      vec2 f = fract(cell);
      float bank = smoothstep(0.0, 0.04, f.x) * smoothstep(1.0, 0.96, f.x) * smoothstep(0.0, 0.06, f.y) * smoothstep(1.0, 0.94, f.y);
      float crop = hash(floor(cell));
      float rows = 0.78 + 0.30 * sin(((crop > 0.5) ? vP.x : vP.z) * 130.0) * smoothstep(9.0, 4.0, away);
      vec3 field = mix(vec3(0.13, 0.27, 0.08), vec3(0.52, 0.45, 0.13), crop) * rows * (0.7 + 0.6 * small);
      field = mix(vec3(0.42, 0.32, 0.18), field, bank);
      vec3 grass = mix(vec3(0.20, 0.30, 0.10), vec3(0.42, 0.42, 0.18), small);
      earth = mix(earth, grass, smoothstep(0.50, 0.62, big * 0.6 + mid * 0.4) * 0.75);
      base = mix(earth, field, smoothstep(4.1, 4.7, r + big * 0.7));
      float road = smoothstep(0.50, 0.40, abs(vP.x + sin(vP.z * 0.8) * 0.05 * step(3.7, vP.z)) + (small - 0.5) * 0.06) * step(0.2, vP.z);
      float court = smoothstep(0.06, 0.0, max(abs(vP.x) - 2.25, abs(vP.z + 0.62) - 2.05));
      vec4 slab = texture2D(uGrain, vP.xz * 0.85);
      vec3 paved = vec3(0.50, 0.36, 0.24) * (0.5 + 0.55 * slab.r) * (0.75 + 0.5 * mid);
      base = mix(base, paved, max(road, court));
      n = normalize(vec3((slab.r - texture2D(uGrain, vP.xz * 0.85 + vec2(0.0016, 0.0)).r) * 2.2 * max(road, court), 1.0, (slab.r - texture2D(uGrain, vP.xz * 0.85 + vec2(0.0, 0.0016)).r) * 2.2 * max(road, court)));
      alpha = smoothstep(6.05, 4.9, r + big * 0.9);
    }

    float ndl = max(dot(n, uSun), 0.0);
    float facing = smoothstep(0.0, 0.12, dot(flatN, uSun));
    float sun = 0.0;
    if (uDay > 0.0 && ndl > 0.0) sun = ndl * facing * sunlit(flatN);
    if (kind == 8) sun = mix(sun, 0.42 * sunlit(flatN) + 0.10, 0.45);
    // The grain shuts out a little of the sky in its joints as well.
    float pit = deep > 0.0 ? mix(0.62, 1.0, smoothstep(0.1, 0.65, h)) : 1.0;
    vec3 sunInk = vec3(1.62, 1.33, 0.96);
    vec3 day = base * (sky * pit * vec3(0.98, 1.0, 1.06) + sunInk * sun);
    vec3 half_ = normalize(uSun + look);
    float fres = pow(1.0 - max(dot(n, look), 0.0), 5.0);
    vec3 shine = skyAt(reflect(-look, n));
    day += gloss * (kind == 4 ? ink : vec3(1.0)) * (pow(max(dot(n, half_), 0.0), rough) * sun * 7.0 + shine * (kind == 4 ? 0.7 : 0.35 * fres) * min(vec3(1.0), vSky));

    float flick = 0.93 + 0.07 * sin(uTime * 6.0 + vP.x * 5.0 + vP.z * 4.0);
    vec3 night = base * (vLamp * 2.0 * uLit * flick * pit + vec3(0.052, 0.072, 0.165) * uMoon * (0.35 + 0.65 * max(dot(n, normalize(vec3(0.5, 0.7, 0.2))), 0.0)) * min(vec3(1.0), vSky));
    if (kind == 4) night += ink * vLamp * 0.8 * uLit;
    if (kind == 13) {
      // Lit rooms behind the windows.
      vec2 bars = abs(fract(uv * vec2(38.0, 30.0)) - 0.5);
      float open_ = smoothstep(0.42, 0.36, max(bars.x, bars.y));
      night += (hash(floor(vP.xz * 5.0) + floor(vP.y * 4.0)) < uLit ? 1.0 : 0.0) * vec3(1.9, 0.86, 0.26) * (0.45 + 0.55 * hash(floor(vP.xz * 3.0) + tone)) * mix(0.35, 1.0, open_) * flick;
      day = mix(day, day * 0.4, open_);
    }
    vec3 col = mix(night, day, uDay);
    if (kind == 17) {
      vec2 r1 = vP.xz * 1.3 + uTime * vec2(0.013, 0.008), r2 = vP.zx * 2.1 - uTime * vec2(0.011, 0.014);
      vec2 ripple = vec2(texture2D(uGrain, r1).b - texture2D(uGrain, r1 + vec2(0.004, 0.0)).b, texture2D(uGrain, r2).b - texture2D(uGrain, r2 + vec2(0.004, 0.0)).b) * 2.4;
      vec3 wn = normalize(vec3(ripple.x, 1.0, ripple.y));
      float f = 0.05 + 0.95 * pow(1.0 - max(dot(wn, look), 0.0), 4.0);
      vec3 body = mix(vec3(0.01, 0.03, 0.05) + vLamp * uLit * vec3(0.10, 0.08, 0.05), vec3(0.03, 0.17, 0.19) * (0.4 + sunlit(vec3(0.0, 1.0, 0.0)) * 0.9), uDay);
      col = mix(body, skyAt(reflect(-look, wn)), f);
    }

    // Air between here and there.
    float haze = 1.0 - exp(-max(away - 7.0, 0.0) * 0.014);
    col = mix(col, mix(vec3(0.03, 0.04, 0.12), vec3(0.60, 0.68, 0.70), uDay), haze);
    // Film-like: bright stone rolls off instead of going flat white.
    col *= mix(1.25, 0.70, uDay);
    col += vec3(0.20, 0.19, 0.18) * pow(1.0 - smoothstep(0.0, 0.26, laid), 1.6) * (lies ? 0.0 : 1.0);
    col = mix(vec3(dot(col, vec3(0.30, 0.59, 0.11))), col, 0.86);
    col = clamp((col * (2.51 * col + 0.03)) / (col * (2.43 * col + 0.59) + 0.14), 0.0, 1.0);
    gl_FragColor = vec4(pow(col, vec3(0.4545)), alpha);
  }`;
