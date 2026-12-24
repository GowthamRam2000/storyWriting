import path from "node:path";
import type { NextConfig } from "next";

// Story art is served by the backend. Its host comes from the environment so no
// deployment hostname lives in the repo; NEXT_PUBLIC_IMAGE_HOSTS (comma-separated)
// adds any alias the backend uses in image URLs. Keep in step with lib/stories.ts.
function httpsHost(url: string | undefined): string[] {
  try {
    const parsed = new URL(url ?? "");
    return parsed.protocol === "https:" ? [parsed.hostname] : [];
  } catch {
    return [];
  }
}
const backendImageHosts = [
  ...httpsHost(process.env.NEXT_PUBLIC_BACKEND_URL),
  ...(process.env.NEXT_PUBLIC_IMAGE_HOSTS ?? "").split(",").map((h) => h.trim()).filter(Boolean),
];

const nextConfig: NextConfig = {
  output: "standalone",
  // Stray lockfiles in parent dirs (e.g. ~/package-lock.json) make Turbopack infer
  // the wrong workspace root: slow compiles and broken RSC manifest / tailwind resolution.
  turbopack: { root: path.resolve(__dirname) },
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "lh3.googleusercontent.com" },
      { protocol: "https", hostname: "firebasestorage.googleapis.com" },
      { protocol: "https", hostname: "storage.googleapis.com" },
      ...backendImageHosts.map((hostname) => ({ protocol: "https" as const, hostname })),
    ],
    // No AVIF: encoding it on request takes many seconds on the one-CPU server.
    formats: ["image/webp"],
    minimumCacheTTL: 2592000,
  },
  trailingSlash: true,
  async headers() {
    return [
      {
        // Machine-readable "no text and data mining", which EU copyright law recognises.
        source: "/:path*",
        headers: [{ key: "tdm-reservation", value: "1" }],
      },
      {
        source: "/images/:path*",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=31536000, immutable",
          },
        ],
      },
      {
        // The capitals the map flies down to. A rebuilt one keeps its name too.
        source: "/models/:path*",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=604800, stale-while-revalidate=2592000",
          },
        ],
      },
      {
        // A repainted cover keeps its name, so browsers must ask again in time.
        source: "/images/covers/:path*",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=604800, stale-while-revalidate=2592000",
          },
        ],
      },
    ];
  },
  async redirects() {
    return [];
  },
};

export default nextConfig;
