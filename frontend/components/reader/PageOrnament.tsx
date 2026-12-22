import { useId, type ReactNode } from "react";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { inkOf, lightOf } from "@/lib/geo";
import { cn } from "@/lib/utils";

const solid = { fill: "currentColor", stroke: "none" } as const;

/**
 * One repeat of each empire's border, from the things its own makers repeated:
 * friezes, textiles, railings. 24px square, drawn to stack top to bottom.
 */
const MOTIFS: Record<string, ReactNode> = {
  // The carp of the Pandya seal, nose to tail.
  "pandya-dynasty": (
    <>
      <path d="M12 2c5 5 5 11 0 16-5-5-5-11 0-16ZM8 22.500l4-4.500 4 4.500M9.500 11h5" />
      <circle cx="12" cy="7" r="1.300" {...solid} />
    </>
  ),
  // Wheels off Ashoka's capitals.
  "maurya-empire": (
    <>
      <circle cx="12" cy="12" r="8.500" />
      <path d="M12 3.500v17M3.500 12h17M6 6l12 12M18 6 6 18" strokeWidth="1" />
      <circle cx="12" cy="12" r="2.500" {...solid} />
    </>
  ),
  // A palm frond from the Malabar coast.
  "chera-dynasty": <path d="M12 0v24M12 9 4 3M12 9l8-6M12 17l-8-6M12 17l8-6M12 25l-8-6M12 25l8-6" />,
  // Sails over a swell.
  "chola-empire": (
    <>
      <path d="M0 19c4-4 8-4 12 0s8 4 12 0" />
      <path d="M11 15V3c6 2 8 7 7 12Z" {...solid} />
      <path d="M8 7c-2 2-3 5-3 8h3Z" />
    </>
  ),
  // Lotus medallions of the Amaravati railing.
  "satavahana-empire": (
    <>
      {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
        <path key={a} d="M12 8.500c-2.500-2-2.500-5 0-7 2.500 2 2.500 5 0 7Z" transform={`rotate(${a} 12 12)`} />
      ))}
      <circle cx="12" cy="12" r="2.200" {...solid} />
    </>
  ),
  // The sea at Mamallapuram.
  "pallava-empire": (
    <>
      <path d="M2 8c0-5 8-6 9-1 .500 3-3.500 3.500-3.500 1M11 7c2 4 7 4 11 0" />
      <path d="M22 19c0-5-8-6-9-1-.500 3 3.500 3.500 3.500 1M13 18c-2 4-7 4-11 0" />
    </>
  ),
  // Stars, for the astronomers.
  "gupta-empire": (
    <>
      <path d="m12 3 2.300 6.700L21 12l-6.700 2.300L12 21l-2.300-6.700L3 12l6.700-2.300Z" />
      <circle cx="12" cy="12" r="1.500" {...solid} />
      <path d="M4 1v3M2.500 2.500h3M20 20v3M18.500 21.500h3" strokeWidth="1.100" />
    </>
  ),
  // The rayed sun of Mewar.
  "rajput-mewar": (
    <>
      <circle cx="12" cy="12" r="3.600" {...solid} />
      {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
        <path key={a} d="M12 6V2.500" transform={`rotate(${a} 12 12)`} />
      ))}
    </>
  ),
  // Storeys cut down through the rock.
  "rashtrakuta-empire": (
    <>
      <path d="M2.500 22v-7H6V9h3.500V3h5v6H18v6h3.500v7Z" />
      <path d="M10 22v-6l2-2.500 2 2.500v6Z" {...solid} />
    </>
  ),
  // The star plan of a shrine.
  "hoysala-empire": (
    <>
      <path d="M5.500 5.500h13v13h-13ZM12 2.800l9.200 9.200-9.200 9.200L2.800 12Z" />
      <circle cx="12" cy="12" r="2.300" {...solid} />
    </>
  ),
  // The torana at Warangal.
  "kakatiya-dynasty": (
    <>
      <path d="M5 22V9.500M19 22V9.500M9 22v-8h6v8" />
      <path d="M1.500 9.500c4-.700 6.500-3 7.500-6.500h6c1 3.500 3.500 5.800 7.500 6.500Z" {...solid} />
    </>
  ),
  // Knotted star tilework.
  "delhi-sultanate": (
    <>
      <path d="M7 7h10v10H7ZM12 5l7 7-7 7-7-7ZM12 0v5M12 19v5M0 12h5M19 12h5" />
      <path d="m12 9.500 2.500 2.500-2.500 2.500L9.500 12Z" {...solid} />
    </>
  ),
  // The woven lozenge of a gamosa.
  "ahom-kingdom": (
    <>
      <path d="m12 1.500 9 10.500-9 10.500L3 12ZM1 4l3 3M23 4l-3 3M1 20l3-3M23 20l-3-3" />
      <path d="m12 7.500 4 4.500-4 4.500L8 12Z" {...solid} />
    </>
  ),
  // Cusped arches of the Hampi pavilions, a bud in each.
  "vijayanagara-empire": (
    <>
      <path d="M4 23V13c0-3 2-3 3-5 1-1.800 3-2 5-6 2 4 4 4.200 5 6 1 2 3 2 3 5v10" />
      <path d="M12 20c-4-3-3-7 0-9.500 3 2.500 4 6.500 0 9.500Z" {...solid} />
    </>
  ),
  // A flowering plant, as in inlaid marble.
  "mughal-empire": (
    <>
      <path d="M12 24V11M12 21c-5 0-7-3-7.500-6 4 0 7 2 7.500 6ZM12 21c5 0 7-3 7.500-6-4 0-7 2-7.500 6Z" />
      <path d="M12 11C8 9 8.500 5 9 3c1.500.500 2.300 1.300 3 2.500C12.700 4.300 13.500 3.500 15 3c.500 2 1 6-3 8Z" {...solid} />
    </>
  ),
  // Pennants over the hill forts.
  "maratha-empire": (
    <>
      <path d="M6 1v22M3 23h6" />
      <path d="m6 3 15 3.500-7 2.500 6 3.500-14 1Z" {...solid} />
    </>
  ),
  // Tiger stripes, on everything Tipu owned.
  "mysore-kingdom": (
    <>
      <path d="M2 4c6-4 11 4 20 0-6 6-12 0-20 0Z" {...solid} />
      <path d="M22 12c-6-4-11 4-20 0 6 6 12 0 20 0Z" {...solid} />
      <path d="M2 20c6-4 11 4 20 0-6 6-12 0-20 0Z" {...solid} />
    </>
  ),
  // The vine that Gandhara's carvers ran along every step and doorway.
  "kushan-empire": (
    <>
      <path d="M12 0c8 4 8 8 0 12s-8 8 0 12" />
      <path d="M12 12c-3-5-7-4-9-2 2 3 6 4 9 2ZM12 12c3 5 7 4 9 2-2-3-6-4-9-2Z" {...solid} />
      <circle cx="6" cy="3.500" r="1.500" {...solid} />
      <circle cx="9.200" cy="4" r="1.500" {...solid} />
      <circle cx="7.600" cy="6.500" r="1.500" {...solid} />
      <circle cx="18" cy="19" r="1.500" {...solid} />
      <circle cx="14.800" cy="18.500" r="1.500" {...solid} />
      <circle cx="16.400" cy="21.500" r="1.500" {...solid} />
    </>
  ),
  // The crossing circles painted on Harappan jars.
  "indus-valley": (
    <>
      <circle cx="0" cy="12" r="12" />
      <circle cx="24" cy="12" r="12" />
      <circle cx="12" cy="0" r="12" />
      <circle cx="12" cy="24" r="12" />
      <circle cx="12" cy="12" r="1.800" {...solid} />
    </>
  ),
  // Marks struck on the first silver: a sun, a six-armed wheel, hills.
  "mahajanapadas": (
    <>
      <circle cx="6.500" cy="6" r="2.300" {...solid} />
      <path d="M6.500 1v1.300M6.500 9.700V11M1.500 6h1.300M10.200 6h1.300M3 2.500l.9.9M9.100 8.600l.9.9M3 9.500l.9-.9M9.100 3.400l.9-.9" strokeWidth="1.2" />
      <path d="M17.500 7.500v9M13.600 9.700l7.800 4.600M13.600 14.300l7.800-4.600" />
      <circle cx="17.500" cy="12" r="1.800" {...solid} />
      <path d="M2 22c0-5 5-5 5 0 0-5 5-5 5 0ZM4.500 18c0-4 5-4 5 0" />
    </>
  ),
  // Timber beam-ends, copied in stone along the eaves at Aihole.
  "chalukya-empire": (
    <>
      <path d="M2 1h20M2 23h20" />
      <path d="M5 5h6v6H5ZM13 13h6v6h-6Z" {...solid} />
      <path d="M13 5h6v6h-6ZM5 13h6v6H5Z" />
    </>
  ),
  // Lotus petals from the borders of a painted palm leaf.
  "pala-empire": (
    <>
      <path d="M12 1c5 4 5 8 0 11-5-3-5-7 0-11Z" {...solid} />
      <path d="M12 12C6 12 3 9 2.500 4 7 5 10 7 12 12ZM12 12c6 0 9-3 9.500-8C17 5 14 7 12 12Z" />
      <path d="M12 12v12M12 19c-3 0-5-1-6-4M12 19c3 0 5-1 6-4" />
    </>
  ),
  // The five-petalled booti of a Sanganer printing block.
  "amber-jaipur": (
    <>
      {[0, 72, 144, 216, 288].map((a) => (
        <path key={a} d="M12 9.500c-3-3-2.500-6 0-7.500 2.500 1.500 3 4.500 0 7.500Z" transform={`rotate(${a} 12 9.500)`} {...solid} />
      ))}
      <path d="M12 16v8M12 21c-3 .5-5-.5-6-3 3-.5 5 .5 6 3ZM12 21c3 .5 5-.5 6-3-3-.5-5 .5-6 3Z" />
    </>
  ),
  // Phulkari stitches.
  "sikh-empire": (
    <>
      <path d="m12 1.500 4 4-4 4-4-4ZM12 14.500l4 4-4 4-4-4Z" {...solid} />
      <path d="m5.500 8 4 4-4 4-4-4ZM18.500 8l4 4-4 4-4-4Z" />
    </>
  ),
};

