"use client";

import { useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { useTravelStore } from "@/stores/travelStore";

const OPEN_MS = 720;
const LIFT_MS = 520;
/** The same picture is under it already: long enough to hide a pixel's difference. */
const SWAP_MS = 160;
/** If a destination never reports in, get out of the way rather than trap the reader. */
const PATIENCE_MS = 7000;
const EASE = "cubic-bezier(0.7, 0, 0.2, 1)";

/** The frame itself is resized, not clipped, so the picture keeps the scale of whatever it leaves and lands on. */
const frameOf = (r: DOMRect, radius: number) => ({
  left: `${r.left}px`,
  top: `${r.top}px`,
  width: `${r.width}px`,
  height: `${r.height}px`,
  borderRadius: `${radius}px`,
});
const fullFrame = () => frameOf(new DOMRect(0, 0, window.innerWidth, window.innerHeight), 0);

/** The picture that carries the reader from one screen to the next. See travelStore. */
export default function TravelVeil() {
  const trip = useTravelStore((s) => s.trip);
  const arrived = useTravelStore((s) => s.arrived);
  const clear = useTravelStore((s) => s.clear);
  const router = useRouter();
  const ref = useRef<HTMLDivElement>(null);
  const opened = useRef<Promise<unknown>>(Promise.resolve());

  useEffect(() => {
    const el = ref.current;
    if (!trip || !el) return;
    let cancelled = false;
    router.prefetch(trip.href);
    const { origin } = trip;
    const radius = Math.hypot(window.innerWidth, window.innerHeight);
    const frames: Keyframe[] =
      origin.kind === "window"
        ? [
            { clipPath: "none", opacity: 0 },
            { clipPath: "none", opacity: 1 },
          ]
        : origin.kind === "point"
        ? [
            { clipPath: `circle(0px at ${origin.x}px ${origin.y}px)` },
            { clipPath: `circle(${radius}px at ${origin.x}px ${origin.y}px)` },
          ]
        : [
            { ...frameOf(origin.rect, 20), clipPath: "none" },
            { ...fullFrame(), clipPath: "none" },
          ];
    const opening = el.animate(frames, { duration: origin.kind === "window" ? SWAP_MS : OPEN_MS, easing: EASE, fill: "forwards" });
    opened.current = opening.finished.catch(() => undefined);
    void opened.current.then(() => {
      if (!cancelled) router.push(trip.href);
    });
    const giveUp = setTimeout(clear, PATIENCE_MS);
    return () => {
      cancelled = true;
      clearTimeout(giveUp);
    };
  }, [trip, router, clear]);

  useEffect(() => {
    const el = ref.current;
    if (!trip || !arrived || !el) return;
    let cancelled = false;
    void opened.current.then(async () => {
      // Two frames so the destination has painted beneath the picture.
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      if (cancelled) return;
      // In the reader the picture settles into its place on the page.
      const plate = document.querySelector<HTMLElement>("[data-travel-plate]");
      const box = plate?.getBoundingClientRect();
      const lift =
        box && box.width > 0
          ? el.animate(
              [
                { ...fullFrame(), opacity: 1 },
                { ...frameOf(box, 0), opacity: 1, offset: 0.8 },
                { ...frameOf(box, 0), opacity: 0 },
              ],
              { duration: LIFT_MS * 1.8, easing: EASE, fill: "forwards" },
            )
          : el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: LIFT_MS, easing: "ease-out", fill: "forwards" });
      await lift.finished.catch(() => undefined);
      if (!cancelled) clear();
    });
    return () => {
      cancelled = true;
    };
  }, [trip, arrived, clear]);

  if (!trip) return null;
  return (
    <div
      key={trip.href}
      ref={ref}
      aria-hidden
      className="fixed left-0 top-0 z-[90] h-dvh w-dvw overflow-hidden bg-indigo-night [clip-path:circle(0px)]"
    >
      {/* eslint-disable-next-line @next/next/no-img-element -- reuses the file the previous screen already loaded */}
      <img src={trip.image} alt="" className="size-full object-cover object-[50%_25%]" />
    </div>
  );
}
