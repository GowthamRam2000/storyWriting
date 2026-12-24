"use client";

import { useMemo } from "react";
import { getImageProps } from "next/image";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import { WEATHER } from "@/lib/geo";
import { canOptimiseImage } from "@/lib/stories";
import { useThemeStore } from "@/stores/themeStore";
import type { Story } from "@/types";

type Rgb = [number, number, number];
/** The light of the day a story takes to read: dawn, noon, dusk, lamplight. */
const HOURS: { at: number; grade: Rgb }[] = [
  { at: 0, grade: [0.78, 0.5, 0.52] },
  { at: 0.35, grade: [0.74, 0.66, 0.52] },
  { at: 0.7, grade: [0.78, 0.36, 0.26] },
  { at: 1, grade: [0.2, 0.24, 0.56] },
];

export function gradeAt(fraction: number): Rgb {
  const f = Math.min(1, Math.max(0, fraction));
  const next = Math.max(1, HOURS.findIndex((h) => h.at >= f));
  const [a, b] = [HOURS[next - 1], HOURS[next]];
  const k = (f - a.at) / (b.at - a.at);
  return a.grade.map((v, i) => v + (b.grade[i] - v) * k) as Rgb;
}

/** A small same-origin copy: plenty for a blur, and WebGL can read it. */
function roomSrc(src: string): string {
  if (!canOptimiseImage(src)) return src;
  return getImageProps({ src, alt: "", width: 640, height: 360 }).props.src;
}

/**
 * The room the page is read in: the scene's own illustration, far out of
 * focus, under the light of the hour. It dissolves to the next scene as the
 * story moves and never competes with the text, which sits on opaque paper.
 */
export function ReadingRoom({
  story,
  page,
  fraction,
  fallbackArt,
  color,
  still = false,
}: {
  story: Story;
  page: number;
  /** Progress through the whole story, 0 to 1. */
  fraction: number;
  fallbackArt?: string;
  color?: string;
  /** Just the blurred picture: no drifting light or weather. */
  still?: boolean;
}) {
  // Pages without art stay in the room of the last illustrated one.
  const { rooms, roomOf } = useMemo(() => {
    const list: string[] = [];
    const map = (story.pages || []).map((p) => {
      if (p.imageUrl) list.push(roomSrc(p.imageUrl));
      return Math.max(0, list.length - 1);
    });
    if (!list.length && fallbackArt) list.push(roomSrc(fallbackArt));
    return { rooms: list, roomOf: map };
  }, [story.pages, fallbackArt]);

  const index = Math.min(roomOf[page] ?? 0, rooms.length - 1);
  const day = useThemeStore((s) => s.theme === "light");
  const grade = gradeAt(fraction);
  if (!rooms.length) return null;
  // By day the page is the only picture: a plain desk, faintly the colour of the hour.
  if (day) {
    const hour = `rgb(${grade.map((v) => Math.round(v * 255)).join(" ")})`;
    return (
      <div
        aria-hidden
        className="absolute inset-0 transition-[background-color] duration-1000"
        style={{ backgroundColor: `color-mix(in oklab, ${hour} 5%, var(--color-limewash-deep))` }}
      />
    );
  }

  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden>
      {/* eslint-disable-next-line @next/next/no-img-element -- already the optimised URL; heavy blur is CSS */}
      <img src={rooms[index]} alt="" className="absolute -inset-[8%] size-[116%] max-w-none object-cover opacity-50 blur-[42px]" />
      {still ? null : <KeyArtCanvas images={rooms} index={index} tint={color} soft={0.055} grade={grade} weather={WEATHER[story.empireId]} />}
      <div className="absolute inset-0 bg-[radial-gradient(95%_85%_at_50%_45%,transparent_30%,rgb(var(--shade)/0.78))]" />
    </div>
  );
}
