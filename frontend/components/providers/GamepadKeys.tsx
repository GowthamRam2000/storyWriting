"use client";

import { useEffect } from "react";

const REPEAT_MS = 170;
/** Standard mapping: d-pad 12–15, A/Cross 0, B/Circle 1, shoulders 4 and 5. */
const BUTTON_KEYS: Record<number, string> = {
  0: "Enter",
  1: "Escape",
  4: "PageDown",
  5: "PageUp",
  12: "ArrowUp",
  13: "ArrowDown",
  14: "ArrowLeft",
  15: "ArrowRight",
};

/**
 * Lets a game controller drive the site by sending the keys each screen
 * already understands. Polls only while a controller is connected.
 */
export default function GamepadKeys() {
  useEffect(() => {
    let raf = 0;
    const heldSince = new Map<string, number>();

    const press = (key: string) => {
      const target = document.activeElement ?? document.body;
      if (key === "Enter" && target instanceof HTMLElement && target.matches("a, button")) {
        target.click();
        return;
      }
      target.dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true }));
    };

    const poll = (now: number) => {
      const pad = navigator.getGamepads?.().find((p) => p?.connected);
      if (!pad) {
        raf = 0;
        return;
      }
      raf = requestAnimationFrame(poll);
      if (document.hidden) return;
      const down = new Set<string>();
      pad.buttons.forEach((b, i) => {
        if (b.pressed && BUTTON_KEYS[i]) down.add(BUTTON_KEYS[i]);
      });
      if (pad.axes[0] < -0.5) down.add("ArrowLeft");
      if (pad.axes[0] > 0.5) down.add("ArrowRight");
      for (const key of down) {
        const since = heldSince.get(key);
        const repeats = key.startsWith("Arrow") || key.startsWith("Page");
        if (since === undefined || (repeats && now - since > REPEAT_MS)) {
          press(key);
          heldSince.set(key, now);
        }
      }
      for (const key of heldSince.keys()) if (!down.has(key)) heldSince.delete(key);
    };

    const start = () => {
      if (!raf) raf = requestAnimationFrame(poll);
    };
    window.addEventListener("gamepadconnected", start);
    return () => {
      window.removeEventListener("gamepadconnected", start);
      cancelAnimationFrame(raf);
    };
  }, []);
  return null;
}
