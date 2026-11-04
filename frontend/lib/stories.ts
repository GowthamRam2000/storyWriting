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