/** Things that stand on the ground keep standing along the top and foot; vines, fish and waves turn the corner. */
const STANDING = new Set(["chola-empire", "vijayanagara-empire", "kakatiya-dynasty", "rashtrakuta-empire", "maratha-empire"]);

/** `length` px of border, `w` px wide, running down from the origin in whole repeats. `across` for a band that will be laid on its side. */
function Band({ empireId, w, length, across = false }: { empireId: string; w: number; length: number; across?: boolean }) {
  const id = useId();
  const each = length / Math.max(1, Math.round(length / w));
  return (
    <>
      <pattern id={id} width={w} height={each} patternUnits="userSpaceOnUse" viewBox="0 0 24 24" preserveAspectRatio="xMidYMid meet">
        <g fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" transform={across && STANDING.has(empireId) ? "rotate(90 12 12)" : undefined}>
          {MOTIFS[empireId] ?? <circle cx="12" cy="12" r="4" {...solid} />}
        </g>
      </pattern>
      <rect width={w} height={length} fill={`url(#${id})`} />
      <path d={`M-3 0V${length}M${w + 3} 0V${length}`} stroke="currentColor" strokeWidth="1" />
    </>
  );
}

const EDGE = 12;

/**
 * The printed border of one book page: a band down the outer side, the
 * empire's emblem in the corners, and a band along the top that fades before
 * the spine. It stays inside the margin, so no word ever sits on it.
 */
