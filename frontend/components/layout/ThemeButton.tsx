"use client";

import { MoonGlyph, SunGlyph } from "@/components/icons/Glyphs";
import { useThemeStore } from "@/stores/themeStore";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/** Day or night for the whole app: pages, map and the page being read. */
export function ThemeButton({ className }: { className?: string }) {
  const say = useSay();
  const light = useThemeStore((s) => s.theme === "light");
  const toggle = useThemeStore((s) => s.toggle);
  const icon = "col-start-1 row-start-1 size-6 transition-[transform,opacity] duration-500 ease-page";
  return (
    <button
      type="button"
      role="switch"
      aria-checked={light}
      aria-label={say("Light theme")}
      title={light ? say("Switch to the dark theme") : say("Switch to the light theme")}
      onClick={(e) => {
        const box = e.currentTarget.getBoundingClientRect();
        toggle({ x: box.left + box.width / 2, y: box.top + box.height / 2 });
      }}
      className={cn("grid size-11 shrink-0 place-items-center overflow-hidden rounded-full text-on-dark-soft transition-colors hover:bg-tint/10 hover:text-on-dark", className)}
    >
      <SunGlyph className={cn(icon, !light && "translate-y-8 opacity-0")} />
      <MoonGlyph className={cn(icon, light && "-translate-y-8 opacity-0")} />
    </button>
  );
}
