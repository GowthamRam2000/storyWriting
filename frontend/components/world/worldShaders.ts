/** GLSL for the relief, by night (uDay 0) and by day (uDay 1). MAX_FIRES must cover every empire in lib/empires.ts. */
export const MAX_FIRES = 24;

const NOISE = /* glsl */ `
  float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }
  float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
  }
  float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.03 + 11.7; a *= 0.5; }
    return v;
  }
`;

// The Himalaya stands about 13x higher than the Deccan in the data; the power
// curve lifts the plateau and the Ghats enough to read from above.
export const HEIGHT_POWER = 0.72;
export const HEIGHT_SCALE = 2.7;

export const LAND_VERT = /* glsl */ `
  uniform sampler2D uRelief;
  /** A level place for a town: where, how high, and how far it has been levelled. */
  uniform vec4 uSite;
  varying vec2 vUv;
  varying vec3 vPos;
  varying float vDist;
  void main() {
    vUv = uv;
    vec4 r = texture2D(uRelief, uv);
    vec3 p = position;
    p.y = pow(r.r, ${HEIGHT_POWER}) * ${HEIGHT_SCALE} * smoothstep(0.485, 0.53, r.g);
    p.y = mix(p.y, uSite.z, uSite.w * smoothstep(2.3, 0.95, distance(p.xz, uSite.xy)));
    vPos = p;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    vDist = -mv.z;
    gl_Position = projectionMatrix * mv;
  }
`;

