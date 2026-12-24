"use client";

import { useMemo } from "react";

const MAX_DEG = 5;

/**
 * Pointer-driven 3D tilt for an art tile, like a card held under a light.
 * Mouse only (touch has no hover) and off under reduced motion. Writes the
 * transform straight to the element so moving the pointer never re-renders.
 * --mx and --my carry the pointer for the `lamplight` utility.
 * Tailwind's hover lift uses the separate `translate` property, so the two
 * compose instead of overwriting each other.
 */
export function useTilt<T extends HTMLElement>() {
  return useMemo(
    () => ({
      onPointerMove(event: React.PointerEvent<T>) {
        if (event.pointerType !== "mouse") return;
        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        const el = event.currentTarget;
        const rect = el.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width - 0.5;
        const y = (event.clientY - rect.top) / rect.height - 0.5;
        el.style.setProperty("--mx", `${((x + 0.5) * 100).toFixed(1)}%`);
        el.style.setProperty("--my", `${((y + 0.5) * 100).toFixed(1)}%`);
        el.style.transform = `perspective(900px) rotateX(${(-y * MAX_DEG * 2).toFixed(2)}deg) rotateY(${(x * MAX_DEG * 2).toFixed(2)}deg)`;
      },
      onPointerLeave(event: React.PointerEvent<T>) {
        event.currentTarget.style.transform = "";
      },
    }),
    [],
  );
}
