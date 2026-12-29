import type { ReactNode } from "react";
import Image from "next/image";
import { cn } from "@/lib/utils";

/**
 * Full-height title screen for system pages (404, errors): a dimmed painting
 * under scrims, a HUD line naming what happened, a plain headline, one
 * sentence saying what to do, and the actions at the lower left.
 */
export function StatusBand({
  title,
  children,
  actions,
  kicker,
  image = "/images/capitals/hoysala-empire.jpg",
  className,
}: {
  title: ReactNode;
  children: ReactNode;
  actions: ReactNode;
  /** Short HUD line above the headline, e.g. "Error 404". */
  kicker?: ReactNode;
  /** Painting behind the band; kept dim, never the focus. */
  image?: string;
  className?: string;
}) {
  return (
    <main
      className={cn(
        "over-art on-dark film-grain -mt-16 phone:mt-0 flex min-h-[max(34rem,100svh)] flex-col justify-end overflow-hidden bg-indigo-night text-on-dark",
        className,
      )}
    >
      <div className="absolute inset-0" aria-hidden>
        <Image
          src={image}
          alt=""
          fill
          priority
          sizes="100vw"
          className="object-cover object-[center_35%] opacity-70 grayscale-[35%] motion-safe:animate-[ken-burns_30s_ease-out_forwards]"
        />
        <div className="absolute inset-0 bg-[linear-gradient(90deg,rgb(var(--shade)/0.94)_0%,rgb(var(--shade)/0.78)_40%,rgb(var(--shade)/0.25)_75%,rgb(var(--shade)/0.4)_100%)] max-md:bg-[linear-gradient(180deg,rgb(var(--shade)/0.45)_0%,rgb(var(--shade)/0.8)_40%,rgb(var(--shade)/0.95)_100%)]" />
        <div className="absolute inset-x-0 bottom-0 h-1/2 bg-[linear-gradient(180deg,transparent,rgb(var(--shade)/0.9)_70%,var(--color-limewash))]" />
        <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_60%_40%,transparent_55%,rgb(var(--shade)/0.55))]" />
        <div className="absolute -bottom-[30%] -left-[10%] size-[60%] rounded-full bg-turmeric opacity-[0.12] blur-[120px]" />
      </div>

      <div className="page-shell relative z-10 px-4 pb-16 pt-28 sm:px-6 md:pb-24 md:pt-32 [@media(max-height:520px)]:pb-10">
        <div className="max-w-[52rem] motion-safe:animate-[title-rise_700ms_var(--ease-page)_both]">
          {kicker ? <p className="hud-label text-gold-ink">{kicker}</p> : null}
          <h1 className="text-display-1 mt-4 max-w-[16ch] text-balance text-on-dark [text-shadow:0_2px_30px_rgba(0,0,0,0.55)]">
            {title}
          </h1>
          <div className="mt-6 max-w-[52ch] text-lg leading-relaxed text-on-dark/90 md:text-xl">{children}</div>
          <div className="mt-9 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap">{actions}</div>
        </div>
      </div>
    </main>
  );
}
