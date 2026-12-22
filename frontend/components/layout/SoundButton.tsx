"use client";

import { SoundGlyph } from "@/components/icons/Glyphs";
import { useSoundStore } from "@/stores/soundStore";
import { useEffect } from "react";
import { startDrone, stopDrone } from "@/lib/sound";
import { cn } from "@/lib/utils";

/** Turns the tanpura on and off. Browsers only allow sound after a gesture, so a remembered "on" waits for the first one. */
export function SoundButton({ className }: { className?: string }) {
  const on = useSoundStore((s) => s.on);
  const toggle = useSoundStore((s) => s.toggle);

  useEffect(() => {
    if (!on) return;
    const begin = () => useSoundStore.getState().on && startDrone();
    const quiet = () => (document.hidden ? stopDrone() : begin());
    window.addEventListener("pointerdown", begin, { once: true });
    window.addEventListener("keydown", begin, { once: true });
    document.addEventListener("visibilitychange", quiet);
    return () => {
      window.removeEventListener("pointerdown", begin);
      window.removeEventListener("keydown", begin);
      document.removeEventListener("visibilitychange", quiet);
    };
  }, [on]);

  return (
    <button
      type="button"
      onClick={toggle}
      aria-pressed={on}
      aria-label="Tanpura music"
      title={on ? "Turn the tanpura off" : "Turn the tanpura on"}
      className={cn(
        "grid size-11 place-items-center rounded-full transition-colors hover:bg-tint/10",
        on ? "text-gold-ink" : "text-on-dark-soft hover:text-on-dark",
        className,
      )}
    >
      <SoundGlyph on={on} className="size-6" />
    </button>
  );
}
