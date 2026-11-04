"use client";

import { usePathname } from "next/navigation";

/**
 * A 150ms fade when the route changes, and nothing else. The old version
 * waited for an exit animation before showing the next page, which made every
 * navigation feel slower. This is a CSS animation (tw-animate-css), so content
 * is visible without JavaScript and the global reduced-motion rule turns it off.
 */
export default function PageTransition({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div key={pathname} className="animate-in fade-in duration-150 ease-out">
      {children}
    </div>
  );
}
