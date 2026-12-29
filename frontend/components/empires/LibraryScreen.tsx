"use client";

import { Suspense, useCallback, useMemo, useState } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useLiveEmpires, type LiveEmpire } from "@/hooks/useLiveEmpires";
import { EmpireCard } from "@/components/empires/EmpireCard";
import { EraFilter } from "@/components/empires/EraFilter";
import { LibrarySearch } from "@/components/empires/LibrarySearch";
import { SurpriseButton } from "@/components/empires/SurpriseButton";
import { StoryResults, useStorySearch } from "@/components/empires/StoryResults";
import { Button } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, byEra, eraBand, type EraBand } from "@/lib/empires";
import { useSay, type Say } from "@/stores/languageStore";

const GRID =
  "grid grid-cols-2 gap-x-3 gap-y-8 sm:grid-cols-3 sm:gap-x-5 lg:grid-cols-4 xl:grid-cols-6 3xl:gap-x-7 4xl:grid-cols-7";

// On a phone each era is one shelf, pushed sideways, so all of time is a short scroll.
const SHELF = cn(
  GRID,
  "phone:scrollbar-none phone:-mx-4 phone:flex phone:snap-x phone:scroll-px-4 phone:gap-3 phone:overflow-x-auto phone:px-4 phone:pb-1 phone:*:w-[42vw] phone:*:shrink-0 phone:*:snap-start",
);

const ERA_IDS = ERA_BANDS.map((b) => b.id);

function parseEraParam(raw: string | null): EraBand | null {
  return raw && (ERA_IDS as string[]).includes(raw) ? (raw as EraBand) : null;
}

function matchesQuery(empire: LiveEmpire, q: string, say: Say) {
  return [empire.name, empire.region, empire.description, empire.timePeriod]
    .flatMap((field) => [field, say(field ?? "")])
    .filter(Boolean)
    .some((field) => String(field).toLowerCase().includes(q));
}

// useSearchParams needs a Suspense boundary in a client page (Next 16), or the
// whole route bails out of static rendering.
export function LibraryScreen() {
  const say = useSay();
  return (
    <Suspense
      fallback={
        <main className="flex-1 bg-limewash pt-16">
          <LeafLoader label={say("Opening the library…")} className="py-32" />
        </main>
      }
    >
      <Library />
    </Suspense>
  );
}

