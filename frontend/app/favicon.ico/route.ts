const iconSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#FF9933"/>
  <path d="M18 43h28l3-21-10 8-7-14-7 14-10-8 3 21Z" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>
  <path d="M22 48h20" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
</svg>`;

export function GET() {
  return new Response(iconSvg, {
    headers: {
      "Content-Type": "image/svg+xml",
      "Cache-Control": "public, max-age=86400",
    },
  });
}
