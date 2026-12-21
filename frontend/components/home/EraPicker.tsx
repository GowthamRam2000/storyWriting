import Image from "next/image";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";
import { cn } from "@/lib/utils";

/**
 * Chapter select: one tile per era, lit by the painting of its best-stocked
 * empire under an era-colour wash. Each opens the library filtered to that era.
 */
export function EraPicker({ empires }: { empires: LiveEmpire[] }) {
  return (
    <section aria-labelledby="era-heading" className="py-16 md:py-24 3xl:py-32">
      <div className="page-shell px-4 sm:px-6">
        <p className="hud-label text-turmeric">Chapter select</p>
        <h2 id="era-heading" className="mt-3 text-display-2 text-ink">
          Pick an era
        </h2>
        <p className="mt-3 max-w-[60ch] text-[1.0625rem] leading-relaxed text-ink-soft">
          The library is grouped by when each empire was founded. Choose a span of time to see its empires together.
        </p>

        <ul className="mt-10 grid gap-4 md:mt-12 lg:grid-cols-2 lg:gap-6 3xl:grid-cols-4 3xl:gap-8">
          {ERA_BANDS.map((band, i) => {
            const members = empires.filter((e) => eraBand(e.timePeriod) === band.id);
            const names = members.map((e) => e.name);
            const cover = [...members]
              .filter((e) => e.imageUrl)
              .sort((a, b) => b.liveStoryCount - a.liveStoryCount)[0]?.imageUrl;
            return (
              <li key={band.id}>
                <Link
                  href={`/empires/?era=${band.id}`}
                  className="group relative isolate flex min-h-[22rem] flex-col justify-end overflow-hidden rounded-[var(--radius-card)] bg-indigo-raised ring-1 ring-white/10 transition-shadow duration-300 ease-page hover:shadow-select focus-visible:shadow-select focus-visible:outline-none sm:aspect-[16/10] sm:min-h-0 3xl:aspect-[4/5]"
                >
                  <span className="absolute inset-0 -z-10" aria-hidden>
                    {cover ? (
                      <Image
                        src={cover}
                        alt=""
                        fill
                        sizes="(min-width: 1800px) 23vw, (min-width: 1024px) 46vw, 92vw"
                        className="object-cover object-[center_35%] transition-transform duration-700 ease-page group-hover:scale-[1.04] group-focus-visible:scale-[1.04]"
                      />
                    ) : null}
                    {/* The era's colour tints the painting at rest and eases off when chosen. */}
                    <span
                      className={cn(
                        "absolute inset-0 opacity-55 mix-blend-color transition-opacity duration-500 group-hover:opacity-20 group-focus-visible:opacity-20",
                        ERA_CLASSES[band.id].dot,
                      )}
                    />
                    <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.2)_0%,transparent_18%,rgba(6,6,8,0.82)_44%,rgba(6,6,8,0.94)_62%,rgba(6,6,8,0.98)_100%)] max-sm:bg-[linear-gradient(180deg,rgba(6,6,8,0.2)_0%,transparent_12%,rgba(6,6,8,0.86)_34%,rgba(6,6,8,0.97)_60%)]" />
                  </span>

                  <span className="relative block p-6 sm:p-7 3xl:p-8">
                    <span className="flex items-center justify-between gap-4">
                      <span className={cn("flex items-center gap-2 text-[0.95rem] font-semibold", ERA_CLASSES[band.id].text)}>
                        <span className={cn("size-2 rounded-full", ERA_CLASSES[band.id].dot)} aria-hidden />
                        {band.id === "ancient" ? "Before 300 CE" : band.span.replace(/\s*–\s*/, " to ")}
                      </span>
                      <span className="font-sans text-[0.95rem] font-semibold tabular-nums text-on-dark-soft" aria-hidden>
                        {String(i + 1).padStart(2, "0")} / {String(ERA_BANDS.length).padStart(2, "0")}
                      </span>
                    </span>
                    <h3 className="mt-2 font-display text-[2.25rem] font-bold leading-none tracking-[-0.02em] text-on-dark sm:text-[2.75rem] 3xl:text-[3.25rem]">
                      {band.label}
                    </h3>
                    <span className="mt-3 line-clamp-3 max-w-[52ch] sm:line-clamp-2 text-[0.95rem] leading-relaxed text-on-dark/85 3xl:line-clamp-3 3xl:text-[1.0625rem]">
                      {names.length ? names.join(", ") : "No empires yet"}
                    </span>
                    <span className="mt-4 inline-flex min-h-11 items-center gap-2 rounded-full border border-white/20 bg-indigo-night/50 px-4 text-[0.95rem] font-semibold text-on-dark backdrop-blur-sm transition-colors group-hover:border-turmeric group-hover:bg-turmeric group-hover:text-on-gold group-focus-visible:border-turmeric group-focus-visible:bg-turmeric group-focus-visible:text-on-gold">
                      {names.length} {names.length === 1 ? "empire" : "empires"}
                      <ArrowRight className="size-4 transition-transform duration-200 group-hover:translate-x-0.5" aria-hidden />
                    </span>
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
