import { eraBand, type EraBand } from "@/lib/empires";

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
  "mahajanapadas": { place: "Rajagriha", lon: 85.42, lat: 25.03, side: "below" },
  "chalukya-empire": { place: "Badami", lon: 75.68, lat: 15.92, side: "left" },
  "pala-empire": { place: "Somapura", lon: 88.98, lat: 25.03, side: "right" },
  "amber-jaipur": { place: "Amber", lon: 75.85, lat: 26.99, side: "left" },
};

/**
 * How far each empire was felt at its height, for the glow on /time: the rough
 * middle and half-width of its lands in degrees, and the years of that height.
 * Broad on purpose. It is drawn as light without an edge and is not a border.
 */
export const REACH: Record<string, { lon: number; lat: number; r: number; height: [number, number] }> = {
  "mahajanapadas": { lon: 82, lat: 26, r: 5, height: [-500, -360] },
  "maurya-empire": { lon: 79, lat: 23.5, r: 10.5, height: [-265, -232] },
  "satavahana-empire": { lon: 77, lat: 18.3, r: 4.8, height: [80, 190] },
  "kushan-empire": { lon: 73.5, lat: 31, r: 6.4, height: [110, 220] },
  "chera-dynasty": { lon: 76.5, lat: 10.6, r: 1.9, height: [50, 230] },
  "pandya-dynasty": { lon: 78.4, lat: 10.4, r: 3, height: [1250, 1310] },
  "chola-empire": { lon: 79.4, lat: 12.2, r: 4.6, height: [1010, 1120] },
  "pallava-empire": { lon: 79.4, lat: 13, r: 2.8, height: [630, 730] },
  "gupta-empire": { lon: 81, lat: 25.3, r: 7.4, height: [385, 470] },
  "chalukya-empire": { lon: 76.2, lat: 16.8, r: 4.6, height: [615, 740] },
  "pala-empire": { lon: 86.6, lat: 25, r: 4.6, height: [790, 860] },
  "rashtrakuta-empire": { lon: 76.4, lat: 18.6, r: 5.6, height: [800, 960] },
  "hoysala-empire": { lon: 76.4, lat: 13.2, r: 2.4, height: [1120, 1300] },
  "kakatiya-dynasty": { lon: 79.6, lat: 17.2, r: 3, height: [1200, 1318] },
  "delhi-sultanate": { lon: 77.8, lat: 26, r: 7.2, height: [1300, 1350] },
  "rajput-mewar": { lon: 74.2, lat: 24.9, r: 1.9, height: [1440, 1530] },
  "amber-jaipur": { lon: 75.8, lat: 27, r: 1.7, height: [1600, 1750] },
  "ahom-kingdom": { lon: 94, lat: 26.8, r: 2.2, height: [1670, 1780] },
  "vijayanagara-empire": { lon: 77.2, lat: 14, r: 4.3, height: [1430, 1560] },
  "mughal-empire": { lon: 78, lat: 26, r: 9.4, height: [1600, 1710] },
  "maratha-empire": { lon: 76.3, lat: 20.5, r: 6, height: [1740, 1800] },
  "mysore-kingdom": { lon: 76.5, lat: 13, r: 2.5, height: [1780, 1796] },
  "sikh-empire": { lon: 73.6, lat: 32.2, r: 3.3, height: [1820, 1845] },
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

/** Sky and shoreline light by the age of the year you are in. */
const MOOD: Record<EraBand, string> = {
  ancient: "#E8612E",
  classical: "#12B5A2",
  medieval: "#DB4B8C",
  modern: "#4F7BFF",
};
export const moodOf = (year: number) => MOOD[eraBand(year < 0 ? `${-year} BCE` : `${year} CE`) ?? "medieval"];

/** Extent of public/images/world/relief.webp. R = height, G = distance to shore (0.5 is the coast), B = rivers.
 *  india.webp, over the same ground, is the distance to India's boundary (scripts/make-outline.py). */
export const RELIEF = { src: "/images/world/relief.webp", india: "/images/world/india.webp", lon0: 62, lon1: 100, lat0: 4, lat1: 38 };
/** One world unit is a degree of latitude; longitude is squeezed for the middle of the map. */
export const LON_SCALE = 0.93;
export const WORLD_W = (RELIEF.lon1 - RELIEF.lon0) * LON_SCALE;
export const WORLD_H = RELIEF.lat1 - RELIEF.lat0;
/** The lands round it, coded the same but coarser (scripts/make-around.py), so the map runs off the screen. */
export const AROUND = { src: "/images/world/around.webp", lon0: 38, lon1: 122, lat0: -10, lat1: 55 };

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
