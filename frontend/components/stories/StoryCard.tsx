import Link from "next/link";
import { Check, Clock, Lock } from "lucide-react";
import type { Story } from "@/types";
import { pageTotal, storyCover, type StoryStatus } from "@/lib/stories";

/**
 * A story on an empire's shelf: its first illustration as a portrait cover,
 * title in Eczar, and where the reader is in it. Resting state is a 1px line;
 * only hover lifts it.
 */
export function StoryCard({
  story,
  href,
  status,
  page,
  total,
  locked = false,
  showStatus = true,
}: {
  story: Story;
  href: string;
  status: StoryStatus;
  /** Current page (1-based) when status is "reading". */
  page?: number;
  total?: number;
  /** Signed out: the card leads to sign-in instead of the reader. */
  locked?: boolean;
  /** False until client state hydrates, so SSR and first paint agree. */
  showStatus?: boolean;
}) {
  const cover = storyCover(story);
  const pages = total || pageTotal(story);
  const percent = pages > 0 && page ? Math.min(100, Math.round((page / pages) * 100)) : 0;

  return (
    <Link
      href={href}
      className="group grid grid-cols-[7.5rem_1fr] gap-4 rounded-[var(--radius-card)] border border-line bg-paper p-3 transition-[box-shadow,border-color] duration-200 hover:border-ink-faint/50 hover:shadow-lift sm:grid-cols-[9.5rem_1fr] sm:gap-5 sm:p-3.5"
    >
      <div className="relative aspect-[4/5] overflow-hidden rounded-[0.875rem] bg-palm-soft">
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
          <span className="absolute inset-0 flex items-center justify-center font-display text-6xl font-bold text-palm" aria-hidden>
            {story.title?.[0]?.toUpperCase()}
          </span>
        )}
      </div>

      <div className="flex min-w-0 flex-col py-1 pr-1.5">
        <h3 className="font-display text-[1.3rem] font-semibold leading-[1.15] tracking-[-0.01em] text-ink decoration-turmeric decoration-2 underline-offset-4 group-hover:underline sm:text-[1.45rem]">
          {story.title}
        </h3>
        {story.subtitle ? <p className="mt-1 line-clamp-1 text-[0.95rem] text-ink-soft">{story.subtitle}</p> : null}
        {story.summary ? (
          <p className="mt-2 line-clamp-2 text-[0.95rem] leading-relaxed text-ink-soft sm:line-clamp-3">{story.summary}</p>
        ) : null}

        <div className="mt-auto pt-3">
          {showStatus && status === "reading" ? (
            <div>
              <div className="flex justify-between text-sm font-semibold text-ink">
                <span>
                  Page {Math.max(1, page || 1)} of {pages}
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
          ) : (
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 text-sm text-ink-soft">
              {story.estimatedReadTimeMin ? (
                <span className="inline-flex items-center gap-1.5">
                  <Clock className="size-4" aria-hidden />
                  {story.estimatedReadTimeMin} min
                </span>
              ) : null}
              {pages ? <span>{pages} pages</span> : null}
              {showStatus && status === "finished" ? (
                <span className="inline-flex items-center gap-1 rounded-full bg-indigo px-2.5 py-0.5 font-semibold text-on-dark">
                  <Check className="size-3.5" aria-hidden />
                  Read
                </span>
              ) : null}
              {locked ? (
                <span className="inline-flex items-center gap-1.5 font-semibold text-ink">
                  <Lock className="size-3.5" aria-hidden />
                  Sign in to read
                </span>
              ) : null}
            </div>
          )}
        </div>
      </div>
    </Link>
  );
}
