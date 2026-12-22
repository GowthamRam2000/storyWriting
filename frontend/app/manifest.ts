import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Indian Empires Story Book",
    short_name: "Indian Empires",
    description: "Illustrated historical fiction set across 2,000 years of India's empires, written for young readers.",
    start_url: "/",
    display: "standalone",
    background_color: "#0B0F2B",
    theme_color: "#0B0F2B",
    icons: [
      { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icons/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
