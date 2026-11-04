"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import type { Story } from "@/types";
import { apiUrl } from "@/lib/backend-url";
import { byEra, eraBand, type EraBand } from "@/lib/empires";
import { buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { FeaturedStory } from "./FeaturedStory";

type Pick = { empire: LiveEmpire; band: EraBand | null; story: Story };
type StoriesResponse = { items?: Story[]; stories?: Story[] };

/** First live empire in each era, oldest era first, so the three span time. */
function pickEmpires(empires: LiveEmpire[]): LiveEmpire[] {
  const seen = new Set<EraBand>();
  const picks: LiveEmpire[] = [];
  for (const empire of byEra(empires.filter((e) => e.status === "live"))) {
    const band = eraBand(empire.timePeriod);
    if (!band || seen.has(band)) continue;
    seen.add(band);
    picks.push(empire);
  }
  return picks.slice(0, 3);
}

/**
 * "Start with a story": one opening story from three empires in different
 * eras. Hides itself if every fetch fails, rather than showing an error on the
 * front page.
 */
export function FeaturedStories({ empires }: { empires: LiveEmpire[] }) {
  const [picks, setPicks] = useState<Pick[] | null>(null);
  const [failed, setFailed] = useState(false);
  const startedRef = useRef(false);
  const candidates = pickEmpires(empires);
  const candidateKey = candidates.map((e) => e.id).join(",");

  // useLiveEmpires emits a cached snapshot and then fresh data; fetch once,
  // from the first set of live empires we see.
  useEffect(() => {
    if (startedRef.current || !candidateKey) return;
    startedRef.current = true;
    const chosen = pickEmpires(empires);

    Promise.allSettled(
      chosen.map(async (empire) => {
        const res = await fetch(apiUrl(`/empires/${empire.id}/stories?limit=1`));
        if (!res.ok) throw new Error(`stories ${res.status}`);
        const data = (await res.json()) as StoriesResponse;
        const story = (data.items || data.stories || [])[0];
        if (!story) throw new Error("no stories");
        return { empire, band: eraBand(empire.timePeriod), story } satisfies Pick;
      }),
    ).then((results) => {
      const ok = results.flatMap((r) => (r.status === "fulfilled" ? [r.value] : []));
      if (ok.length) setPicks(ok);
      else setFailed(true);
    });
  }, [candidateKey, empires]);

  if (failed) return null;

  const [first, ...rest] = picks ?? [];

  return (
    <section aria-labelledby="featured-heading" className="py-16 md:py-24">
      <div className="page-shell px-4 sm:px-6">
        <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
          <div>
            <h2 id="featured-heading" className="text-display-2 text-ink">
              Start with a story
            </h2>
            <p className="mt-3 max-w-[60ch] text-[1.0625rem] leading-relaxed text-ink-soft">
              Three openings from three different eras, each with its own illustrations. Pick one and read it in a sitting.
            </p>
          </div>
          <Link href="/empires/" className={buttonVariants({ variant: "outline", size: "md" })}>
            See every empire
          </Link>
        </div>

        <div className="mt-10 min-h-[34rem] xl:min-h-[38rem]">
          {!picks ? (
            <LeafLoader label="Finding stories to start with" className="h-full min-h-[inherit] justify-center" />
          ) : (
            <div className="grid gap-6 md:gap-8 xl:grid-cols-[1.35fr_1fr] 3xl:grid-cols-[1.25fr_1fr]">
              {first ? (
                <FeaturedStory story={first.story} empireName={first.empire.name} empireId={first.empire.id} band={first.band} large />
              ) : null}
              {rest.length ? (
                <div className="grid gap-6 md:gap-8">
                  {rest.map((p) => (
                    <FeaturedStory key={p.empire.id} story={p.story} empireName={p.empire.name} empireId={p.empire.id} band={p.band} />
                  ))}
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
