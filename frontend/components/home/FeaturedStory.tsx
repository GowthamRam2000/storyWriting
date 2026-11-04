import Link from "next/link";
import { Clock } from "lucide-react";
import type { Story } from "@/types";
import { ERA_BANDS, ERA_CLASSES, type EraBand } from "@/lib/empires";
import { pageTotal, storyCover } from "@/lib/stories";
import { cn } from "@/lib/utils";

/**
 * A story given room on the home page: its first illustration large, title in
 * Eczar, the empire and era it belongs to. Links to the empire's shelf, since
 * signed-out readers can't open the reader directly.
 */
export function FeaturedStory({
  story,
  empireName,
  empireId,
  band,
  large = false,
}: {
  story: Story;
  empireName: string;
  empireId: string;
  band: EraBand | null;
  large?: boolean;
}) {
  const cover = storyCover(story);
  const pages = pageTotal(story);
  const era = band ? ERA_BANDS.find((b) => b.id === band) : null;

  return (
    <Link
      href={`/empires/${empireId}/`}
      className={cn(
        "group flex h-full flex-col overflow-hidden rounded-[var(--radius-card)] border border-line bg-paper transition-[box-shadow,border-color] duration-200 hover:border-ink-faint/50 hover:shadow-lift",
        !large && "md:flex-row xl:flex-col 3xl:flex-row",
      )}
    >
      <div
        className={cn(
          "relative overflow-hidden bg-palm-soft",
          large ? "aspect-[4/3] xl:aspect-auto xl:min-h-[26rem] xl:flex-1" : "aspect-[4/3] md:aspect-auto md:w-[44%] md:shrink-0 xl:aspect-[16/10] xl:w-full 3xl:aspect-auto 3xl:w-[46%]",
        )}
      >
        {cover ? (
          // eslint-disable-next-line @next/next/no-img-element -- page art is served by the backend image proxy, not a static asset
          <img
            src={cover}
            alt=""
            loading="lazy"
            className="absolute inset-0 size-full object-cover transition-transform duration-700 group-hover:scale-[1.04]"
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = "none";
            }}
          />
        ) : (
          <span className="absolute inset-0 flex items-center justify-center font-display text-7xl font-bold text-palm" aria-hidden>
            {story.title?.[0]?.toUpperCase()}
          </span>
        )}
      </div>

      <div className={cn("flex min-w-0 flex-1 flex-col p-5 sm:p-6", large && "xl:flex-none xl:p-8")}>
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm font-semibold">
          {era && band ? <span className={cn("rounded-full px-2.5 py-1", ERA_CLASSES[band].soft)}>{era.label}</span> : null}
          <span className="text-ink-soft">{empireName}</span>
        </div>
        <h3
          className={cn(
            "mt-3 font-display font-bold leading-[1.08] tracking-[-0.015em] text-ink decoration-turmeric decoration-[3px] underline-offset-[6px] group-hover:underline",
            large ? "text-[1.6rem] sm:text-[2rem] 3xl:text-[2.5rem]" : "text-[1.5rem] sm:text-[1.7rem]",
          )}
        >
          {story.title}
        </h3>
        {story.summary ? (
          <p className={cn("mt-3 line-clamp-3 max-w-[64ch] leading-relaxed text-ink-soft", large ? "text-[1.0625rem]" : "text-[0.95rem] sm:text-[1.0625rem]")}>
            {story.summary}
          </p>
        ) : null}
        <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1.5 pt-5 text-sm text-ink-soft">
          {story.estimatedReadTimeMin ? (
            <span className="inline-flex items-center gap-1.5">
              <Clock className="size-4" aria-hidden />
              {story.estimatedReadTimeMin} min read
            </span>
          ) : null}
          {pages ? <span>{pages} illustrated pages</span> : null}
        </div>
      </div>
    </Link>
  );
}
