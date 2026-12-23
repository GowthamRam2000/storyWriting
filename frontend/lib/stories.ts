import type { Story } from "@/types";

export type StoryStatus = "unread" | "reading" | "finished";

export function pageTotal(story: Story): number {
  return story.pageCount || story.pages?.length || 0;
}

/**
 * Best available cover art. The list API rarely fills coverImageUrl or
 * imageUrls, but illustrated pages carry their own imageUrl, so fall back to
 * the first illustrated page rather than showing a placeholder.
 */
export function storyCover(story: Story): string | null {
  return (
    story.coverImageUrl ||
    story.imageUrls?.[0] ||
    story.pages?.find((p) => p.imageUrl)?.imageUrl ||
    null
  );
}

const PAGE_ART = /\/images\/(?:stories\/)?([\w-]+)\/([\w-]+)\/(?:pages\/|page-)(\d+)\.jpg(?:\?|$)/;

/**
 * Where scripts/make-covers.mjs puts the small copies of a cover, without the
 * width and extension. Null for art that script does not handle.
 */
export function coverFile(src: string): string | null {
  const match = src.match(PAGE_ART);
  return match ? `/images/covers/${match[1]}/${match[2]}-${match[3]}` : null;
}

/** What stands in front in a story page's picture, made by scripts/make-depth.mjs --api. */
export function sceneFile(src: string): string | null {
  const match = src.match(PAGE_ART);
  return match ? `/images/scenes/${match[1]}/${match[2]}-${match[3]}.webp` : null;
}

// Mirrors images.remotePatterns in next.config.ts. next/image throws on any
// other host, so those are served as-is instead of crashing the page.
const OPTIMISED_IMAGE_HOSTS = new Set([
  "lh3.googleusercontent.com",
  "firebasestorage.googleapis.com",
  "storage.googleapis.com",
]);
// The backend's own host, read from the same variables next.config.ts uses.
try {
  const backend = new URL(process.env.NEXT_PUBLIC_BACKEND_URL ?? "");
  if (backend.protocol === "https:") OPTIMISED_IMAGE_HOSTS.add(backend.hostname);
} catch {
  // No backend URL configured: only the fixed hosts above are resized.
}
for (const host of (process.env.NEXT_PUBLIC_IMAGE_HOSTS ?? "").split(",")) {
  if (host.trim()) OPTIMISED_IMAGE_HOSTS.add(host.trim());
}

/** True when next/image can resize this source (local file or an allowed host). */
export function canOptimiseImage(src: string): boolean {
  if (src.startsWith("/")) return true;
  try {
    const url = new URL(src);
    return url.protocol === "https:" && OPTIMISED_IMAGE_HOSTS.has(url.hostname);
  } catch {
    return false;
  }
}
