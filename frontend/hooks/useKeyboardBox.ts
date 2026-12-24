"use client";

import { useEffect, useState } from "react";

/** Less than this is a browser bar coming or going, not a keyboard. */
const KEYBOARD_PX = 140;

/**
 * What is left of the screen while an on-screen keyboard is up, or null.
 * Phones lay the keyboard over the page without telling CSS, so anything fixed
 * to the foot of the screen has to be moved by hand.
 */
export function useKeyboardBox(active: boolean): { top: number; height: number } | null {
  const [box, setBox] = useState<{ top: number; height: number } | null>(null);
  useEffect(() => {
    const view = window.visualViewport;
    if (!active || !view) return;
    const measure = () => {
      // Pinched in, the visible part is small for another reason.
      const up = view.scale < 1.05 && document.documentElement.clientHeight - view.height > KEYBOARD_PX;
      setBox(up ? { top: Math.round(view.offsetTop), height: Math.round(view.height) } : null);
    };
    measure();
    view.addEventListener("resize", measure);
    view.addEventListener("scroll", measure);
    return () => {
      view.removeEventListener("resize", measure);
      view.removeEventListener("scroll", measure);
      setBox(null);
    };
  }, [active]);
  return box;
}
