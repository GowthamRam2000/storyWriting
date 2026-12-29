"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles } from "lucide-react";
import toast from "react-hot-toast";
import { Button } from "@/components/ui/button";
import { api, prefetchStory } from "@/lib/api";
import { useReaderStore } from "@/stores/readerStore";
import { useSay } from "@/stores/languageStore";

/** For a reader with nothing in mind: opens a story they have not started. */
export function SurpriseButton({ allowEmpire }: { allowEmpire: (empireId: string) => boolean }) {
  const say = useSay();
  const router = useRouter();
  const [choosing, setChoosing] = useState(false);

  const choose = async () => {
    setChoosing(true);
    try {
      const { items = [] } = await api.getStoryIndex();
      const shelf = items.filter((s) => allowEmpire(s.empireId));
      const { progress, finishedStories } = useReaderStore.getState();
      const fresh = shelf.filter((s) => !progress[s.id] && !finishedStories.includes(s.id));
      const pool = fresh.length ? fresh : shelf;
      const story = pool[Math.floor(Math.random() * pool.length)];
      if (!story) throw new Error(say("No stories to choose from"));
      prefetchStory(story.id);
      router.push(`/empires/${story.empireId}/story/${story.id}/`);
    } catch {
      toast.error(say("We could not pick a story. Try again in a moment."));
      setChoosing(false);
    }
  };

  return (
    <Button variant="outline" onClick={choose} disabled={choosing} aria-live="polite">
      <Sparkles aria-hidden />
      {choosing ? say("Choosing a story") : say("Surprise me")}
    </Button>
  );
}
