// Same glyph as app/icon.svg and components/brand/BrandMark.tsx: a palm-leaf
// manuscript seen edge-on. Served here for clients that request /favicon.ico.
const iconSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="#F0A81C"/><rect x="6" y="11" width="28" height="5.5" rx="2.75" fill="#1C2557" opacity=".38" transform="rotate(-9 20 14)"/><rect x="6" y="16.5" width="28" height="5.5" rx="2.75" fill="#1C2557" opacity=".62" transform="rotate(-3 20 19)"/><rect x="6" y="22" width="28" height="5.5" rx="2.75" fill="#1C2557"/><circle cx="12.5" cy="24.75" r="1.25" fill="#F0A81C"/><circle cx="27.5" cy="24.75" r="1.25" fill="#F0A81C"/><path d="M12.5 26c0 3.2 1.4 5.4 4 6.6" stroke="#1C2557" stroke-width="1.6" stroke-linecap="round" fill="none"/></svg>`;

export function GET() {
  return new Response(iconSvg, {
    headers: {
      "Content-Type": "image/svg+xml",
      "Cache-Control": "public, max-age=86400",
    },
  });
}
