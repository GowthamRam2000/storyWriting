"use client";

import { useEffect, useRef } from "react";
import { LivePainting } from "@/components/fx/LivePainting";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { LeaningArt } from "./LookInside";
import { StoryArt } from "./Stage";

/** Wide enough to cover the stage at the painting's own 3:4. */
const WIDTH = "max(100cqw, 75cqh)";
const HEIGHT = "max(133.34cqw, 100cqh)";
/** The camera at rest, looking `along` the painting from its left (0) to its right (1). */
const shot = (along: number, zoom: number, offset: number): Keyframe => ({
  transform: `translate(calc((100cqw - ${WIDTH}) * ${along}), calc((100cqh - ${HEIGHT}) * 0.25)) scale(${zoom})`,
  offset,
  easing: "cubic-bezier(0.4, 0, 0.6, 1)",
});

/**
 * A painting filling its stage, with a camera that travels across it while its
 * part is told. A tall phone shows only the middle of a 3:4 painting, so the
 * travel is also how the edges are seen. The parent must be a size container.
 */
export function MovingPainting({ src, alt, from, length, back, time, playing, rate, still }: {
  src: string;
  alt: string;
  /** The seconds of the recording this journey covers. */
  from: number;
  length: number;
  /** Travel the other way: the painting is staying for a second part. */
  back: boolean;
  time: number;
  playing: boolean;
  rate: number;
  still: boolean;
}) {
  const layer = useRef<HTMLDivElement>(null);
  const journey = useRef<Animation | null>(null);
  const touch = useMediaQuery("(pointer: coarse)");

  useEffect(() => {
    if (still) return;
    const [first, second] = back ? [1, 0] : [0, 1];
    const animation = layer.current!.animate(
      [shot(0.5, 1.03, 0), shot(first, 1.07, 0.3), shot(second, 1.07, 0.75), shot(0.5, 1.03, 1)],
      { duration: length * 1000, fill: "both" },
    );
    animation.pause();
    journey.current = animation;
    return () => animation.cancel();
  }, [length, back, still]);
  useEffect(() => {
    const animation = journey.current;
    if (!animation) return;
    const place = Math.max(0, time - from) * 1000;
    if (Math.abs(Number(animation.currentTime ?? 0) - place) > 800) animation.currentTime = place;
    animation.playbackRate = rate;
    if (playing && animation.playState !== "running" && place < length * 1000) animation.play();
    else if (!playing) animation.pause();
  }, [time, from, length, back, playing, rate, still]);

  return (
    <div
      ref={layer}
      className="absolute left-0 top-0 will-change-transform"
      style={{ width: WIDTH, height: HEIGHT, transform: shot(0.5, 1.03, 0).transform as string }}
    >
      <StoryArt src={src} alt={alt} sizes="(orientation: landscape) 50vw, 160vw" priority className="object-cover" />
      {still ? null : touch ? <LivePainting src={src} awake={playing} /> : <LeaningArt src={src} />}
    </div>
  );
}
