"use client";

import { useEffect, useRef, useState, type MouseEvent } from "react";
import { useRouter } from "next/navigation";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { prefetchEmpireDetail } from "@/lib/api";
import { SEATS } from "@/lib/geo";
import { shortName } from "@/lib/utils";
import { shouldTravel, useTravelStore } from "@/stores/travelStore";
import { useVoyageStore } from "@/stores/voyageStore";
import { useSay } from "@/stores/languageStore";

/** The flight down to a capital: the first of a visit takes in the view, and a phone's is always short. */
const FLIGHT_S = { first: 4.2, again: 2.8, phone: 2.6 };
/** If the flight does not arrive, the picture opens over the map instead. */
const PATIENCE_MS = 1600;

export interface Dive {
  id: string;
  image: string;
  seconds: number;
  href: string;
  place: string;
}

/**
 * Leaving a map for an empire's page. Give `dive` and `land` to World3D, put
 * `enter` on the link, and show FlightTitle while `dive` is set.
 */
export function useCapitalFlight() {
  const router = useRouter();
  const wide = useMediaQuery("(min-width: 64rem)");
  const depart = useTravelStore((s) => s.depart);
  const { hasFlown, setFlown } = useVoyageStore();
  const [dive, setDive] = useState<Dive | null>(null);
  const patience = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => {
    if (patience.current) clearTimeout(patience.current);
  }, []);

  /** Inside the gate the picture fills the window already; from anywhere else it opens from the middle. */
  const land = (inside: boolean, to: { href: string; image: string } | null = dive) => {
    if (!to) return;
    if (patience.current) clearTimeout(patience.current);
    depart({
      href: to.href,
      image: to.image,
      origin: inside ? { kind: "window" } : { kind: "point", x: window.innerWidth / 2, y: window.innerHeight / 2 },
    });
  };

  /** False when the link should simply be followed. */
  const enter = (empire: LiveEmpire, event: MouseEvent): boolean => {
    if (!shouldTravel(event) || !empire.imageUrl) return false;
    event.preventDefault();
    if (dive) return true;
    const href = `/empires/${empire.id}/`;
    const image = empire.imageUrl;
    const seconds = wide ? (hasFlown ? FLIGHT_S.again : FLIGHT_S.first) : FLIGHT_S.phone;
    setFlown();
    setDive({ id: empire.id, image, seconds, href, place: SEATS[empire.id]?.place ?? shortName(empire.name) });
    prefetchEmpireDetail(empire.id);
    router.prefetch(href);
    patience.current = setTimeout(() => land(false, { href, image }), seconds * 1000 + PATIENCE_MS);
    return true;
  };

  return { dive, enter, land };
}

/** Fetches a capital's town as the pointer reaches it, so that it is there when the clouds part. */
export function warmCapital(id: string) {
  const { connection } = navigator as Navigator & { connection?: { saveData?: boolean } };
  if (connection?.saveData || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  import("@/components/world/city").then((m) => m.loadCity(id)).catch(() => undefined);
}

/** Where the flight is going, over the whole map; pressing it anywhere skips the rest. */
export function FlightTitle({ place, onSkip }: { place: string; onSkip: () => void }) {
  const say = useSay();
  const mouse = useMediaQuery("(pointer: fine)");
  // The padding is for the shadows: while a line is moving, Safari cuts them off at its box.
  return (
    <button
      type="button"
      autoFocus
      onClick={onSkip}
      className="absolute inset-0 z-30 flex cursor-default touch-none flex-col items-center justify-end gap-1 bg-[linear-gradient(0deg,rgb(7_10_31/0.78),rgb(7_10_31/0.45)_20%,transparent_44%)] pb-[max(2.5rem,8svh)] phone:pb-[calc(var(--dock)+1.25rem)] text-center outline-none motion-safe:animate-[scrim-in_700ms_ease-out_300ms_both]"
    >
      <span className="-m-14 p-14 font-title text-[clamp(3rem,2rem+5vw,7rem)] leading-none text-[#FFF6E5] [text-shadow:0_2px_4px_rgb(7_10_31/0.6),0_0_40px_rgb(7_10_31/0.75)] motion-safe:animate-[title-rise_900ms_var(--ease-page)_500ms_both]">
        {say(place)}
      </span>
      <span className="-m-5 p-5 text-[1rem] font-medium text-[#FFF6E5] [text-shadow:0_1px_3px_rgb(7_10_31/0.9),0_0_12px_rgb(7_10_31/0.8)] motion-safe:animate-[title-rise_900ms_var(--ease-page)_800ms_both]">
        {mouse ? say("Move the mouse to look around. Click to skip") : say("Tap to skip")}
      </span>
    </button>
  );
}
