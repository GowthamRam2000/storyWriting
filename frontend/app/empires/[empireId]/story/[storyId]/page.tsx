import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { preload } from "react-dom";
import { StoryScreen } from "@/components/reader/StoryScreen";
import { apiUrl } from "@/lib/backend-url";
import { empires } from "@/lib/empires";
import { pageMeta } from "@/lib/site";
import { fetchStoryIndex } from "@/lib/story-index";

type Props = { params: Promise<{ empireId: string; storyId: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { storyId } = await params;
  const story = (await fetchStoryIndex()).find((s) => s.id === storyId);
  if (!story) return { title: "A story", robots: { index: false } };
  const empire = empires.find((e) => e.id === story.empireId);
  return pageMeta({
    title: story.title,
    description: [story.subtitle && `${story.subtitle}.`, `A story from the ${empire?.name ?? "Indian empires"}.`].filter(Boolean).join(" "),
    path: `/empires/${story.empireId}/story/${story.id}/`,
    image: empire?.imageUrl,
  });
}

export default async function StoryPage({ params }: Props) {
  const { empireId, storyId } = await params;
  if (!empires.some((e) => e.id === empireId)) notFound();
  // Asked for with the page itself, not after its scripts have run.
  preload(apiUrl(`/stories/${encodeURIComponent(storyId)}`), { as: "fetch", crossOrigin: "anonymous" });
  return <StoryScreen />;
}
