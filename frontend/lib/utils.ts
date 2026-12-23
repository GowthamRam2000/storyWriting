import { clsx, type ClassValue } from "clsx"
import { extendTailwindMerge } from "tailwind-merge"

// Teach tailwind-merge that text-display-* are font sizes (custom @utility in
// globals.css). Unregistered, it files them under text colour, so
// cn("text-display-3", "text-ink") silently drops the display size.
const twMerge = extendTailwindMerge({
  extend: {
    classGroups: {
      "font-size": [{ text: ["display-1", "display-2", "display-3"] }],
    },
  },
})

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/** The story reader fills the screen, without the site's own bars. */
export function isReaderPath(pathname: string): boolean {
  return /^\/empires\/[^/]+\/story\/[^/]+\/?$/.test(pathname);
}

/** "Rajput Kingdoms (Mewar)" → "Mewar"; "Chola Empire" → "Chola". */
export function shortName(name: string): string {
  const inner = name.match(/\((.+)\)/)?.[1];
  return inner ?? name.replace(/\s+(Empire|Dynasty|Kingdom|Kingdoms)$/i, "");
}
