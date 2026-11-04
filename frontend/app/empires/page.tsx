"use client";

import { Suspense, useMemo, useState } from "react";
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
  "grid grid-cols-1 gap-x-6 gap-y-12 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 3xl:grid-cols-5 4xl:grid-cols-6 3xl:gap-x-8";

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
        <main className="flex-1 bg-limewash">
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
      <div className="page-shell px-4 pb-20 pt-12 sm:px-6 md:pb-28 md:pt-16">
        <header className="max-w-[60rem]">
          <h1 className="text-display-2 text-ink">The library</h1>
          <p className="mt-4 max-w-[60ch] text-lg leading-relaxed text-ink-soft md:text-xl">
            {totals.empires} empires across more than 2,000 years of Indian history
            {totals.stories > 0 ? `, with ${totals.stories.toLocaleString("en-IN")} stories ready to read.` : "."}
          </p>
        </header>

        <div className="mt-10 flex flex-col gap-4 border-b border-line pb-8 lg:flex-row lg:items-center lg:justify-between lg:gap-8">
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
                <Button variant="indigo" onClick={() => setQuery("")}>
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
          <div className="flex flex-col gap-16 pt-12 md:gap-20 md:pt-14">
            {groups.map(({ band, items }, gi) => (
              <section key={band.id} aria-labelledby={`era-${band.id}`}>
                <div className="mb-8 flex flex-col gap-3">
                  <span className={cn("block h-1.5 w-16 rounded-full", ERA_CLASSES[band.id].dot)} aria-hidden />
                  <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                    <h2 id={`era-${band.id}`} className={`text-display-3 ${ERA_CLASSES[band.id].text}`}>
                      {band.label}
                    </h2>
                    <p className="text-[0.95rem] text-ink-soft md:text-[1.0625rem]">{band.span}</p>
                    <p className="text-[0.95rem] text-ink-soft md:text-[1.0625rem]">
                      {items.length} {items.length === 1 ? "empire" : "empires"}
                    </p>
                  </div>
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