function Library() {
  const say = useSay();
  const { empires } = useLiveEmpires();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const era = parseEraParam(searchParams.get("era"));
  const [query, setQuery] = useState("");
  const q = query.trim().toLowerCase();

  const inEra = useCallback(
    (empireId: string) => !era || eraBand(empires.find((e) => e.id === empireId)?.timePeriod) === era,
    [empires, era],
  );
  const stories = useStorySearch(query, inEra);

  const setEra = (next: EraBand | null) => {
    const params = new URLSearchParams(searchParams.toString());
    if (next) params.set("era", next);
    else params.delete("era");
    const qs = params.toString();
    router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
  };

  const totals = useMemo(
    () => ({
      empires: empires.length,
      stories: empires.reduce((sum, e) => sum + e.liveStoryCount, 0),
    }),
    [empires],
  );

  const results = useMemo(() => {
    const ordered = byEra(empires);
    return ordered.filter((e) => (!era || eraBand(e.timePeriod) === era) && (!q || matchesQuery(e, q, say)));
  }, [empires, era, q, say]);

  const groups = useMemo(
    () =>
      ERA_BANDS.map((band) => ({
        band,
        items: results.filter((e) => eraBand(e.timePeriod) === band.id),
      })).filter((g) => g.items.length > 0),
    [results],
  );
  // Anything whose period label fails to parse still has to be reachable.
  const ungrouped = results.filter((e) => !eraBand(e.timePeriod));

  const eraLabel = era ? ERA_BANDS.find((b) => b.id === era)?.label.toLowerCase() : null;

  return (
    <main className="flex-1 bg-limewash">
      <div className="page-shell px-4 pb-20 pt-10 phone:pb-10 phone:pt-6 sm:px-6 md:pb-28 md:pt-16">
        <header className="grid gap-6 phone:gap-4 lg:grid-cols-[1fr_minmax(0,34rem)] lg:items-end lg:gap-12 3xl:grid-cols-[1fr_minmax(0,44rem)]">
          <div>
            <h1 className="text-display-1 text-ink">{say("The library")}</h1>
            <p className="mt-3 max-w-[48ch] text-[1.0625rem] leading-relaxed text-ink-soft md:text-xl">
              {totals.stories > 0
                ? say("{0} stories behind {1} doors.", totals.stories.toLocaleString("en-IN"), totals.empires)
                : say("{0} empires, one door each.", totals.empires)}
            </p>
          </div>
          <LibrarySearch
            value={query}
            onChange={setQuery}
            label={say("Search stories and empires")}
            placeholder={say("Search stories and empires")}
            className="w-full"
          />
        </header>
        <div className="mt-8 phone:mt-4 flex flex-wrap items-center justify-between gap-4">
          {/* The shelves are the eras on a phone, unless a link asked for one of them. */}
          <div className={cn(!era && "phone:hidden")}>
            <EraFilter value={era} onChange={setEra} />
          </div>
          <SurpriseButton allowEmpire={inEra} />
        </div>

        {q && results.length === 0 && stories.state === "loading" ? (
          <LeafLoader label={say("Looking along the shelves")} className="py-24" />
        ) : results.length === 0 && stories.matches.length === 0 ? (
          <div className="py-24">
            <h2 className="text-display-3 text-ink">
              {q ? <>{say("Nothing matches “{0}”", query.trim())}</> : say("No empires in this era yet")}
            </h2>
            <p className="mt-3 max-w-[60ch] text-[1.0625rem] text-ink-soft">
              {q && era
                ? say("Nothing in the {0} era matches that search. Try another word or look across every era.", eraLabel)
                : say("Try a different word, such as part of a title, a region or a dynasty.")}
              {stories.state === "failed" ? " The list of stories did not load, so only empires were searched." : null}
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              {stories.state === "failed" ? (
                <Button variant="outline" onClick={stories.retry}>
                  {say("Search stories again")}
                </Button>
              ) : null}
              {q ? (
                <Button variant="primary" onClick={() => setQuery("")}>
                  {say("Clear search")}
                </Button>
              ) : null}
              {era ? (
                <Button variant="outline" onClick={() => setEra(null)}>
                  {say("Show every era")}
                </Button>
              ) : null}
            </div>
          </div>
        ) : q ? (
          <div className="flex flex-col gap-14 pt-10">
            {results.length > 0 ? (
              <section aria-labelledby="results-heading">
                <h2 id="results-heading" className="mb-8 font-sans text-[1.0625rem] font-semibold text-ink">
                  {results.length} {results.length === 1 ? say("empire matches") : say("empires match")} &ldquo;{query.trim()}&rdquo;
                  {eraLabel ? ` ${say("in the {0} era", eraLabel)}` : ""}
                </h2>
                <div className={GRID}>
                  {results.map((empire, i) => (
                    <EmpireCard key={empire.id} empire={empire} priority={i < 4} />
                  ))}
                </div>
              </section>
            ) : null}
            {stories.matches.length > 0 ? (
              // Before the empires: a title typed in full is nearly always a story.
              <section aria-labelledby="stories-heading" className="order-first">
                <h2 id="stories-heading" className="mb-5 font-sans text-[1.0625rem] font-semibold text-ink">
                  {stories.matches.length} {stories.matches.length === 1 ? say("story matches") : say("stories match")} &ldquo;{query.trim()}&rdquo;
                  {eraLabel ? ` ${say("in the {0} era", eraLabel)}` : ""}
                </h2>
                <StoryResults key={q} stories={stories.matches} />
              </section>
            ) : null}
            {stories.state === "failed" ? (
              <p className="text-[1.0625rem] text-ink-soft">
                {say("The list of stories did not load, so only empires were searched.")}{" "}
                <Button variant="link" onClick={stories.retry}>
                  {say("Try again")}
                </Button>
              </p>
            ) : null}
          </div>
        ) : (
          <div className="flex flex-col gap-14 pt-10 phone:gap-9 phone:pt-7 md:gap-20 md:pt-12">
            {groups.map(({ band, items }, gi) => (
              <section key={band.id} aria-labelledby={`era-${band.id}`}>
                <div className="mb-6 phone:mb-3 flex items-end gap-4 md:mb-8">
                  <div className="flex min-w-0 flex-wrap items-baseline gap-x-4 gap-y-1">
                    <h2 id={`era-${band.id}`} className={`text-display-3 ${ERA_CLASSES[band.id].text}`}>
                      {say(band.label)}
                    </h2>
                    <p className="hud-label text-ink-soft">{say(band.span)}</p>
                  </div>
                  <span
                    className={cn("mb-2.5 hidden h-px flex-1 opacity-60 sm:block", ERA_CLASSES[band.id].dot)}
                    aria-hidden
                  />
                </div>
                <div className={SHELF}>
                  {items.map((empire, i) => (
                    <EmpireCard key={empire.id} empire={empire} priority={gi === 0 && i < 4} />
                  ))}
                </div>
              </section>
            ))}
            {ungrouped.length > 0 ? (
              <section aria-labelledby="era-other">
                <h2 id="era-other" className="mb-8 text-display-3 text-ink">
                  {say("Other empires")}
                </h2>
                <div className={SHELF}>
                  {ungrouped.map((empire) => (
                    <EmpireCard key={empire.id} empire={empire} />
                  ))}
                </div>
              </section>
            ) : null}
          </div>
        )}
      </div>
    </main>
  );
}
