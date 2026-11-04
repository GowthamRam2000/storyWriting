import Link from "next/link";
import { ArrowRight } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";
import { cn } from "@/lib/utils";

/** Four blocks in the era colours, each opening the library filtered to that era. */
export function EraPicker({ empires }: { empires: LiveEmpire[] }) {
  return (
    <section aria-labelledby="era-heading" className="pb-16 md:pb-24">
      <div className="page-shell px-4 sm:px-6">
        <h2 id="era-heading" className="text-display-2 text-ink">
          Pick an era
        </h2>
        <p className="mt-3 max-w-[60ch] text-[1.0625rem] leading-relaxed text-ink-soft">
          The library is grouped by when each empire was founded. Choose a span of time to see its empires together.
        </p>

        <ul className="mt-10 grid gap-4 sm:grid-cols-2 sm:gap-5 xl:grid-cols-4 3xl:gap-6">
          {ERA_BANDS.map((band) => {
            const names = empires.filter((e) => eraBand(e.timePeriod) === band.id).map((e) => e.name);
            return (
              <li key={band.id}>
                <Link
                  href={`/empires/?era=${band.id}`}
                  className={cn(
                    "group flex h-full min-h-[15rem] flex-col rounded-[var(--radius-card)] p-6 transition-shadow duration-200 hover:shadow-lift sm:p-7 xl:min-h-[22rem] 3xl:min-h-[26rem] 3xl:p-9",
                    ERA_CLASSES[band.id].fill,
                  )}
                >
                  <h3 className="font-display text-[2rem] font-bold leading-none tracking-[-0.02em] decoration-white/80 decoration-[3px] underline-offset-[6px] group-hover:underline sm:text-[2.4rem] 3xl:text-[3rem]">
                    {band.label}
                  </h3>
                  <p className="mt-2 text-[1.0625rem] font-semibold text-white">
                    {band.id === "ancient" ? "Before 300 CE" : band.span.replace(/\s*–\s*/, " to ")}
                  </p>
                  <p className="mt-6 text-[0.95rem] leading-relaxed text-white 3xl:text-[1.0625rem]">
                    {names.length ? names.join(", ") : "No empires yet"}
                  </p>
                  <span className="mt-auto inline-flex items-center gap-2 pt-6 text-[0.95rem] font-semibold">
                    {names.length} {names.length === 1 ? "empire" : "empires"}
                    <ArrowRight className="size-4 transition-transform duration-200 group-hover:translate-x-1" aria-hidden />
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