export function PageOrnament({
  empireId,
  color,
  onDark,
  side,
  margin,
  width,
  height,
}: {
  empireId: string;
  color?: string;
  onDark: boolean;
  side: "left" | "right";
  margin: number;
  width: number;
  height: number;
}) {
  const id = useId();
  const w = Math.round(Math.min(22, Math.max(12, margin * 0.34)));
  const corner = w + 12;
  const run = width * 0.62;
  return (
    <svg
      aria-hidden
      width={width}
      height={height}
      className={cn("pointer-events-none absolute top-0", onDark ? "opacity-60" : "opacity-70")}
      style={{ left: side === "left" ? 0 : width, color: onDark ? lightOf(color) : inkOf(color), transform: side === "right" ? "scaleX(-1)" : undefined }}
    >
      <linearGradient id={id}>
        <stop offset="0.35" stopColor="#fff" />
        <stop offset="1" stopColor="#000" />
      </linearGradient>
      <mask id={`${id}-m`} maskUnits="userSpaceOnUse" x="0" y="0" width={EDGE + corner + run} height={height}>
        <rect width={EDGE + corner + run} height={height} fill={`url(#${id})`} />
      </mask>
      <g transform={`translate(${EDGE + 6} ${EDGE + corner + 4})`}>
        <Band empireId={empireId} w={w} length={height - 2 * (EDGE + corner + 4)} />
      </g>
      <g mask={`url(#${id}-m)`}>
        <g transform={`translate(${EDGE + corner + 4} ${EDGE + 6 + w}) rotate(-90)`}>
          <Band empireId={empireId} w={w} length={run} across />
        </g>
      </g>
      {[EDGE, height - EDGE - corner].map((y) => (
        <g key={y}>
          <rect x={EDGE} y={y} width={corner} height={corner} rx="3" fill="none" stroke="currentColor" />
          <svg x={EDGE + 4} y={y + 4} width={corner - 8} height={corner - 8} viewBox="0 0 32 32">
            <EmpireEmblem id={empireId} />
          </svg>
        </g>
      ))}
    </svg>
  );
}

