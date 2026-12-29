"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { Button } from "@/components/ui/button";
import { api, prefetchStory } from "@/lib/api";
import { empires } from "@/lib/empires";
import { emblemInk } from "@/lib/geo";
import type { StoryIndexEntry } from "@/types";
import { useLanguageStore, useSay, useTitled } from "@/stores/languageStore";

const FIRST_FEW = 12;
const EMPIRE_BY_ID = new Map(empires.map((e) => [e.id, e]));

/** Lower case, without accents or punctuation, so "khonas" finds "Khona's". */
export function plain(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036f'’]/g, "").toLowerCase().replace(/[^a-z0-9\u0b80-\u0bff]+/g, " ").trim();
}

/** Titles that begin with the words come first, then titles, then the line under them, then the subject. */
function rank(story: StoryIndexEntry, q: string): number {
  const title = plain(story.title);
  if (title.startsWith(q)) return 0;
  if (` ${title}`.includes(` ${q}`)) return 1;
  if (title.includes(q)) return 2;
  if (` ${plain(story.subtitle ?? "")}`.includes(` ${q}`)) return 3;
  return story.genreTags?.some((tag) => plain(tag) === q) ? 4 : -1;
}

export type StorySearch = { matches: StoryIndexEntry[]; state: "idle" | "loading" | "ready" | "failed"; retry: () => void };

/** Searches every story by name. The list is fetched the first time somebody types. */
export function useStorySearch(query: string, allowEmpire: (empireId: string) => boolean): StorySearch {
  const [index, setIndex] = useState<StoryIndexEntry[] | null>(null);
  const [failed, setFailed] = useState(false);
  const titles = useLanguageStore((s) => s.titles);
  const q = plain(query);
  // One letter matches nearly everything, so it finds nothing useful.
  const asking = q.length > 1;

  useEffect(() => {
    if (!asking || index || failed) return;
    let cancelled = false;
    api
      .getStoryIndex()
      .then((data) => !cancelled && setIndex(data.items ?? []))
      .catch(() => !cancelled && setFailed(true));
    return () => {
      cancelled = true;
    };
  }, [asking, index, failed]);

  const matches = useMemo(() => {
    if (!asking || !index) return [];
    return index
      .filter((s) => allowEmpire(s.empireId))
      .map((story) => {
        // Found by either name: somebody reading in Tamil may know the English one.
        const at = [story, { ...story, ...titles[story.id] }].map((s) => rank(s, q)).filter((n) => n >= 0);
        return { story, at: at.length ? Math.min(...at) : -1 };
      })
      .filter((m) => m.at >= 0)
      .sort((a, b) => a.at - b.at)
      .map((m) => m.story);
  }, [asking, index, q, allowEmpire, titles]);

  return {
    matches,
    state: !asking ? "idle" : failed ? "failed" : index ? "ready" : "loading",
    retry: () => setFailed(false),
  };
}

/** Stories found by name: one line each, since the reader already has one in mind. */
export function StoryResults({ stories }: { stories: StoryIndexEntry[] }) {
  const say = useSay();
  const [all, setAll] = useState(false);
  const shown = (all ? stories : stories.slice(0, FIRST_FEW)).map(useTitled());
  return (
    <>
      <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {shown.map((story) => {
          const empire = EMPIRE_BY_ID.get(story.empireId);
          return (
            <li key={story.id}>
              <Link
                href={`/empires/${story.empireId}/story/${story.id}/`}
                onMouseEnter={() => prefetchStory(story.id)}
                onFocus={() => prefetchStory(story.id)}
                prefetch={false}
                style={{ "--dye": emblemInk(empire?.color) } as React.CSSProperties}
                className="group flex h-full items-start gap-4 rounded-[var(--radius-card)] border border-line bg-paper p-4 transition-[border-color,translate] duration-200 ease-page hover:border-[var(--dye)] motion-safe:hover:-translate-y-0.5"
              >
                <EmpireEmblem id={story.empireId} className="mt-0.5 size-8 shrink-0 text-[var(--dye)]" />
                <span className="min-w-0">
                  <span className="block font-display text-[1.2rem] font-semibold leading-tight tracking-[-0.01em] text-ink">{story.title}</span>
                  {story.subtitle ? <span className="mt-1 block text-[0.95rem] leading-snug text-ink-soft">{story.subtitle}</span> : null}
                  <span className="mt-1.5 block text-[0.95rem] font-medium text-[var(--dye)]">{say(empire?.name ?? "")}</span>
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
      {shown.length < stories.length ? (
        <Button variant="outline" className="mt-6" onClick={() => setAll(true)}>
          {say("Show all {0} stories", stories.length)}
        </Button>
      ) : null}
    </>
  );
}
