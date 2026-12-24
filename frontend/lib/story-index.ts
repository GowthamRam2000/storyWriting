import type { StoryIndexEntry } from "@/types";
import { empires } from "@/lib/empires";
import { apiUrl } from "@/lib/backend-url";

/** The library is the list in lib/empires: stories the backend holds for anyone else stay off the site. */
export const onShelf = (stories: StoryIndexEntry[] = []) => stories.filter((s) => empires.some((e) => e.id === s.empireId));

/**
 * Every story's title, for the server: page names and the sitemap. Empty when
 * the backend cannot be reached, so a page is only ever less well named.
 */
export async function fetchStoryIndex(): Promise<StoryIndexEntry[]> {
  try {
    const res = await fetch(apiUrl("/story-index"), {
      next: { revalidate: 3600 },
      signal: AbortSignal.timeout(8000),
    });
    if (!res.ok) return [];
    return onShelf(((await res.json()) as { items?: StoryIndexEntry[] }).items);
  } catch {
    return [];
  }
}