/** The same border all the way round, for the boards of the book. */
export function BoardOrnament({ empireId, width, height }: { empireId: string; width: number; height: number }) {
  const [w, inset] = [26, 22];
  const corner = w + 16;
  const [across, down] = [width - 2 * (inset + corner + 4), height - 2 * (inset + corner + 4)];
  if (across <= 0 || down <= 0) return null;
  return (
    <svg aria-hidden width={width} height={height} className="absolute inset-0">
      {[inset + 8, width - inset - 8 - w].map((x) => (
        <g key={x} transform={`translate(${x} ${inset + corner + 4})`}>
          <Band empireId={empireId} w={w} length={down} />
        </g>
      ))}
      {[inset + 8 + w, height - inset - 8].map((y) => (
        <g key={y} transform={`translate(${inset + corner + 4} ${y}) rotate(-90)`}>
          <Band empireId={empireId} w={w} length={across} across />
        </g>
      ))}
      {[inset, width - inset - corner].flatMap((x) =>
        [inset, height - inset - corner].map((y) => (
          <g key={`${x} ${y}`}>
            <rect x={x} y={y} width={corner} height={corner} rx="4" fill="none" stroke="currentColor" strokeWidth="1.5" />
            <svg x={x + 6} y={y + 6} width={corner - 12} height={corner - 12} viewBox="0 0 32 32">
              <EmpireEmblem id={empireId} />
            </svg>
          </g>
        )),
      )}
    </svg>
  );
}

/** Five repeats set in a line: the printer's mark under a page of text. */
export function OrnamentRule({ empireId, color, onDark }: { empireId: string; color?: string; onDark: boolean }) {
  return (
    <svg aria-hidden width="150" height="30" className="mx-auto mt-10 block" style={{ color: onDark ? lightOf(color) : inkOf(color) }}>
      <g transform="translate(0 28) rotate(-90)">
        <Band empireId={empireId} w={26} length={150} across />
      </g>
    </svg>
  );
}