export const LAND_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uRelief;
  uniform vec2 uTexel;
  uniform float uTime;
  uniform float uFar;
  uniform vec3 uMood;
  uniform float uDay;
  uniform vec3 uFirePos[${MAX_FIRES}];
  uniform vec3 uFireColor[${MAX_FIRES}];
  /** How far each empire was felt: middle, radius, strength. Only read while uSpread is above 0. */
  uniform vec4 uReach[${MAX_FIRES}];
  uniform float uSpread;
  varying vec2 vUv;
  varying vec3 vPos;
  varying float vDist;
  ${NOISE}

  float heightAt(vec2 uv) {
    return pow(texture2D(uRelief, uv).r, ${HEIGHT_POWER}) * ${HEIGHT_SCALE};
  }

  // Daylight: an atlas sheet. One flat sea, inked coasts, and relief printed
  // only where the stories happen; the lands around are left as bare paper.
  // The fade follows mountains and is wide on purpose, so it is never a border.
  vec3 atlas(vec4 r, vec3 n, float grain) {
    vec3 seaInk = vec3(0.780, 0.914, 0.953);
    vec3 ink = vec3(0.09, 0.27, 0.46);
    float px = max(fwidth(r.g), 0.0012);
    float land = smoothstep(0.5 - px, 0.5 + px, r.g);

    float lon = mix(62.0, 100.0, vUv.x), lat = mix(4.0, 38.0, vUv.y);
    float north = 28.8 + pow(max(90.0 - lon, 0.0) / 16.0, 1.6) * 7.5;
    float west = 66.0 + max(lat - 25.0, 0.0) * 0.38;
    float east = 92.6 + max(lat - 21.0, 0.0) * 0.62;
    float told = smoothstep(1.4, -0.4, lat - north) * smoothstep(-0.6, 1.2, lon - west) * smoothstep(1.0, -0.6, lon - east);

    float hgt = r.r;
    vec3 soil = mix(vec3(0.565, 0.815, 0.560), vec3(0.985, 0.835, 0.500), smoothstep(0.03, 0.16, hgt + grain * 0.03));
    soil = mix(soil, vec3(0.930, 0.580, 0.390), smoothstep(0.18, 0.40, hgt + grain * 0.05));
    soil = mix(soil, vec3(0.985, 0.985, 0.995), smoothstep(0.46, 0.74, hgt + grain * 0.08));
    float lam = max(dot(n, normalize(vec3(-0.62, 0.72, -0.48))), 0.0);
    vec3 relief = soil * mix(vec3(0.62, 0.60, 0.74), vec3(1.10), smoothstep(0.15, 0.98, lam));
    relief = mix(relief, vec3(0.10, 0.50, 0.78), smoothstep(0.25, 0.7, r.b) * 0.85);
    vec3 paper = vec3(0.965, 0.965, 0.945);
    vec3 col = mix(seaInk, mix(paper, min(relief, 1.0), told), land);

    // Waterlines: the engraver's way to say sea, thinning as they leave the shore.
    float sd = (0.5 - r.g) * 2.0;
    float ring = abs(fract(sd * 22.0) - 0.5) / max(fwidth(sd * 22.0), 0.0001);
    col = mix(col, vec3(0.27, 0.66, 0.80), (1.0 - smoothstep(0.0, 1.1, ring)) * smoothstep(0.17, 0.02, sd) * step(0.012, sd) * 0.55);
    float coast = 1.0 - smoothstep(0.6, 1.7, abs(r.g - 0.5) / px);
    return mix(col, ink, coast * mix(0.3, 0.9, max(told, step(lat, 21.0) * step(lon, 90.0))));
  }

  void main() {
    vec4 r = texture2D(uRelief, vUv);
    float shorePx = max(fwidth(r.g), 0.004);
    float land = smoothstep(0.5 - shorePx, 0.5 + shorePx, r.g);

    // Normals from the texture, so ridges stay crisp beyond the mesh density.
    float e = 1.4;
    float hx = heightAt(vUv + vec2(uTexel.x * e, 0.0)) - heightAt(vUv - vec2(uTexel.x * e, 0.0));
    float hz = heightAt(vUv + vec2(0.0, uTexel.y * e)) - heightAt(vUv - vec2(0.0, uTexel.y * e));
    float grain = fbm(vPos.xz * 5.0) - 0.5;
    vec3 n = normalize(vec3(-hx * 7.0 + grain * 0.35, 1.0, hz * 7.0 + grain * 0.35));

    // Moonlight from the north-west: teal lowlands, violet plateau, rose snow.
    vec3 moon = normalize(vec3(-0.62, 0.62, -0.48));
    float lam = max(dot(n, moon), 0.0);
    float hgt = r.r;
    vec3 ground = mix(vec3(0.040, 0.215, 0.400), vec3(0.300, 0.140, 0.470), smoothstep(0.02, 0.2, hgt));
    ground = mix(ground, vec3(0.98, 0.70, 0.72), smoothstep(0.42, 0.85, hgt + grain * 0.12));
    vec3 landCol = ground * (0.42 + lam * 1.5);
    // Contour lines, like an engraved plate.
    float lines = abs(fract(vPos.y * 7.0) - 0.5) / max(fwidth(vPos.y * 7.0), 0.0001);
    landCol += uMood * 0.10 * (1.0 - smoothstep(0.0, 1.4, lines)) * smoothstep(0.05, 0.2, vPos.y);

    // Rivers carry a moving glint downstream.
    float river = r.b;
    float glint = 0.55 + 0.45 * sin((vPos.x * 1.7 + vPos.z * 1.3) * 3.0 - uTime * 1.6);
    landCol += vec3(0.32, 0.62, 0.95) * river * (0.35 + glint * 0.5);

    // Sea: swell, moon sparkle, and ripples running along the shore.
    float sd = (0.5 - r.g) * 2.0;
    float swell = fbm(vPos.xz * 1.6 + vec2(uTime * 0.05, -uTime * 0.03));
    vec3 sea = mix(vec3(0.030, 0.060, 0.22), vec3(0.045, 0.16, 0.36), swell * 0.8);
    sea = mix(sea, vec3(0.05, 0.27, 0.42), smoothstep(0.5, 0.0, sd) * 0.7);
    float sparkle = pow(noise(vPos.xz * 26.0 + uTime * 0.9), 14.0);
    sea += vec3(0.75, 0.85, 1.0) * sparkle * 0.55;
    float ripple = smoothstep(0.82, 1.0, sin(sd * 42.0 - uTime * 1.1 + swell * 2.0)) * smoothstep(0.62, 0.02, sd);
    sea += mix(vec3(0.35, 0.75, 0.9), uMood, 0.35) * ripple * 0.2;

    vec3 col = mix(sea, landCol, land);
    float shore = smoothstep(0.022, 0.0, abs(r.g - 0.5));
    col += mix(vec3(0.5, 0.8, 1.0), uMood, 0.55) * shore * 0.5;

    // Firelight: each burning capital lights the land around it.
    vec3 fire = vec3(0.0);
    for (int i = 0; i < ${MAX_FIRES}; i++) {
      float power = uFirePos[i].z;
      if (power < 0.004) continue;
      vec2 d = uFirePos[i].xy - vPos.xz;
      float dd = dot(d, d);
      float flick = 0.92 + 0.08 * sin(uTime * (5.0 + float(i) * 0.37) + float(i) * 2.1);
      float reach = exp(-dd / (4.2 + grain * 1.6)) * 1.3 + exp(-dd / 0.22) * 1.2;
      vec3 L = normalize(vec3(d.x, 0.75, d.y));
      float facing = 0.35 + 0.65 * max(dot(n, L), 0.0);
      fire += uFireColor[i] * reach * facing * power * flick * mix(0.4, 1.0, land);
    }
    // Neighbouring fires add up; roll them off so a crowded south keeps its colour.
    float strongest = max(fire.r, max(fire.g, fire.b));
    vec3 glow = fire * (1.0 - exp(-strongest * 1.1)) / max(strongest, 0.001);
    col += glow * 0.85;

    // Slow cloud shadow, so the land is never still.
    float cloud = fbm(vPos.xz * 0.16 + vec2(uTime * 0.012, uTime * 0.004));
    col *= 0.82 + 0.3 * smoothstep(0.3, 0.65, cloud);

    // Fade into the night at the horizon and at the edge of the data.
    vec2 edge = smoothstep(vec2(0.0), vec2(0.09), vUv) * smoothstep(vec2(0.0), vec2(0.09), 1.0 - vUv);
    float fog = smoothstep(uFar * 0.72, uFar * 1.28, vDist);
    vec3 night = mix(vec3(0.030, 0.043, 0.135), uMood * 0.30, 0.35);
    col = mix(col, night, fog * 0.75);
    col = mix(col, atlas(r, n, grain), uDay);

    // Reach is a glow with no edge: the lands of these empires were never one clear line.
    if (uSpread > 0.0) {
      vec3 tint = vec3(0.0);
      float sum = 0.0, bare = 1.0;
      float drift = fbm(vPos.xz * 0.55 + uTime * 0.02) - 0.5;
      for (int i = 0; i < ${MAX_FIRES}; i++) {
        vec4 at = uReach[i];
        if (at.w < 0.004) continue;
        float k = smoothstep(1.3, 0.2, length(vPos.xz - at.xy) / at.z + drift * 0.7) * at.w;
        tint += uFireColor[i] * k;
        sum += k;
        bare *= 1.0 - k * 0.85;
      }
      if (sum > 0.001) {
        tint /= sum;
        float k = (1.0 - bare) * land * uSpread;
        vec3 lit = col + tint * k * (0.22 + 0.62 * lam);
        // Deeper than the lamp's own colour, which would only bleach the printed land.
        vec3 ink = tint * tint * 0.95;
        vec3 dyed = mix(col, col * 0.30 + ink * (0.42 + 0.55 * lam), k * 0.88);
        col = mix(lit, dyed, uDay);
      }
    }
    gl_FragColor = vec4(col, edge.x * edge.y);
  }
