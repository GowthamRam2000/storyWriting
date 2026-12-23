import type { MetadataRoute } from "next";
import { SITE_LINE } from "@/lib/site";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Tales of Indian Empires",
    // As much as fits under an icon on a phone.
    short_name: "Indian Empires",
    description: SITE_LINE,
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
