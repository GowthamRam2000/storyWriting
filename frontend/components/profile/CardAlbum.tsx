"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PaintedCard } from "@/components/stories/PaintedCard";
import { api, getCachedEmpireDetail } from "@/lib/api";
import { empires } from "@/lib/empires";
import { useReaderStore } from "@/stores/readerStore";
import type { Story } from "@/types";
import { useSay, useTitled } from "@/stores/languageStore";

/**
 * The cards won so far, on phones: one row for each empire with a finished
 * story, the coloured cards first and the ones still in ink after them.
 */
export function CardAlbum({ lamps }: { lamps: Record<string, number> }) {
  const say = useSay();
  const titled = useTitled();
  const finished = useReaderStore((s) => s.finishedStories);
  const begun = useMemo(() => empires.filter((e) => lamps[e.id]), [lamps]);
  const [shelves, setShelves] = useState<Record<string, Story[]>>({});

  useEffect(() => {
    let live = true;
    for (const { id } of begun) {
      void api
        .getEmpire(id, true)
        .then((detail) => live && setShelves((all) => ({ ...all, [id]: detail.stories ?? [] })))
        // The row is left out: the map above still counts its lamps.
        .catch(() => {});
    }
    return () => {
      live = false;
    };
  }, [begun]);

  if (!begun.length) return null;
  return (
    <section aria-labelledby="cards-title" className="pt-12">
      <h2 id="cards-title" className="text-display-3 text-ink">
        {say("Your cards")}
      </h2>
      {begun.map((empire) => {
        const stories = (shelves[empire.id] ?? getCachedEmpireDetail(empire.id)?.stories ?? []).map(titled);
        const won = stories.filter((s) => finished.includes(s.id));
        if (!won.length) return null;
        const ordered = [...won, ...stories.filter((s) => !finished.includes(s.id))];
        return (
          <div key={empire.id} className="mt-6">
            <Link href={`/empires/${empire.id}/`} className="flex min-h-11 items-center justify-between gap-3">
              <h3 className="font-display text-[1.25rem] font-semibold leading-tight text-ink">{say(empire.name)}</h3>
              <span className="flex shrink-0 items-center gap-1 text-[1rem] font-semibold tabular-nums text-ink-soft">
                {say("{0} of {1}", won.length, stories.length)}
                <ChevronRight className="size-5" aria-hidden />
              </span>
            </Link>
            <ul className="relative -mx-4 mt-2 flex snap-x scroll-px-4 gap-3 overflow-x-auto px-4 pb-2 scrollbar-none">
              {ordered.map((story) => (
                <li key={story.id} className="w-[8.75rem] shrink-0 snap-start">
                  <Link href={`/empires/${empire.id}/story/${story.id}/`} className="block rounded-[0.9rem] transition-[scale] active:scale-[0.97]">
                    <PaintedCard story={story} status={finished.includes(story.id) ? "finished" : "unread"} sizes="9rem" />
                    <span className="mt-2 block font-display text-[1.0625rem] font-semibold leading-tight text-ink">{story.title}</span>
                    <span className="sr-only">{say(finished.includes(story.id) ? ", finished" : ", not finished")}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </section>
  );
}