`;

export const SKY_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }
`;

// Stars wheel with the year, so dragging through time turns the whole sky.
export const SKY_FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform vec2 uRes;
  uniform float uTime;
  uniform float uSpin;
  uniform float uWarp;
  uniform float uHorizon;
  uniform vec3 uMood;
  uniform float uDay;
  ${NOISE}
  float stars(vec2 p, float density) {
    vec2 i = floor(p), f = fract(p) - 0.5;
    float h = hash(i);
    vec2 o = vec2(hash(i + 3.1), hash(i + 7.7)) - 0.5;
    float tw = 0.65 + 0.35 * sin(uTime * (0.6 + h * 2.0) + h * 40.0);
    return step(density, h) * smoothstep(0.09, 0.0, length(f - o * 0.7)) * tw;
  }
  void main() {
    vec2 p = (vUv - vec2(0.62, uHorizon + 0.12)) * vec2(uRes.x / uRes.y, 1.0);
    float up = clamp((vUv.y - uHorizon) / (1.0 - uHorizon), 0.0, 1.0);
    vec3 col = mix(vec3(0.030, 0.043, 0.135), vec3(0.045, 0.055, 0.22), up);
    float band = exp(-abs(vUv.y - uHorizon) * 6.5);
    col += uMood * band * 0.6;
    float rad = length(p);
    float ang = atan(p.y, p.x);
    float s = 0.0;
    // Smear along the arc while time is moving.
    for (int k = 0; k < 5; k++) {
      float a = ang + uSpin + float(k) * uWarp * 0.012;
      vec2 q = vec2(cos(a), sin(a)) * rad;
      s += stars(q * 26.0, 0.86) + stars(q * 52.0 + 9.0, 0.9) * 0.6;
    }
    col += vec3(0.92, 0.94, 1.0) * s * 0.2 * smoothstep(0.0, 0.18, up) * (1.0 + uWarp);
    float milky = fbm(vec2(ang * 1.4 + uSpin * 1.4, rad * 2.4)) * smoothstep(0.05, 0.6, up);
    col += mix(vec3(0.16, 0.16, 0.42), uMood, 0.3) * pow(milky, 2.0) * 0.5;
    // By day the sheet simply continues: same colour as the atlas sea.
    col = mix(col, vec3(0.780, 0.914, 0.953), uDay);
    gl_FragColor = vec4(col, 1.0);
  }
