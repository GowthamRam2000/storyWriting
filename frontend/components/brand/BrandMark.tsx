/**
 * The brand glyph: an open book under a lamp flame, inside a temple doorway.
 * The same lamp marks a story you have finished. Copies: app/icon.svg,
 * app/favicon.ico/route.ts, app/apple-icon.png and public/icons.
 */
export function BrandMark({ className, title }: { className?: string; title?: string }) {
  return (
    <svg
      viewBox="0 0 48 48"
      className={className}
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
    >
      {title ? <title>{title}</title> : null}
      <rect width="48" height="48" rx="12" fill="#FFB627"/>
      <path d="M24 4.500C13.500 9.800 7 17 7 26.500V41h34V26.500C41 17 34.500 9.800 24 4.500Z" fill="#161C4A"/>
      <path d="M24 9.500c4.900 5.300 7 8.700 7 12.300a7 7 0 0 1-14 0c0-3.600 2.100-7 7-12.300Z" fill="#FFB627"/>
      <path d="M24 17c2.300 2.700 3.300 4.300 3.300 6a3.300 3.300 0 0 1-6.600 0c0-1.700 1-3.300 3.300-6Z" fill="#FFF6E5"/>
      <path d="M24 33.700c-3.400-2.500-7.900-3.500-13.200-3v6.200c5.300-.4 9.800.6 13.200 3.100 3.400-2.500 7.900-3.500 13.200-3.100v-6.200c-5.300-.5-9.800.5-13.200 3Z" fill="#FFF6E5"/>
      <path d="M24 33.700V40" stroke="#161C4A" strokeWidth="1.4"/>
    </svg>
  );
}
