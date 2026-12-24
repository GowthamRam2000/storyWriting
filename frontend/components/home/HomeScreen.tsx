"use client";

import { useMemo, useState, useSyncExternalStore } from "react";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { byEra } from "@/lib/empires";
import { TimeStream } from "@/components/home/TimeStream";
import { Voyage } from "@/components/home/Voyage";

/** A phone held upright. The same words hide each home in the server's page, below. */
const PHONE = "(max-width: 47.99rem) and (orientation: portrait)";
const subscribe = (onChange: () => void) => {
  const mq = window.matchMedia(PHONE);
  mq.addEventListener("change", onChange);
  return () => mq.removeEventListener("change", onChange);
};

/**
 * Two homes. A wide screen has room for the whole subcontinent, so it gets the
 * map. A phone is one tall picture, so it gets the paintings one at a time, in
 * the order of time, and the map when asked for.
 */
export function HomeScreen() {
  const { empires } = useLiveEmpires();
  const ordered = useMemo(() => byEra(empires), [empires]);
  const phone = useSyncExternalStore<boolean | null>(subscribe, () => window.matchMedia(PHONE).matches, () => null);
  const [map, setMap] = useState(false);

  return (
    <main className="flex-1">
      {phone === false || (phone && map) || phone === null ? (
        // The server cannot know the screen, so it sends both and CSS shows one.
        <div className={phone === null ? "max-md:portrait:hidden" : undefined}>
          <Voyage empires={ordered} waiting={phone === null} onTimeline={phone ? () => setMap(false) : undefined} />
        </div>
      ) : null}
      {phone === null || (phone && !map) ? (
        <div className={phone === null ? "md:hidden landscape:hidden" : undefined}>
          <TimeStream empires={ordered} active={phone === true} onMap={() => setMap(true)} />
        </div>
      ) : null}
    </main>
  );
}
