import Link from "next/link";
import { Play } from "lucide-react";
import type { Story } from "@/types";
import { buttonVariants } from "@/components/ui/button";
import { StoryArt } from "@/components/home/FeaturedStory";
import { cn } from "@/lib/utils";
import { storyCover } from "@/lib/stories";

/**
 * The story the reader left part-way through, as a console "Continue" tile:
 * its art, how far along they are, and one clear way back in.
 */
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
      className="overflow-hidden rounded-[var(--radius-card)] border border-line bg-paper shadow-lift"
    >
      <div className="relative aspect-[16/10] overflow-hidden bg-indigo-raised" aria-hidden>
        <StoryArt src={cover} title={story.title} sizes="(min-width: 1800px) 480px, (min-width: 1024px) 416px, 92vw" />
        <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.3)_0%,transparent_30%,rgba(6,6,8,0.8)_62%,rgba(6,6,8,0.96)_88%,#1A191F_100%)]" />
      </div>

      <div className="relative -mt-24 px-5 pb-5 sm:px-6 sm:pb-6">
        <h2 id="continue-heading" className="hud-label relative text-turmeric">
          Continue reading
        </h2>
        <p className="relative mt-2 line-clamp-2 font-display text-[1.4rem] font-semibold leading-[1.15] tracking-[-0.01em] text-on-dark">
          {story.title}
        </p>
        <div className="relative mt-5 flex justify-between text-sm font-semibold text-ink">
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
        <Link href={href} className={cn(buttonVariants({ variant: "primary" }), "mt-5 w-full")}>
          <Play className="size-4 fill-current" aria-hidden />
          Continue from page {current}
        </Link>
      </div>
    </section>
  );
}
