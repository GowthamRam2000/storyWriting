import type { ReactNode } from "react";

/**
 * One drawn emblem per empire, each from something that empire made or was
 * known for. 32px grid, 1.75 stroke in currentColor, with a single solid
 * accent so they hold together at 18px on the map and at 200px on a hero.
 */
const EMBLEMS: Record<string, ReactNode> = {
  // The twin carp of the Pandya seal.
  "pandya-dynasty": (
    <>
      <path d="M11 5c5 4 5 13 0 18-5-5-5-14 0-18Z" />
      <path d="M21 5c5 4 5 13 0 18-5-5-5-14 0-18Z" />
      <path d="m7 28 4-5 4 5M17 28l4-5 4 5" />
      <circle cx="11" cy="10.5" r="1.4" fill="currentColor" stroke="none" />
      <circle cx="21" cy="10.5" r="1.4" fill="currentColor" stroke="none" />
    </>
  ),
  // A wheel, as on Ashoka's pillars.
  "maurya-empire": (
    <>
      <circle cx="16" cy="16" r="11.5" />
      {[0, 30, 60, 90, 120, 150].map((a) => (
        <path key={a} d="M16 4.5v23" transform={`rotate(${a} 16 16)`} strokeWidth="1.2" />
      ))}
      <circle cx="16" cy="16" r="3" fill="currentColor" stroke="none" />
    </>
  ),
  // The Chera bow and arrow.
  "chera-dynasty": (
    <>
      <path d="M11 4c14 4 14 20 0 24" />
      <path d="M11 4v24" strokeWidth="1.2" />
      <path d="M4 16h22" />
      <path d="m22.5 11.5 6 4.5-6 4.5Z" fill="currentColor" stroke="none" />
    </>
  ),
  // An ocean-going ship under sail.
  "chola-empire": (
    <>
      <path d="M3.5 20.5h25c-1.5 4.5-5 7-9 7h-7c-4 0-7.5-2.500-9-7Z" fill="currentColor" stroke="none" />
      <path d="M15 20V3.500" />
      <path d="M15 5c7 1.500 9.500 6.500 9 12h-9M12 8c-4 2-5.500 5-5.500 9H12Z" />
    </>
  ),
  // The Amaravati stupa.
  "satavahana-empire": (
    <>
      <path d="M5 23c0-14 22-14 22 0Z" fill="currentColor" stroke="none" />
      <path d="M3 27.500h26M13 12V8.500h6V12M16 8.500V3M12.500 5.500h7" />
    </>
  ),
  // The Shore Temple's two spires.
  "pallava-empire": (
    <>
      <path d="M12 4 5.500 23h13Z" />
      <path d="M8.500 14.500h7M10 10h4" strokeWidth="1.2" />
      <path d="m23 11 4.500 12H18.700Z" fill="currentColor" stroke="none" />
      <path d="M3 27.500c2-2 4.300-2 6.500 0s4.300 2 6.500 0 4.300-2 6.500 0 4.300 2 6.500 0" />
    </>
  ),
  // Aryabhata's sky: orbits around a fixed point.
  "gupta-empire": (
    <>
      <circle cx="16" cy="16" r="3.500" fill="currentColor" stroke="none" />
      <ellipse cx="16" cy="16" rx="13" ry="5.500" transform="rotate(-28 16 16)" />
      <ellipse cx="16" cy="16" rx="13" ry="5.500" transform="rotate(62 16 16)" />
      <circle cx="27.300" cy="9.900" r="1.700" fill="currentColor" stroke="none" />
    </>
  ),
  // The sun of Mewar.
  "rajput-mewar": (
    <>
      <circle cx="16" cy="16" r="5.500" fill="currentColor" stroke="none" />
      {Array.from({ length: 12 }, (_, i) => (
        <path key={i} d={i % 2 ? "M16 7V4.500" : "M16 7.500V2.500"} transform={`rotate(${i * 30} 16 16)`} />
      ))}
    </>
  ),
  // Kailasa: a temple cut down out of the cliff.
  "rashtrakuta-empire": (
    <>
      <path d="M3 28V7l5-3.500h16L29 7v21" />
      <path d="M9 28V17l3-2v-3l4-3.500 4 3.500v3l3 2v11Z" fill="currentColor" stroke="none" />
    </>
  ),
  // The star plan of a Hoysala shrine.
  "hoysala-empire": (
    <>
      <rect x="7" y="7" width="18" height="18" />
      <rect x="7" y="7" width="18" height="18" transform="rotate(45 16 16)" />
      <circle cx="16" cy="16" r="3.700" fill="currentColor" stroke="none" />
    </>
  ),
  // The torana gateway at Warangal.
  "kakatiya-dynasty": (
    <>
      <path d="M8 28V9M24 28V9M12 28V15M20 28V15M12 15h8" />
      <path d="M3 9.500C7 9 9 7 10 4.500h12c1 2.500 3 4.500 7 5Z" fill="currentColor" stroke="none" />
    </>
  ),
  // The banded minar of Delhi.
  "delhi-sultanate": (
    <>
      <path d="m10.500 28 2.500-22h6l2.500 22Z" />
      <path d="M10.800 21.500h10.400M11.700 14.500h8.600" />
      <path d="M12 6h8c0-2.500-1.800-4-4-4s-4 1.500-4 4Z" fill="currentColor" stroke="none" />
      <path d="M6 28h20" />
    </>
  ),
  // A long war boat on the Brahmaputra.
  "ahom-kingdom": (
    <>
      <path d="M2.500 9c2 7 6 10 13.500 10S27.500 16 29.500 9c-.5 9-5 14-13.500 14S3 18 2.500 9Z" fill="currentColor" stroke="none" />
      <path d="M10 15 7.500 27M16 15v13M22 15l2.500 12" />
      <path d="M12 12V7.500h8V12" />
    </>
  ),
  // The stone chariot at Hampi.
  "vijayanagara-empire": (
    <>
      <path d="M8 17V11l3-2 5-5 5 5 3 2v6Z" />
      <path d="M13.500 17v-5h5v5M4 17.500h24" />
      <circle cx="10" cy="23.500" r="4.500" fill="currentColor" stroke="none" />
      <circle cx="22" cy="23.500" r="4.500" fill="currentColor" stroke="none" />
    </>
  ),
  // A marble dome over an arch.
  "mughal-empire": (
    <>
      <path d="M8 15c-3-5 3-7 8-12 5 5 11 7 8 12Z" fill="currentColor" stroke="none" />
      <path d="M6 28V15h20v13M12.500 28v-5c0-2 1.500-3 3.500-4.500 2 1.500 3.500 2.500 3.500 4.500v5" />
    </>
  ),
  // A Sahyadri hill fort with its flag.
  "maratha-empire": (
    <>
      <path d="M2.500 28 9 17h14l6.500 11" />
      <path d="M9 17v-4h3.500v2h2v-2h3v2h2v-2H23v4" />
      <path d="M16 13V3" />
      <path d="m16 3 9 2.500-5.500 1.500L25 9l-9 .5Z" fill="currentColor" stroke="none" />
    </>
  ),
  // The iron-cased rocket of Mysore.
  "mysore-kingdom": (
    <>
      <path d="m17 9 6 6 5-11Z" fill="currentColor" stroke="none" />
      <path d="m17 9-7.500 7.500 6 6L23 15M12.500 19.500 3.500 28.500" />
      <path d="m8 14-3 1.500M18 24l-1.500 3" />
    </>
  ),
  // The two-humped camel of the snow-mountain roads.
  "kushan-empire": (
    <>
      <path d="M8 18.500c-.5-5 .5-9.500 3-9.500s2.500 4.500 4.500 4.500S17.500 9 20 9s3.500 4.500 3 9.500c-4 2.500-11 2.500-15 0Z" fill="currentColor" stroke="none" />
      <path d="M22.500 17.500c3.500 1 4-2 4-5.500V7.500c0-2 3-2 4 .5" />
      <path d="M9 18v9.500M13 20v7.500M18.500 20v7.500M22 18.500v9M8 15.500c-2 .5-2.500 2-2.500 4.500" />
      <path d="M11 12.500v5M20 12.500v5" stroke="none" />
    </>
  ),
  // A kalgi, the jewelled plume of a Lahore turban.
  "sikh-empire": (
    <>
      <path d="M16 16C14 9 18 3 26 3.500c-1 7-4 11-10 12.500Z" />
      <path d="M16 16c2-4.500 4.500-7.500 8-10" strokeWidth="1.2" />
      <path d="M16 16c4 3.500 5 6 5 8a5 5 0 0 1-10 0c0-2 1-4.500 5-8Z" fill="currentColor" stroke="none" />
      <path d="M5 20c1 2 3 3 5.500 3.500M27 20c-1 2-3 3-5.500 3.500" />
    </>
  ),
};

export function EmpireEmblem({ id, className }: { id: string; className?: string }) {
  return (
    <svg
      viewBox="0 0 32 32"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      {EMBLEMS[id] ?? <circle cx="16" cy="16" r="10" />}
    </svg>
  );
}
