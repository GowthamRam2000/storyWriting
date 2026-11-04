import Image from "next/image";
import Link from "next/link";
import { BookOpen } from "lucide-react";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";

/**
 * The library's signature tile: the empire's painting in a temple-niche arch,
 * the name set in Eczar beneath it. Arches are reserved for empires — stories
 * use the rectangular StoryCard.
 */
export function EmpireCard({
  empire,
  priority = false,
  sizes = "(min-width: 2400px) 16vw, (min-width: 1800px) 19vw, (min-width: 1280px) 23vw, (min-width: 1024px) 31vw, (min-width: 640px) 46vw, 92vw",
}: {
  empire: LiveEmpire;
  priority?: boolean;
  sizes?: string;
}) {
  const soon = empire.status === "soon";
  const count = empire.liveStoryCount;
  const band = eraBand(empire.timePeriod);

  return (
    <Link
      href={`/empires/${empire.id}/`}
      className="group block rounded-[var(--radius-card)] focus-visible:outline-offset-4"
    >
      <div className="arch relative aspect-[4/5] overflow-hidden bg-indigo">
        {empire.imageUrl ? (
          <Image
            src={empire.imageUrl}
            alt=""
            fill
            sizes={sizes}
            priority={priority}
            className={cn(
              "object-cover transition-transform duration-700 ease-[var(--ease-page)] group-hover:scale-[1.045]",
              soon && "opacity-45 saturate-[0.35]",
            )}
          />
        ) : null}
        <div className="absolute inset-0 bg-gradient-to-t from-indigo-night/85 via-indigo-night/10 to-transparent" />
        <p className="absolute bottom-4 left-5 right-5 text-[0.95rem] font-semibold text-on-dark">
          {empire.timePeriod}
        </p>
      </div>

      <div className="px-1 pt-4">
        <h3 className="font-display text-[1.6rem] font-bold leading-[1.05] tracking-[-0.015em] text-ink decoration-turmeric decoration-[3px] underline-offset-[5px] group-hover:underline">
          {empire.name}
        </h3>
        <p className="mt-1.5 text-[0.95rem] text-ink-soft">{empire.region}</p>
        <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2 text-sm font-semibold">
          {band ? (
            <span className={cn("rounded-full px-2.5 py-1", ERA_CLASSES[band].soft)}>
              {ERA_BANDS.find((b) => b.id === band)?.label}
            </span>
          ) : null}
          {soon ? (
            <span className="text-ink-soft">Stories on the way</span>
          ) : (
            <span className="inline-flex items-center gap-1.5 text-ink">
              <BookOpen className="size-4 text-ink-soft" aria-hidden />
              {count} {count === 1 ? "story" : "stories"}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}
