/**
 * The brand glyph: a palm-leaf manuscript seen edge-on — three leaves, two cord
 * holes, the cord trailing. Drawn to stay legible at 24px.
 */
export function BrandMark({ className, title }: { className?: string; title?: string }) {
  return (
    <svg
      viewBox="0 0 40 40"
      className={className}
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
    >
      {title ? <title>{title}</title> : null}
      <rect width="40" height="40" rx="11" fill="#F0A81C" />
      <rect x="6" y="11" width="28" height="5.5" rx="2.75" fill="#1C2557" opacity="0.38" transform="rotate(-9 20 14)" />
      <rect x="6" y="16.5" width="28" height="5.5" rx="2.75" fill="#1C2557" opacity="0.62" transform="rotate(-3 20 19)" />
      <rect x="6" y="22" width="28" height="5.5" rx="2.75" fill="#1C2557" />
      <circle cx="12.5" cy="24.75" r="1.25" fill="#F0A81C" />
      <circle cx="27.5" cy="24.75" r="1.25" fill="#F0A81C" />
      <path d="M12.5 26c0 3.2 1.4 5.4 4 6.6" stroke="#1C2557" strokeWidth="1.6" strokeLinecap="round" fill="none" />
    </svg>
  );
}
