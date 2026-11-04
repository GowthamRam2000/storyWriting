import Link from "next/link";
import type { Story } from "@/types";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { storyCover } from "@/lib/stories";

/** The story the reader left part-way through, with one clear way back in. */
export function ContinueReadingCard({
  story,
  href,
  page,
  total,
}: {
  story: Story;
  href: string;
  page: number;
  total: number;
}) {
  const cover = storyCover(story);
  const current = Math.max(1, page);
  const percent = total > 0 ? Math.min(100, Math.round((current / total) * 100)) : 0;

  return (
    <section
      aria-labelledby="continue-heading"
      className="rounded-[var(--radius-card)] border border-line bg-paper p-5 sm:p-6"
    >
      <h2 id="continue-heading" className="font-sans text-[0.95rem] font-semibold text-ink-soft">
        Continue reading
      </h2>
      <div className="mt-4 flex gap-4">
        <div className="relative aspect-[4/5] w-20 shrink-0 overflow-hidden rounded-[0.75rem] bg-palm-soft">
          {cover ? (
            // eslint-disable-next-line @next/next/no-img-element -- page art is served by the backend image proxy, not a static asset
            <img
              src={cover}
              alt=""
              loading="lazy"
              className="absolute inset-0 size-full object-cover"
              onError={(e) => {
                (e.target as HTMLImageElement).style.display = "none";
              }}
            />
          ) : null}
        </div>
        <div className="min-w-0 flex-1">
          <p className="font-display text-[1.3rem] font-semibold leading-[1.15] tracking-[-0.01em] text-ink">
            {story.title}
          </p>
          <div className="mt-2 flex justify-between text-sm font-semibold text-ink">
            <span>
              Page {current} of {total}
            </span>
            <span className="text-ink-soft">{percent}%</span>
          </div>
          <div
            className="mt-1.5 h-2 overflow-hidden rounded-full bg-limewash-deep"
            role="progressbar"
            aria-label={`${story.title}: ${percent}% read`}
            aria-valuenow={percent}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div className="h-full rounded-full bg-turmeric" style={{ width: `${percent}%` }} />
          </div>
        </div>
      </div>
      <Link href={href} className={cn(buttonVariants({ variant: "primary" }), "mt-5 w-full")}>
        Continue from page {current}
      </Link>
    </section>
  );
}
