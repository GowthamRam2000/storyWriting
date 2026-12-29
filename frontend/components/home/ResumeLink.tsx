"use client";

import { useSyncExternalStore } from "react";
import Link from "next/link";
import { BookGlyph } from "@/components/icons/Glyphs";
import { buttonVariants } from "@/components/ui/button";
import { empires } from "@/lib/empires";
import { useReaderStore } from "@/stores/readerStore";
import { cn } from "@/lib/utils";
import { useSay, useTitled } from "@/stores/languageStore";

/** Straight back into the story the reader left open, if there is one. */
export function ResumeLink() {
  const say = useSay();
  const titled = useTitled();
  const hydrated = useSyncExternalStore(
    (onChange) => useReaderStore.persist.onFinishHydration(onChange),
    () => useReaderStore.persist.hasHydrated(),
    () => false,
  );
  const last = useReaderStore((s) => s.lastRead);
  const progress = useReaderStore((s) => (s.lastRead ? s.progress[s.lastRead.storyId] : undefined));
  const finished = useReaderStore((s) => (s.lastRead ? s.finishedStories.includes(s.lastRead.storyId) : false));
  if (!hydrated || !last || finished || !empires.some((e) => e.id === last.empireId)) return null;
  const page = Math.max(1, progress?.page ?? 1);
  return (
    <Link
      href={`/empires/${last.empireId}/story/${last.storyId}/?page=${page}`}
      className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "max-w-full bg-indigo-night/60")}
    >
      <BookGlyph className="size-6 shrink-0" />
      <span className="truncate">{say("Continue “{0}”", titled({ id: last.storyId, title: last.title }).title)}</span>
    </Link>
  );
}
