import type { ReactNode } from "react";
import Image from "next/image";
import Link from "next/link";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { MapGlyph } from "@/components/icons/Glyphs";
import { buttonVariants } from "@/components/ui/button";
import { WEATHER, emblemInk } from "@/lib/geo";
import type { Empire } from "@/types";
import { cn } from "@/lib/utils";

/**
 * An empire's own screen: its painting is the room, its name is over the door,
 * and `children` (the stories) stand on the floor. The map sentence that
 * brought the reader here is not repeated; this adds what the map did not say.
 */
export function EmpireHero({ empire, capital, children }: { empire: Empire; capital?: string; children: ReactNode }) {
  const facts = [empire.timePeriod, empire.region, capital && `ruled from ${capital}`].filter(Boolean).join(", ");
  return (
    <section
      aria-labelledby="empire-title"
      className="on-dark relative -mt-16 flex min-h-svh flex-col overflow-hidden bg-indigo-night text-on-dark"
    >
      {/* By day the painting is a frieze across the top and the stories stand on plain floor. */}
      <div className="over-art absolute inset-0 light:bottom-auto light:h-[clamp(17rem,46svh,34rem)] light:overflow-hidden" aria-hidden>
        {empire.imageUrl ? (
          <>
            <Image src={empire.imageUrl} alt="" fill priority sizes="100vw" className="object-cover object-[center_35%]" />
            <KeyArtCanvas images={[empire.imageUrl]} index={0} tint={empire.color} weather={WEATHER[empire.id]} />
          </>
        ) : null}
        {/* The upper painting stays open; the floor goes dark for the stories. */}
        <div className="light:hidden absolute inset-0 bg-[linear-gradient(180deg,rgb(var(--shade)/0.78)_0%,rgb(var(--shade)/0.42)_24%,rgb(var(--shade)/0.42)_44%,rgb(var(--shade)/0.9)_68%,var(--color-limewash)_100%)]" />
        <div className="light:hidden absolute inset-0 bg-[radial-gradient(90%_70%_at_0%_0%,rgb(var(--shade)/0.8),transparent)]" />
        <div className="absolute inset-0 hidden bg-[linear-gradient(180deg,rgb(var(--shade)/0.82)_0%,rgb(var(--shade)/0.6)_52%,rgb(var(--shade)/0.12)_100%)] light:block" />
      </div>

      <div className="over-art page-shell relative z-10 flex items-start justify-between gap-6 px-4 pt-20 sm:px-6">
        <div className="flex min-w-0 items-center gap-4 sm:gap-5">
          <span
            className="hidden size-20 shrink-0 place-items-center rounded-full border-2 border-current bg-indigo-night/80 sm:grid 3xl:size-28"
            style={{ color: emblemInk(empire.color) }}
            aria-hidden
          >
            <EmpireEmblem id={empire.id} className="size-12 3xl:size-16" />
          </span>
          <div className="min-w-0">
            <h1 id="empire-title" className="font-title text-balance text-[clamp(2.1rem,1.4rem+2.6vw,5.5rem)] leading-[0.98]">
              {empire.name}
            </h1>
            <p className="mt-1.5 max-w-[70ch] text-[1rem] leading-snug text-on-dark sm:text-[1.0625rem] 3xl:text-[1.25rem]">{facts}</p>
          </div>
        </div>
        <Link
          href="/"
          className={cn(buttonVariants({ variant: "outline-dark", size: "md" }), "shrink-0 bg-indigo-night/60 backdrop-blur-sm max-sm:w-11 max-sm:px-0")}
          aria-label="Back to the map"
        >
          <MapGlyph className="size-6" />
          <span className="max-sm:hidden">Map</span>
        </Link>
      </div>

      <div className="relative z-10 flex flex-1 flex-col justify-center px-4 pb-8 pt-6">{children}</div>
    </section>
  );
}
