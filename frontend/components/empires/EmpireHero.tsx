import Image from "next/image";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import type { Empire } from "@/types";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ERA_BANDS, ERA_CLASSES, eraBand } from "@/lib/empires";

/**
 * Full-bleed painting with the empire's name set over an indigo-night scrim.
 * The empire's own colour tints the lower-left corner so each page feels like
 * its own world; text never sits on that colour, only on the scrim.
 */
export function EmpireHero({ empire }: { empire: Empire }) {
  const band = eraBand(empire.timePeriod);
  const bandLabel = ERA_BANDS.find((b) => b.id === band)?.label;

  return (
    <section className="on-dark relative isolate flex min-h-[440px] items-end overflow-hidden bg-indigo-night sm:min-h-[520px] lg:min-h-[max(560px,min(78vh,760px))] [@media(max-height:500px)]:min-h-[280px]">
      {empire.imageUrl ? (
        <Image src={empire.imageUrl} alt="" fill priority sizes="100vw" className="-z-10 object-cover" />
      ) : null}
      {empire.color ? (
        <div
          className="absolute inset-0 -z-10 mix-blend-multiply"
          style={{ background: `linear-gradient(to top right, ${empire.color}cc 0%, ${empire.color}55 35%, transparent 65%)` }}
          aria-hidden
        />
      ) : null}
      <div
        className="absolute inset-0 -z-10 bg-gradient-to-t from-indigo-night/95 via-indigo-night/45 via-40% to-indigo-night/0"
        aria-hidden
      />
      <div
        className="absolute inset-y-0 left-0 -z-10 w-full bg-gradient-to-r from-indigo-night/60 to-transparent lg:w-2/3"
        aria-hidden
      />

      <div className="page-shell px-4 pb-10 pt-24 sm:px-6 md:pb-14 lg:pb-20 [@media(max-height:500px)]:pb-6 [@media(max-height:500px)]:pt-10">
        <div className="mb-5 md:mb-8 [@media(max-height:500px)]:mb-3">
          <Link href="/empires/" className={cn(
              buttonVariants({ variant: "outline-dark", size: "sm" }),
              // Sits on a painting: a translucent indigo backing keeps the border and label legible on bright art.
              "border-white/45 bg-indigo-night/45 backdrop-blur-sm hover:bg-indigo-night/65 max-sm:h-11",
            )}>
            <ArrowLeft aria-hidden />
            All empires
          </Link>
        </div>
        {band ? (
          <p className={cn("mb-4 w-fit rounded-full px-3 py-1 text-sm font-semibold md:mb-5", ERA_CLASSES[band].fill)}>
            {bandLabel}
          </p>
        ) : null}
        <h1 className="text-display-1 max-w-[16ch] text-on-dark">{empire.name}</h1>
        <div className="mt-5 flex flex-wrap gap-x-6 gap-y-1 text-[1.0625rem] font-semibold text-on-dark-soft md:mt-6 md:text-xl">
          {empire.timePeriod ? <p>{empire.timePeriod}</p> : null}
          <p>{empire.region}</p>
        </div>
        {empire.description ? (
          <p className="mt-4 max-w-[52ch] text-[1.0625rem] leading-relaxed text-on-dark md:text-xl [@media(max-height:500px)]:hidden">
            {empire.description}
          </p>
        ) : null}
      </div>
    </section>
  );
}
