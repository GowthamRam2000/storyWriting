"use client";

import { Suspense, useMemo, useState } from "react";
import Image from "next/image";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useLiveEmpires, type LiveEmpire } from "@/hooks/useLiveEmpires";
import { EmpireCard } from "@/components/empires/EmpireCard";
import { EraFilter } from "@/components/empires/EraFilter";
import { LibrarySearch } from "@/components/empires/LibrarySearch";
import { Button } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, byEra, eraBand, type EraBand } from "@/lib/empires";

const GRID =
  "grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-5 lg:grid-cols-3 3xl:grid-cols-4 3xl:gap-6 4xl:grid-cols-5";

const ERA_IDS = ERA_BANDS.map((b) => b.id);

function parseEraParam(raw: string | null): EraBand | null {
  return raw && (ERA_IDS as string[]).includes(raw) ? (raw as EraBand) : null;
}

function matchesQuery(empire: LiveEmpire, q: string) {
  return [empire.name, empire.region, empire.description, empire.timePeriod]
    .filter(Boolean)
    .some((field) => String(field).toLowerCase().includes(q));
}

// useSearchParams needs a Suspense boundary in a client page (Next 16), or the
// whole route bails out of static rendering.
export default function EmpiresPage() {
  return (
    <Suspense
      fallback={
        <main className="flex-1 bg-limewash pt-16">
          <LeafLoader label="Opening the library…" className="py-32" />
        </main>
      }
    >
      <Library />
    </Suspense>
  );
}

function Library() {
  const { empires } = useLiveEmpires();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const era = parseEraParam(searchParams.get("era"));
  const [query, setQuery] = useState("");
  const q = query.trim().toLowerCase();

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

  // The best-stocked empire lends the header its painting.
  const keyArt = useMemo(
    () => [...empires].filter((e) => e.imageUrl).sort((a, b) => b.liveStoryCount - a.liveStoryCount)[0],
    [empires],
  );

  const results = useMemo(() => {
    const ordered = byEra(empires);
    return ordered.filter((e) => (!era || eraBand(e.timePeriod) === era) && (!q || matchesQuery(e, q)));
  }, [empires, era, q]);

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
      <header className="on-dark relative -mt-16 overflow-hidden text-on-dark">
        {/* Masked (grain included) so the art dissolves into the page instead of ending on a hard edge. */}
        <div className="absolute inset-0 [mask-image:linear-gradient(180deg,#000_55%,transparent)]" aria-hidden>
          <div className="film-grain size-full bg-indigo-night">
            {keyArt?.imageUrl ? (
              <Image
                key={keyArt.id}
                src={keyArt.imageUrl}
                alt=""
                fill
                priority
                sizes="100vw"
                className="object-cover object-[center_35%]"
              />
            ) : null}
            <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.94)_0%,rgba(6,6,8,0.7)_42%,rgba(6,6,8,0.25)_75%,rgba(6,6,8,0.45)_100%)] max-md:bg-[linear-gradient(180deg,rgba(6,6,8,0.55)_0%,rgba(6,6,8,0.8)_45%,rgba(6,6,8,0.95)_100%)]" />
            <div className="absolute inset-x-0 bottom-0 h-2/3 bg-[linear-gradient(180deg,transparent,rgba(12,11,14,0.85)_70%,#0C0B0E)]" />
            <div
              className="absolute -bottom-1/2 -left-[10%] size-[60%] rounded-full opacity-30 blur-[120px]"
              style={{ backgroundColor: keyArt?.color || "#F2B441" }}
            />
          </div>
        </div>
        <div className="page-shell relative z-10 px-4 pb-10 pt-28 sm:px-6 md:pb-14 md:pt-36 3xl:pt-44 [@media(max-height:520px)]:pt-24">
          <p className="hud-label text-turmeric">World select</p>
          <h1 className="mt-4 text-display-1 text-on-dark motion-safe:animate-[title-rise_700ms_var(--ease-page)_both]">
            The library
          </h1>
          <p className="mt-5 max-w-[56ch] text-[1.0625rem] leading-relaxed text-on-dark/90 md:text-xl">
            {totals.empires} empires across more than 2,000 years of Indian history
            {totals.stories > 0 ? `, with ${totals.stories.toLocaleString("en-IN")} stories ready to read.` : "."}
          </p>
        </div>
      </header>

      <div className="page-shell px-4 pb-20 sm:px-6 md:pb-28">
        <div className="flex flex-col gap-4 border-b border-line pb-8 lg:flex-row lg:items-center lg:justify-between lg:gap-8">
          <EraFilter value={era} onChange={setEra} />
          <LibrarySearch
            value={query}
            onChange={setQuery}
            label="Search empires"
            placeholder="Search empires or regions"
            className="w-full lg:max-w-md 3xl:max-w-lg"
          />
        </div>

        {results.length === 0 ? (
          <div className="py-24">
            <h2 className="text-display-3 text-ink">
              {q ? <>No empires match &ldquo;{query.trim()}&rdquo;</> : "No empires in this era yet"}
            </h2>
            <p className="mt-3 max-w-[60ch] text-[1.0625rem] text-ink-soft">
              {q && era
                ? `Nothing in the ${eraLabel} era matches that search. Try another word or look across every era.`
                : "Try a different word, such as a region or a ruler's dynasty."}
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              {q ? (
                <Button variant="primary" onClick={() => setQuery("")}>
                  Clear search
                </Button>
              ) : null}
              {era ? (
                <Button variant="outline" onClick={() => setEra(null)}>
                  Show every era
                </Button>
              ) : null}
            </div>
          </div>
        ) : q ? (
          <section aria-labelledby="results-heading" className="pt-10">
            <h2 id="results-heading" className="mb-8 font-sans text-[1.0625rem] font-semibold text-ink">
              {results.length} {results.length === 1 ? "empire matches" : "empires match"} &ldquo;{query.trim()}&rdquo;
              {eraLabel ? ` in the ${eraLabel} era` : ""}
            </h2>
            <div className={GRID}>
              {results.map((empire, i) => (
                <EmpireCard key={empire.id} empire={empire} priority={i < 4} />
              ))}
            </div>
          </section>
        ) : (
          <div className="flex flex-col gap-14 pt-10 md:gap-20 md:pt-14">
            {groups.map(({ band, items }, gi) => (
              <section key={band.id} aria-labelledby={`era-${band.id}`}>
                <div className="mb-6 flex items-end gap-4 md:mb-8">
                  <div className="flex shrink-0 flex-wrap items-baseline gap-x-4 gap-y-1">
                    <h2 id={`era-${band.id}`} className={`text-display-3 ${ERA_CLASSES[band.id].text}`}>
                      {band.label}
                    </h2>
                    <p className="hud-label text-ink-soft">
                      {band.span} <span className="text-ink-faint">·</span> {items.length}{" "}
                      {items.length === 1 ? "empire" : "empires"}
                    </p>
                  </div>
                  <span
                    className={cn("mb-2.5 hidden h-px flex-1 opacity-60 sm:block", ERA_CLASSES[band.id].dot)}
                    aria-hidden
                  />
                </div>
                <div className={GRID}>
                  {items.map((empire, i) => (
                    <EmpireCard key={empire.id} empire={empire} priority={gi === 0 && i < 4} />
                  ))}
                </div>
              </section>
            ))}
            {ungrouped.length > 0 ? (
              <section aria-labelledby="era-other">
                <h2 id="era-other" className="mb-8 text-display-3 text-ink">
                  Other empires
                </h2>
                <div className={GRID}>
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
