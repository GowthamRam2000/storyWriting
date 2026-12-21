import type { ReactNode } from "react";
import Image from "next/image";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import Link from "next/link";
import { ArrowLeft, MapPin } from "lucide-react";
import type { Empire } from "@/types";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";

/**
 * The empire's title screen: its painting full-bleed under the navbar, the
 * name as a title lockup at the lower left, and one primary action. Same
 * layering as the home `EmpireStage` (art → scrims → colour glow → content).
 * The page decides the action, so this stays presentational.
 */
export function EmpireHero({
  empire,
  actions,
  footnote,
}: {
  empire: Empire;
  /** The primary (and optional secondary) action, already resolved for auth and progress. */
  actions?: ReactNode;
  /** A short line under the actions, e.g. the signed-out note for under-18 readers. */
  footnote?: ReactNode;
}) {
  const band = eraBand(empire.timePeriod);
  const bandLabel = band ? ERA_BANDS.find((b) => b.id === band)?.label : null;

  return (
    <section
      aria-labelledby="empire-title"
      className="on-dark film-grain relative -mt-16 flex min-h-[max(36rem,min(86svh,72rem))] flex-col justify-end overflow-hidden bg-indigo-night text-on-dark 3xl:min-h-[max(44rem,min(84svh,80rem))] [@media(max-height:520px)]:min-h-svh"
    >
      <div className="absolute inset-0" aria-hidden>
        {empire.imageUrl ? (
          <Image
            src={empire.imageUrl}
            alt=""
            fill
            priority
            sizes="100vw"
            className="object-cover object-[center_35%] motion-safe:animate-[ken-burns_26s_ease-out_forwards]"
          />
        ) : null}
        {empire.imageUrl ? <KeyArtCanvas images={[empire.imageUrl]} index={0} tint={empire.color} /> : null}
        {/* The empire's colour as light under the scrims, so text never sits on the tint itself. */}
        <div
          className="absolute -bottom-[30%] -left-[10%] size-[70%] rounded-full opacity-50 blur-[120px]"
          style={{ backgroundColor: empire.color || "#F2B441" }}
        />
        {/* Scrims: a reading side on the left (a floor on phones), a floor into the page, a vignette. */}
        <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.94)_0%,rgba(6,6,8,0.82)_40%,rgba(6,6,8,0.4)_62%,rgba(6,6,8,0.1)_80%,rgba(6,6,8,0.3)_100%)] max-lg:bg-[linear-gradient(180deg,rgba(6,6,8,0.45)_0%,rgba(6,6,8,0.05)_14%,rgba(6,6,8,0.7)_36%,rgba(6,6,8,0.92)_58%,rgba(6,6,8,0.98)_100%)]" />
        <div className="absolute inset-x-0 bottom-0 h-[42%] bg-[linear-gradient(180deg,transparent,rgba(12,11,14,0.85)_62%,#0C0B0E)]" />
        <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_62%_38%,transparent_55%,rgba(0,0,0,0.55))]" />
      </div>

      {/* On narrow screens the lockup's height varies, so its scrim rides on the content itself (≥0.8 from the back link down). */}
      <div className="page-shell relative z-10 px-4 pb-12 pt-24 max-lg:bg-[linear-gradient(180deg,transparent,rgba(6,6,8,0.82)_4.75rem)] sm:px-6 md:pb-16 md:pt-28 3xl:pb-24 [@media(max-height:520px)]:pb-8 [@media(max-height:520px)]:pt-20">
        <Link
          href="/empires/"
          className={cn(
            buttonVariants({ variant: "outline-dark", size: "md" }),
            "bg-indigo-night/45 px-4 backdrop-blur-sm hover:bg-indigo-night/65",
          )}
        >
          <ArrowLeft aria-hidden />
          All empires
        </Link>

        <div className="mt-8 max-w-[64rem] motion-safe:animate-[title-rise_700ms_var(--ease-page)_both] md:mt-12 [@media(max-height:520px)]:mt-5">
          <p className="hud-label flex flex-wrap items-center gap-x-4 gap-y-2">
            {band && bandLabel ? (
              <span className="flex items-center gap-2 text-on-dark">
                <span className={cn("size-2 rounded-full", ERA_CLASSES[band].dot)} aria-hidden />
                {bandLabel} age
              </span>
            ) : null}
            {empire.timePeriod ? <span className="tabular-nums text-turmeric">{empire.timePeriod}</span> : null}
          </p>

          <h1 id="empire-title" className="text-title mt-4 text-balance text-on-dark">
            {empire.name}
          </h1>

          {empire.description ? (
            <p className="mt-5 max-w-[52ch] text-[1.125rem] leading-relaxed text-on-dark/90 max-sm:line-clamp-3 sm:text-[1.25rem] 3xl:text-[1.4rem] [@media(max-height:520px)]:hidden">
              {empire.description}
            </p>
          ) : null}
          <p className="mt-3 flex items-center gap-2 text-[0.95rem] text-on-dark-soft">
            <MapPin className="size-4 shrink-0" aria-hidden />
            {empire.region}
          </p>

          {actions ? (
            <div className="mt-7 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap min-[420px]:items-center">
              {actions}
            </div>
          ) : null}
          {footnote ? <div className="mt-4 max-w-[52ch] text-[0.95rem] leading-relaxed text-on-dark-soft">{footnote}</div> : null}
        </div>
      </div>
    </section>
  );
}
