/**
 * Interface glyphs drawn to match EmpireEmblem: 24px grid, 1.75 stroke, one
 * solid accent. For the ideas this product owns; everyday controls (close,
 * chevrons, search) stay with lucide.
 */
const base = {
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.75,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
  "aria-hidden": true,
};
type Props = { className?: string };

/** An oil lamp. Lit = a story you have finished; low = part-way; out = unread. */
export function LampGlyph({ className, state = "lit" }: Props & { state?: "lit" | "low" | "out" }) {
  return (
    <svg {...base} className={className}>
      <path d="M3 14.500h18c-.5 4-4 6-9 6s-8.500-2-9-6Z" fill={state === "lit" ? "currentColor" : "none"} />
      {state === "lit" ? (
        <path d="M12 12c-2.800-1.500-3.200-4.200 0-9 3.200 4.800 2.800 7.500 0 9Z" fill="#FFB627" stroke="none" />
      ) : state === "low" ? (
        <path d="M12 12c-1.600-.9-1.800-2.500 0-5 1.800 2.500 1.600 4.100 0 5Z" fill="#FFB627" stroke="none" />
      ) : (
        <path d="M12 12v-1.500" />
      )}
    </svg>
  );
}

/** Music under the story. */
export function SoundGlyph({ className, on = true }: Props & { on?: boolean }) {
  return (
    <svg {...base} className={className}>
      <path d="M9 17.500V6.200L19.500 4v11.300" />
      <path d="M9 10 19.500 7.800" />
      <ellipse cx="6.300" cy="17.700" rx="2.900" ry="2.400" fill={on ? "currentColor" : "none"} />
      <ellipse cx="16.800" cy="15.500" rx="2.900" ry="2.400" fill={on ? "currentColor" : "none"} />
      {on ? null : <path d="M3.500 3.500 20.500 21" />}
    </svg>
  );
}

/** Day: the sun as temple carvers cut it, a disc with petal rays. */
export function SunGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <circle cx="12" cy="12" r="4" fill="currentColor" />
      {Array.from({ length: 8 }, (_, i) => (
        <path key={i} d="M12 2.200c1 1.100 1 2.300 0 3.400-1-1.100-1-2.300 0-3.400Z" fill="currentColor" strokeWidth="1" transform={`rotate(${i * 45} 12 12)`} />
      ))}
    </svg>
  );
}

/** Night: a crescent and one star. */
export function MoonGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <path d="M19.800 14.800A8.300 8.300 0 1 1 10.300 3.700a6.800 6.800 0 0 0 9.500 11.100Z" fill="currentColor" fillOpacity=".3" />
      <path d="M17.200 3.200c.3 1.700.9 2.300 2.600 2.600-1.700.3-2.300.9-2.600 2.600-.3-1.700-.9-2.300-2.600-2.600 1.700-.3 2.300-.9 2.600-2.600Z" fill="currentColor" strokeWidth=".8" />
    </svg>
  );
}

/** How the words are set. */
export function TextGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <path d="M2.500 18.500 8 5l5.500 13.500M4.500 14h7" />
      <circle cx="18" cy="15.200" r="3.300" />
      <path d="M21.300 11.700v6.800" />
    </svg>
  );
}

/** Have the page read to you. */
export function ListenGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <path d="M4 15v-2.500a8 8 0 0 1 16 0V15" />
      <rect x="2.800" y="13.500" width="4.400" height="7" rx="2" fill="currentColor" />
      <rect x="16.800" y="13.500" width="4.400" height="7" rx="2" fill="currentColor" />
    </svg>
  );
}

/** A cloth marker laid between the leaves. */
export function RibbonGlyph({ className, filled = false }: Props & { filled?: boolean }) {
  return (
    <svg {...base} className={className}>
      <path d="M6.500 3.500h11v17L12 16.300 6.500 20.500Z" fill={filled ? "currentColor" : "none"} />
      <path d="M6.500 7.500h11" stroke={filled ? "var(--color-limewash)" : "currentColor"} />
    </svg>
  );
}

export function MapGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <path d="M8 3.500 6 8l2 4 2.500 6 1.500 3 2-4 1-5 4-3 2-1-3-1.500-4-.5-2-3Z" />
      <circle cx="11.500" cy="10.500" r="1.600" fill="currentColor" stroke="none" />
    </svg>
  );
}

export function BookGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <path d="M12 6.500C9.500 4.500 6 4 2.500 4.500v14c3.500-.5 7 0 9.500 2 2.500-2 6-2.500 9.500-2v-14c-3.500-.5-7 0-9.500 2Z" />
      <path d="M12 6.500v14" />
      <path d="M12 6.500v14c2.500-2 6-2.500 9.500-2v-14c-3.500-.5-7 0-9.500 2Z" fill="currentColor" fillOpacity=".3" stroke="none" />
    </svg>
  );
}

export function ScrollGlyph({ className }: Props) {
  return (
    <svg {...base} className={className}>
      <rect x="5" y="3" width="14" height="18" rx="2" />
      <path d="M8.500 8h7M8.500 12h7M8.500 16h4" />
    </svg>
  );
}
