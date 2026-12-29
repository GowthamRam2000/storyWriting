"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion, useReducedMotion } from "framer-motion";
import { BookGlyph, CompassGlyph, LampGlyph } from "@/components/icons/Glyphs";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

const TABS = [
  { href: "/", label: "Journey", Glyph: CompassGlyph, match: (p: string) => p === "/" },
  { href: "/empires/", label: "Library", Glyph: BookGlyph, match: (p: string) => p.startsWith("/empires") },
  { href: "/profile/", label: "You", Glyph: LampGlyph, match: (p: string) => p.startsWith("/profile") },
];

/**
 * Where a phone's top bar, menu and footer went: three places, under the thumb.
 * Its height is --dock in globals.css, which full-screen pages subtract.
 */
export function PhoneDock() {
  const say = useSay();
  const pathname = usePathname() || "/";
  const still = useReducedMotion();
  return (
    <nav
      aria-label={say("Main")}
      className="phone-dock on-dark fixed inset-x-0 bottom-0 z-50 hidden h-[var(--dock)] grid-cols-3 border-t border-tint/10 bg-indigo-night px-2 pb-[env(safe-area-inset-bottom)] text-on-dark phone:grid light:border-line"
    >
      {TABS.map(({ href, label, Glyph, match }) => {
        const here = match(pathname);
        return (
          <Link
            key={href}
            href={href}
            aria-current={here ? "page" : undefined}
            className={cn(
              "flex flex-col items-center justify-center gap-0.5 rounded-xl text-[0.9375rem] font-semibold leading-tight transition-[color,scale] duration-200 ease-page active:scale-95",
              here ? "text-on-dark" : "text-on-dark-soft",
            )}
          >
            <span className={cn("relative grid h-7 w-14 place-items-center transition-colors duration-300", here && "text-on-gold [&_path[stroke=none]]:fill-madder")}>
              {here ? (
                // One gold marker that slides to wherever the reader has gone.
                <motion.span layoutId="dock-here" className="absolute inset-0 rounded-full bg-turmeric" transition={still ? { duration: 0 } : { type: "spring", stiffness: 420, damping: 34 }} />
              ) : null}
              <Glyph className="relative size-6" />
            </span>
            {say(label)}
          </Link>
        );
      })}
    </nav>
  );
}
