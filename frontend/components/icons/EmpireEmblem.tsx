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
  // A square seal: the one-horned animal under a line of signs.
  "indus-valley": (
    <>
      <rect x="4" y="4" width="24" height="24" rx="2.500" />
      <path d="M8 8.500v3M11.500 8.500l2 3M13.500 8.500l-2 3M17 8.500v3M19 8.500v3M22 11.500c0-4 3-4 3 0" strokeWidth="1.3" />
      <path d="M8 24v-6.500c0-2 1-2.500 3-2.500h6.500l2-2.500 4.500 1.500v2.500l-3 .5v7h-2v-4.500h-7V24Z" fill="currentColor" stroke="none" />
      <path d="M20.500 13c0-1.500 1.500-1.500 3.500-2" strokeWidth="1.3" />
    </>
  ),
  // A punch-marked coin: a cut bit of silver, struck again and again.
  "mahajanapadas": (
    <>
      <path d="M8.500 4h14L28 9.500v14L23.500 28H7.500L4 23V8Z" />
      <circle cx="11.500" cy="11.500" r="2.200" fill="currentColor" stroke="none" />
      <path d="M11.500 7v1.300M11.500 14.700V16M7 11.500h1.300M14.700 11.500H16M8.300 8.300l.9.9M13.800 13.800l.9.9M8.300 14.700l.9-.9M13.800 9.200l.9-.9" strokeWidth="1.3" />
      <path d="M19 13.500c0-2 1.200-3 2.500-3s2.500 1 2.500 3M19 13.500h5" strokeWidth="1.3" />
      <circle cx="20.500" cy="21" r="3.500" strokeWidth="1.3" />
      <path d="M20.500 17.500v7M17 21h7" strokeWidth="1.3" />
      <path d="M8 24c0-3 2-3 2-5.500 0 2.500 2.500 2.500 2.500 5.500Z" fill="currentColor" stroke="none" />
    </>
  ),
  // Varaha, the boar of the Chalukya banner.
  "chalukya-empire": (
    <>
      <path d="M4 17c1-5 6-8 12-7 1-2 2.500-3 4-3l-.3 3.500c3 1 5 3 5.800 5.500l3 1.500v2.500l-5 1c-1.500 1.300-3 2-5 2H8.500C5.500 22.500 4 20 4 17Z" fill="currentColor" stroke="none" />
      <path d="M8 22v5M12 22.500V27M17 22.500V27M20.500 22v5" />
      <path d="M24.500 20.500c2 0 3-1.500 2.500-4" />
      <path d="M4 16c-1.500-1-1.500-3 .5-3.500M8 9l1-2.500M11.500 8l.5-2.500" strokeWidth="1.3" />
    </>
  ),
  // A palm-leaf book, strung, with a painted square in its middle.
  "pala-empire": (
    <>
      <path d="M2.500 8h27v5h-27ZM2.500 19.500h27v5h-27Z" />
      <path d="M12.500 8h7v5h-7ZM12.500 19.500h7v5h-7Z" fill="currentColor" stroke="none" />
      <path d="M8 13v6.500M24 13v6.500" />
      <path d="M5 10.500h1M10 10.500h.5M22 10.500h.5M26.500 10.500h.5M5 22h1M10 22h.5M22 22h.5M26.500 22h.5" strokeWidth="1.3" />
    </>
  ),
  // The great sundial of Jaipur: a stair to the sky and its curved scale.
  "amber-jaipur": (
    <>
      <path d="M8 27V22L22 5v22Z" fill="currentColor" stroke="none" />
      <path d="M3 17c0 6 5.500 10 13 10s13-4 13-10" />
      <path d="M22 5h3M3 17h3M26 17h3M5 22l2-1M27 22l-2-1" />
      <path d="M22 5V3" strokeWidth="1.3" />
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
