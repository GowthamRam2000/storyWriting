"use client";

import type { ReactNode } from "react";
import Image from "next/image";
import Link from "next/link";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import { EmpirePlate } from "@/components/stories/EmpirePlate";
import { CompassGlyph } from "@/components/icons/Glyphs";
import { buttonVariants } from "@/components/ui/button";
import { WEATHER, emblemInk } from "@/lib/geo";
import type { Empire } from "@/types";
import { cn } from "@/lib/utils";
import { useSay, type Say } from "@/stores/languageStore";

/** When and where, in one line. */
export function empireFacts(empire: Empire, capital: string | undefined, say: Say) {
  return [say(empire.timePeriod), say(empire.region ?? ""), capital && say("ruled from {0}", capital)].filter(Boolean).join(", ");
}

/**
 * An empire's own screen: its painting is the room, its name is over the door,
 * and `children` (the stories) stand on the floor. The map sentence that
 * brought the reader here is not repeated; this adds what the map did not say.
 */
export function EmpireHero({ empire, capital, children }: { empire: Empire; capital?: string; children: ReactNode }) {
  const say = useSay();
  const facts = empireFacts(empire, capital, say);
  return (
    <section
      aria-labelledby="empire-title"
      className="on-dark relative -mt-16 flex min-h-svh flex-col overflow-hidden bg-indigo-night text-on-dark light:bg-[var(--floor)]"
    >
      <div className="page-shell relative z-10 flex items-start justify-between gap-6 px-4 pt-20 sm:px-6">
        <div className="flex min-w-0 items-center gap-4 sm:gap-5">
          <span
            className="relative hidden aspect-[3/4] w-[5.5rem] shrink-0 overflow-hidden rounded-b-[0.5rem] rounded-t-[999px] shadow-[0_0_0_3px_currentColor,0_14px_30px_-10px_rgb(0_0_0/0.7)] motion-safe:animate-[plate-rise_700ms_var(--ease-bounce)_both] sm:block 3xl:w-32"
            style={{ color: emblemInk(empire.color) }}
            aria-hidden
          >
            <EmpirePlate empireId={empire.id} />
          </span>
          <div className="min-w-0">
            <h1 id="empire-title" className="font-title text-balance text-[clamp(2.1rem,1.4rem+2.6vw,5.5rem)] leading-[0.98]">
              {say(empire.name)}
            </h1>
            <p className="mt-1.5 max-w-[70ch] text-[1rem] leading-snug text-on-dark sm:text-[1.0625rem] 3xl:text-[1.25rem]">{facts}</p>
          </div>
        </div>
        <Link
          href="/"
          className={cn(buttonVariants({ variant: "outline-dark", size: "md" }), "shrink-0 bg-indigo-night/60 backdrop-blur-sm max-sm:w-11 max-sm:px-0")}
          aria-label={say("Back to the map")}
        >
          <CompassGlyph className="size-6" />
          <span className="max-sm:hidden">{say("Map")}</span>
        </Link>
      </div>

      {/* At night the painting is the whole room. By day it is a panorama hung
          behind the stories, in its own colours, with nothing laid over it. */}
      <div className="flex flex-1 flex-col justify-center px-4 pb-8 pt-6 light:relative">
        <div
          className="absolute inset-0 light:inset-x-4 light:bottom-auto light:top-14 light:h-[clamp(11rem,31svh,26rem)] light:overflow-hidden light:rounded-[1.75rem] light:sm:inset-x-[4vw]"
          aria-hidden
        >
          {empire.imageUrl ? (
            <>
              <Image src={empire.imageUrl} alt="" fill priority sizes="100vw" className="object-cover object-[center_35%]" />
              <KeyArtCanvas images={[empire.imageUrl]} index={0} tint={empire.color} weather={WEATHER[empire.id]} />
            </>
          ) : null}
          <div className="glaze light:hidden absolute inset-0" />
          {/* The upper painting stays open; the floor goes dark for the stories. */}
          <div className="light:hidden absolute inset-0 bg-[linear-gradient(180deg,rgb(var(--shade)/0.6)_0%,rgb(var(--shade)/0.12)_26%,rgb(var(--shade)/0.16)_44%,rgb(var(--shade)/0.86)_70%,var(--color-limewash)_100%)]" />
          <div className="light:hidden absolute inset-0 bg-[radial-gradient(80%_50%_at_0%_0%,rgb(var(--shade)/0.6),transparent)]" />
        </div>
        <div className="relative z-10">{children}</div>
      </div>
    </section>
  );
}