`;

export const EMBER_VERT = /* glsl */ `
  attribute vec4 aSeed; // xy: scatter, z: phase, w: speed
  attribute float aFire;
  uniform vec3 uFirePos[${MAX_FIRES}];
  uniform vec3 uFireColor[${MAX_FIRES}];
  uniform float uFireY[${MAX_FIRES}];
  uniform float uTime;
  uniform float uPixel;
  uniform float uDay;
  varying float vAlpha;
  varying vec3 vColor;
  void main() {
    int i = int(aFire + 0.5);
    float power = uFirePos[i].z;
    float t = fract(aSeed.z + uTime * mix(0.10, 0.34, aSeed.w));
    vec2 swirl = vec2(sin(t * 7.0 + aSeed.z * 30.0), cos(t * 6.0 + aSeed.x * 30.0)) * 0.13 * t;
    vec3 p = vec3(uFirePos[i].x, uFireY[i], uFirePos[i].y);
    p.xz += (aSeed.xy - 0.5) * 0.2 * (1.0 - t * 0.5) + swirl;
    p.y += t * mix(0.5, 1.8, aSeed.w) * power;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = mix(26.0, 9.0, t) * uPixel * (0.4 + aSeed.w) * 7.0 / -mv.z;
    vAlpha = smoothstep(0.0, 0.08, t) * pow(1.0 - t, 1.6) * power * (1.0 - uDay);
    vColor = mix(vec3(1.0, 0.86, 0.55), uFireColor[i], smoothstep(0.0, 0.5, t));
  }
`;

export const EMBER_FRAG = /* glsl */ `
  precision highp float;
  varying float vAlpha;
  varying vec3 vColor;
  void main() {
    float core = smoothstep(0.5, 0.0, length(gl_PointCoord - 0.5));
    gl_FragColor = vec4(vColor * core * vAlpha, core * vAlpha);
  }
`;
