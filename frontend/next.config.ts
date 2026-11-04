import path from "node:path";
import type { NextConfig } from "next";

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
    ],
    formats: ["image/avif", "image/webp"],
  },
  trailingSlash: true,
  async redirects() {
    return [];
  },
};

export default nextConfig;
