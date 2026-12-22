"use client";

import { useRef } from "react";
import Image from "next/image";
import Link from "next/link";
import { useTilt } from "@/components/fx/useTilt";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { prefetchEmpireDetail } from "@/lib/api";
import { lightOf } from "@/lib/geo";
import { shouldTravel, useTravelStore } from "@/stores/travelStore";
import { cn } from "@/lib/utils";

/**
 * A doorway into an empire: its painting seen through an arch, its emblem on
 * the threshold. Choosing it walks through; the same painting opens to fill
 * the screen. Empires still waiting on stories have their door shut to.
 */
export function EmpireCard({
  empire,
  priority = false,
  sizes = "(min-width: 2400px) 14vw, (min-width: 1800px) 16vw, (min-width: 1280px) 19vw, (min-width: 1024px) 24vw, (min-width: 640px) 31vw, 47vw",
}: {
  empire: LiveEmpire;
  priority?: boolean;
  sizes?: string;
}) {
  const soon = empire.status === "soon";
  const count = empire.liveStoryCount;
  const door = useRef<HTMLSpanElement>(null);
  const depart = useTravelStore((s) => s.depart);
  const tilt = useTilt<HTMLAnchorElement>();
  const handlePrefetch = soon ? undefined : () => prefetchEmpireDetail(empire.id);
  const href = `/empires/${empire.id}/`;

  return (
    <Link
      href={href}
      onMouseEnter={handlePrefetch}
      onFocus={handlePrefetch}
      onClick={(e) => {
        if (!empire.imageUrl || !door.current || !shouldTravel(e)) return;
        e.preventDefault();
        depart({ href, image: empire.imageUrl, origin: { kind: "rect", rect: door.current.getBoundingClientRect() } });
      }}
      {...tilt}
      className="group block rounded-[0.875rem] text-center focus-visible:outline-offset-8"
    >
      <span
        ref={door}
        className={cn(
          "relative isolate block aspect-[3/4] overflow-hidden rounded-b-[0.5rem] rounded-t-[999px] bg-indigo-raised shadow-lift transition-shadow duration-500 group-hover:shadow-select group-focus-visible:shadow-select",
          soon && "opacity-60",
        )}
      >
        {empire.imageUrl ? (
          <Image
            src={empire.imageUrl}
            alt=""
            fill
            sizes={sizes}
            priority={priority}
            className={cn(
              "object-cover transition-transform duration-[1200ms] ease-page group-hover:scale-[1.12] group-focus-visible:scale-[1.12]",
              soon && "saturate-[0.3]",
            )}
          />
        ) : null}
        <span className="absolute inset-0 bg-[linear-gradient(180deg,rgba(7,10,31,0.15)_0%,transparent_30%,transparent_55%,rgba(7,10,31,0.85)_100%)]" />
        {/* The depth of the wall, seen around the opening. */}
        <span className="absolute inset-0 rounded-[inherit] shadow-[inset_0_0_0_1px_rgba(255,246,229,0.18),inset_10px_12px_26px_rgba(7,10,31,0.75),inset_-6px_0_18px_rgba(7,10,31,0.5)]" />
        <span
          className="absolute inset-x-0 bottom-0 h-1/2 opacity-0 transition-opacity duration-500 group-hover:opacity-100 group-focus-visible:opacity-100"
          style={{ background: `radial-gradient(70% 80% at 50% 100%, ${lightOf(empire.color || "#FFB627")}, transparent)`, mixBlendMode: "screen" }}
          aria-hidden
        />
        <EmpireEmblem
          id={empire.id}
          className="absolute bottom-[7%] left-1/2 size-[24%] -translate-x-1/2 text-[#FFF6E5] drop-shadow-[0_2px_8px_rgba(7,10,31,0.9)]"
        />
      </span>
      <h3 className="mt-4 text-balance font-display text-[1.2rem] font-bold leading-[1.1] tracking-[-0.01em] text-ink sm:text-[1.4rem] 3xl:text-[1.6rem]">
        {empire.name}
      </h3>
      <span className="mt-1.5 block text-[0.95rem] leading-snug text-ink-soft">{empire.timePeriod}</span>
      <span className={cn("mt-0.5 block text-[0.95rem] leading-snug", soon ? "text-ink-faint" : "text-gold-ink")}>
        {soon ? "Stories on the way" : `${count} ${count === 1 ? "story" : "stories"}`}
      </span>
    </Link>
  );
}
