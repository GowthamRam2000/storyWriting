/**
 * Where each empire is marked on the world: its seat of power, following
 * `capital` in scripts/empire_fact_sheets. One seat stands for a whole empire;
 * the map never draws territory, whose edges are disputed and moved constantly.
 */
export interface Seat {
  place: string;
  lon: number;
  lat: number;
  /** Which side of the marker the name sits on, so the crowded south stays legible. */
  side: "left" | "right" | "below";
}

/** What falls or rises over an empire's painting; embers where nothing is listed. */
export const WEATHER: Record<string, "embers" | "petals" | "rain"> = {
  "ahom-kingdom": "rain",
  "chera-dynasty": "rain",
  "mughal-empire": "petals",
  "gupta-empire": "petals",
  "pala-empire": "rain",
  "amber-jaipur": "petals",
  "vijayanagara-empire": "petals",
  "mysore-kingdom": "petals",
};

export const SEATS: Record<string, Seat> = {
  "chola-empire": { place: "Thanjavur", lon: 79.14, lat: 10.79, side: "right" },
  "maurya-empire": { place: "Pataliputra", lon: 85.14, lat: 25.61, side: "right" },
  "gupta-empire": { place: "Pataliputra", lon: 85.14, lat: 25.61, side: "right" },
  "mughal-empire": { place: "Agra", lon: 78.02, lat: 27.18, side: "right" },
  "vijayanagara-empire": { place: "Hampi", lon: 76.46, lat: 15.34, side: "right" },
  "maratha-empire": { place: "Raigad", lon: 73.44, lat: 18.23, side: "right" },
  "sikh-empire": { place: "Lahore", lon: 74.34, lat: 31.55, side: "right" },
  "kushan-empire": { place: "Purushapura", lon: 71.57, lat: 34.01, side: "right" },
  "pallava-empire": { place: "Kanchipuram", lon: 79.7, lat: 12.83, side: "right" },
  "ahom-kingdom": { place: "Garhgaon", lon: 94.75, lat: 26.94, side: "left" },
  "chera-dynasty": { place: "Muziris", lon: 76.2, lat: 10.15, side: "left" },
  "delhi-sultanate": { place: "Delhi", lon: 77.18, lat: 28.52, side: "right" },
  "hoysala-empire": { place: "Halebidu", lon: 75.99, lat: 13.21, side: "left" },
  "kakatiya-dynasty": { place: "Warangal", lon: 79.6, lat: 17.96, side: "right" },
  "mysore-kingdom": { place: "Srirangapatna", lon: 76.69, lat: 12.42, side: "below" },
  "pandya-dynasty": { place: "Madurai", lon: 78.12, lat: 9.92, side: "below" },
  "rajput-mewar": { place: "Chittorgarh", lon: 74.65, lat: 24.89, side: "left" },
  "rashtrakuta-empire": { place: "Manyakheta", lon: 77.16, lat: 17.19, side: "right" },
  "satavahana-empire": { place: "Pratishthana", lon: 75.38, lat: 19.48, side: "right" },
  "indus-valley": { place: "Mohenjo-daro", lon: 68.14, lat: 27.33, side: "right" },
  "mahajanapadas": { place: "Rajagriha", lon: 85.42, lat: 25.03, side: "below" },
  "chalukya-empire": { place: "Badami", lon: 75.68, lat: 15.92, side: "left" },
  "pala-empire": { place: "Somapura", lon: 88.98, lat: 25.03, side: "right" },
  "amber-jaipur": { place: "Amber", lon: 75.85, lat: 26.99, side: "left" },
};

/** Where the subject stands across each landscape painting, 0 left to 1 right, for an upright crop. Unlisted: the middle. */
export const PAINTING_FOCUS: Record<string, number> = {
  "ahom-kingdom": 0.42,
  "chola-empire": 0.3,
  "delhi-sultanate": 0.36,
  "gupta-empire": 0.28,
  "kakatiya-dynasty": 0.6,
  "kushan-empire": 0.45,
  "maratha-empire": 0.22,
  "maurya-empire": 0.25,
  "pallava-empire": 0.72,
  "pandya-dynasty": 0.42,
  "rajput-mewar": 0.3,
  "satavahana-empire": 0.44,
};

/** Extent of public/images/world/relief.webp. R = height, G = distance to shore (0.5 is the coast), B = rivers. */
export const RELIEF = { src: "/images/world/relief.webp", lon0: 62, lon1: 100, lat0: 4, lat1: 38 };
/** One world unit is a degree of latitude; longitude is squeezed for the middle of the map. */
const LON_SCALE = 0.93;
export const WORLD_W = (RELIEF.lon1 - RELIEF.lon0) * LON_SCALE;
export const WORLD_H = RELIEF.lat1 - RELIEF.lat0;

/** Longitude/latitude to world x/z (north is -z), with the map centred on the origin. */
export function toWorld(lon: number, lat: number): [number, number] {
  return [
    (lon - (RELIEF.lon0 + RELIEF.lon1) / 2) * LON_SCALE,
    (RELIEF.lat0 + RELIEF.lat1) / 2 - lat,
  ];
}

/** An empire's emblem as a line drawing on the page: glowing by night, inked by day. */
export const emblemInk = (hex?: string) => `color-mix(in srgb, ${lightOf(hex)} var(--emblem-hue), ${inkOf(hex)})`;

/** The same dye, dark enough for a line or a word on a light page (4.5:1 on white). */
export function inkOf(hex = "#FFB627"): string {
  const [h, s] = hslOf(hex);
  let l = 0.5;
  while (l > 0.2 && 1.05 / (luminance(h, s, l) + 0.05) < 4.8) l -= 0.01;
  return `hsl(${Math.round(h)}, ${Math.round(s * 100)}%, ${Math.round(l * 100)}%)`;
}

function luminance(h: number, s: number, l: number): number {
  const a = s * Math.min(l, 1 - l);
  const channel = (n: number) => {
    const k = (n + h / 30) % 12;
    const v = l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1));
    return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * channel(0) + 0.7152 * channel(8) + 0.0722 * channel(4);
}

/**
 * An empire's colour as light. Several stored colours are too dark to glow
 * (Mughal violet, Maurya red), so lift them while keeping the hue.
 */
export function lightOf(hex = "#FFB627"): string {
  const [h, s, l] = hslOf(hex);
  return `hsl(${Math.round(h)}, ${Math.round(Math.max(s, 0.78) * 100)}%, ${Math.round(Math.max(l, 0.63) * 100)}%)`;
}

/** Hue in degrees, saturation and lightness 0 to 1. */
function hslOf(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  const [r, g, b] = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => v / 255);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;
  let h = 0;
  if (d) h = max === r ? ((g - b) / d + 6) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  const l = (max + min) / 2;
  const s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
  return [h * 60, s, l];
}
