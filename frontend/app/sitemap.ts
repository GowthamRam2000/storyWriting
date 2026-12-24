import type { MetadataRoute } from "next";
import { empires } from "@/lib/empires";
import { SITE_URL } from "@/lib/site";
import { fetchStoryIndex } from "@/lib/story-index";

export const revalidate = 3600;

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  if (!SITE_URL) return [];
  const paths = [
    "/",
    "/empires/",
    "/about/",
    "/time/",
    ...empires.map((e) => `/empires/${e.id}/`),
    ...(await fetchStoryIndex()).map((s) => `/empires/${s.empireId}/story/${s.id}/`),
  ];
  return paths.map((path) => ({ url: new URL(path, SITE_URL!).href }));
}
