"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import type { Story } from "@/types";
import { api } from "@/lib/api";
import { byEra, eraBand, type EraBand } from "@/lib/empires";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { FeaturedStory } from "./FeaturedStory";

type Pick = { empire: LiveEmpire; band: EraBand | null; story: Story };

// Below lg the shelf is a snap rail (a storefront row); from lg the lead story
// takes two-thirds and the other two stack beside it at the same height.
const SHELF =
  "scrollbar-none -mx-4 flex snap-x snap-mandatory scroll-px-4 gap-4 overflow-x-auto px-4 pb-4 pt-1 sm:-mx-6 sm:scroll-px-6 sm:px-6 lg:mx-0 lg:grid lg:grid-cols-[2fr_1fr] lg:grid-rows-2 lg:gap-6 lg:overflow-visible lg:px-0 lg:pb-0 3xl:gap-8";
const TILE = "w-[86%] shrink-0 snap-start min-h-[21rem] sm:aspect-[16/10] sm:min-h-[15rem] sm:w-[70%] md:w-[58%] lg:w-auto";
const LEAD = "lg:row-span-2";
const SIDE = "lg:aspect-auto";

const FEATURED_CACHE_KEY = "featured-stories-v1";

function readFeaturedCache(): Pick[] | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(FEATURED_CACHE_KEY);
    const parsed = raw ? (JSON.parse(raw) as Pick[]) : null;
    return Array.isArray(parsed) && parsed.length > 0 ? parsed : null;
  } catch {
    return null;
  }
}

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

  useEffect(() => {
    const cached = readFeaturedCache();
    // localStorage is only readable after hydration; a lazy initial state would mismatch the server render.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (cached) setPicks(cached);
  }, []);

  // useLiveEmpires emits a cached snapshot and then fresh data; fetch once,
  // from the first set of live empires we see.
  useEffect(() => {
    if (startedRef.current || !candidateKey) return;
    startedRef.current = true;
    const chosen = pickEmpires(empires);

    Promise.allSettled(
      chosen.map(async (empire) => {
        const data = await api.getStories(empire.id, { limit: 1, summary: true });
        const story = (data.items || data.stories || [])[0];
        if (!story) throw new Error("no stories");
        return { empire, band: eraBand(empire.timePeriod), story } satisfies Pick;
      }),
    ).then((results) => {
      const ok = results.flatMap((r) => (r.status === "fulfilled" ? [r.value] : []));
      if (ok.length) {
        setPicks(ok);
        try {
          window.localStorage.setItem(FEATURED_CACHE_KEY, JSON.stringify(ok));
        } catch {
          /* ignore storage quota errors */
        }
      } else if (!readFeaturedCache()) {
        setFailed(true);
      }
    });
  }, [candidateKey, empires]);

  if (failed) return null;

  const [first, ...rest] = picks ?? [];

  return (
    <section aria-labelledby="featured-heading" className="relative overflow-hidden py-16 md:py-24 3xl:py-32">
      {/* Gold light bleeding up from the stage floor, so the section reads as part of it. */}
      <div
        className="pointer-events-none absolute -top-40 left-1/2 h-80 w-[70%] -translate-x-1/2 rounded-full bg-turmeric/10 blur-[120px]"
        aria-hidden
      />
      <div className="page-shell relative px-4 sm:px-6">
        <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-5">
          <div>
            <p className="hud-label text-turmeric">Three eras, three openings</p>
            <h2 id="featured-heading" className="mt-3 text-display-2 text-ink">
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

        <div className="mt-10 md:mt-12">
          {!picks ? (
            <div className={SHELF} aria-busy="true">
              <span className="sr-only" role="status">
                Finding stories to start with
              </span>
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className={cn("shimmer rounded-[var(--radius-card)] bg-paper", TILE, i === 0 ? LEAD : SIDE)}
                  aria-hidden
                />
              ))}
            </div>
          ) : (
            <div className={SHELF}>
              {first ? (
                <FeaturedStory
                  story={first.story}
                  empireName={first.empire.name}
                  empireId={first.empire.id}
                  band={first.band}
                  large
                  sizes="(min-width: 1024px) 62vw, (min-width: 640px) 70vw, 86vw"
                  className={cn(TILE, LEAD)}
                />
              ) : null}
              {rest.map((p) => (
                <FeaturedStory
                  key={p.empire.id}
                  story={p.story}
                  empireName={p.empire.name}
                  empireId={p.empire.id}
                  band={p.band}
                  sizes="(min-width: 1024px) 31vw, (min-width: 640px) 70vw, 86vw"
                  className={cn(TILE, SIDE)}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
