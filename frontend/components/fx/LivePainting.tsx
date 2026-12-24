"use client";

import { useEffect, useRef, useState } from "react";
import { SceneCanvas, type Look } from "@/components/fx/SceneCanvas";
import { readableArt } from "@/components/reader/LookInside";
import { sceneFile } from "@/lib/stories";
import { tiltState, watchTilt } from "@/lib/tilt";
import { cn } from "@/lib/utils";

/** It stirs when it is reached and when the phone moves, then lies flat again. */
const AWAKE_MS = 4800;
/** A painting only passed on the way to another is left alone. */
const SETTLE_MS = 420;

/**
 * Depth over a painting that is already on the page, for touch screens: it
 * leans as the phone is tilted, or drifts once by itself where the phone keeps
 * its tilt private. Put it straight after the plain picture, cropped the same.
 */
export function LivePainting({ src, awake, className }: { src: string; awake: boolean; className?: string }) {
  const look = useRef<Look>({ x: 0, y: 0, zoom: 1.05 });
  const [wanted, setWanted] = useState(false);
  const [on, setOn] = useState(false);
  const [live, setLive] = useState(false);

  useEffect(() => {
    if (!awake) return;
    let raf = 0;
    let rest: ReturnType<typeof setTimeout>;
    let tilted = false;
    const at = { x: 0, y: 0 };
    const stir = () => {
      setOn(true);
      clearTimeout(rest);
      rest = setTimeout(() => setOn(false), AWAKE_MS);
    };
    const begin = setTimeout(() => {
      setWanted(true);
      stir();
      const from = performance.now();
      const drift = (now: number) => {
        const t = (now - from) / AWAKE_MS;
        if (tilted || t >= 1) return;
        look.current = { x: Math.sin(t * Math.PI * 2) * 0.75, y: Math.sin(t * Math.PI) * 0.35, zoom: 1.05 + Math.sin(t * Math.PI) * 0.05 };
        raf = requestAnimationFrame(drift);
      };
      raf = requestAnimationFrame(drift);
    }, SETTLE_MS);
    const stop =
      tiltState() === "free"
        ? watchTilt((l) => {
            if (Math.abs(l.x - at.x) + Math.abs(l.y - at.y) < 0.1) return;
            tilted = true;
            // Two statements: the build's compressor turns the swap form into code that will not parse.
            at.x = l.x;
            at.y = l.y;
            look.current = { x: l.x, y: -l.y, zoom: 1.06 };
            stir();
          })
        : () => {};
    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(begin);
      clearTimeout(rest);
      stop();
      setOn(false);
    };
  }, [awake]);

  // Kept while its page is near: starting one again costs more than an idle one.
  if (!wanted) return null;
  return <SceneCanvas src={readableArt(src)} front={sceneFile(src)} active={on && awake} look={look} onReady={setLive} className={cn("pointer-events-none", !live && "opacity-0", className)} />;
}
