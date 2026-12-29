"use client";

import { useEffect, useState } from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

export interface TocSection {
  id: string;
  title: string;
}

/**
 * "On this page" for long prose pages. Sections are passed in rather than read
 * from the DOM so the list is in the server-rendered HTML. The highlight
 * follows the last heading that has scrolled past the top band of the viewport.
 */
export function TableOfContents({ sections }: { sections: TocSection[] }) {
  const say = useSay();
  const [active, setActive] = useState(sections[0]?.id ?? "");

  useEffect(() => {
    const headings = sections
      .map((s) => document.getElementById(s.id))
      .filter((el): el is HTMLElement => el !== null);
    if (headings.length === 0) return;

    const pick = () => {
      // Near the bottom the last short sections can never reach the top band.
      const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
      if (atEnd) {
        setActive(headings[headings.length - 1].id);
        return;
      }
      let current = headings[0].id;
      for (const el of headings) {
        if (el.getBoundingClientRect().top <= window.innerHeight * 0.3) current = el.id;
      }
      setActive(current);
    };

    const observer = new IntersectionObserver(pick, {
      rootMargin: "-20% 0px -65% 0px",
      threshold: [0, 1],
    });
    headings.forEach((el) => observer.observe(el));
    // The observer misses the very end of the page, where nothing crosses the band.
    const onScroll = () => {
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) pick();
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", onScroll);
    };
  }, [sections]);

  const list = (
    <ol className="border-l border-tint/10">
      {sections.map((s) => {
        const current = s.id === active;
        return (
          <li key={s.id}>
            <a
              href={`#${s.id}`}
              aria-current={current ? "location" : undefined}
              className={cn(
                "-ml-px flex min-h-11 items-center border-l-[3px] py-1.5 pl-4 pr-2 text-[0.95rem] leading-snug transition-colors [overflow-wrap:anywhere] focus-visible:outline-gold-ink",
                current
                  ? "border-turmeric bg-gradient-to-r from-turmeric/10 to-transparent font-semibold text-ink"
                  : "border-transparent text-ink-soft hover:border-tint/30 hover:text-ink",
              )}
            >
              {say(s.title)}
            </a>
          </li>
        );
      })}
    </ol>
  );

  return (
    <>
      <details className="group rounded-[var(--radius-card)] border border-tint/15 bg-paper lg:hidden">
        <summary className="flex min-h-12 cursor-pointer list-none items-center justify-between gap-3 rounded-[var(--radius-card)] px-5 font-semibold text-ink focus-visible:outline-gold-ink [&::-webkit-details-marker]:hidden">
          {say("On this page")}
          <ChevronDown className="size-5 text-ink-soft transition-transform group-open:rotate-180" aria-hidden />
        </summary>
        <nav aria-label={say("On this page")} className="px-4 pb-4">
          {list}
        </nav>
      </details>

      <nav aria-label={say("On this page")} className="hidden lg:block">
        <p className="hud-label mb-4 text-ink-faint">{say("On this page")}</p>
        {list}
      </nav>
    </>
  );
}
