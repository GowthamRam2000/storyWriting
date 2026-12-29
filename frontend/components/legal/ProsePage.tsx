"use client";

import Image from "next/image";
import Link from "next/link";
import { Mail } from "lucide-react";
import { cn } from "@/lib/utils";
import { TableOfContents, type TocSection } from "@/components/legal/TableOfContents";
import { useLanguageStore } from "@/stores/languageStore";

const PAGES = [
  { href: "/about/", label: "How the stories are made", note: "How they're written and checked" },
  { href: "/disclaimer/", label: "Disclaimer", note: "What these stories are, and are not" },
  { href: "/terms/", label: "Terms & Conditions", note: "Rules for using the site" },
  { href: "/privacy/", label: "Privacy Policy", note: "How your data is handled" },
];

/**
 * Shared layout for About and the legal pages: a compact cinematic header (a
 * dimmed painting under scrims, the title in Rozha), then a sticky "On this
 * page" list beside the prose (68ch at most). On wide screens
 * a third column holds related pages and the contact address, so the prose is
 * flanked by useful things instead of empty margin.
 */
export function ProsePage({
  title,
  description,
  updated,
  current,
  sections,
  art,
  image = "/images/capitals/hoysala-empire.jpg",
  kicker = "The fine print",
  intro,
  after,
  translated = false,
  children,
}: {
  title: string;
  description: string;
  updated?: string;
  /** This page's path, left out of the related-pages list. */
  current: string;
  sections: TocSection[];
  /** Optional art for the right side of the title band. */
  art?: React.ReactNode;
  /** Painting behind the header; kept dim so the page stays calm. */
  image?: string;
  /** Short HUD line above the title. */
  kicker?: string;
  /** Optional full-width block between the band and the prose. */
  intro?: React.ReactNode;
  /** Optional block under the prose, outside .legal-prose (for buttons). */
  after?: React.ReactNode;
  /** The prose itself is given in the reader's language. The legal pages are not: people agree to the English text. */
  translated?: boolean;
  children: React.ReactNode;
}) {
  const say = useLanguageStore((s) => s.say);
  const inEnglish = useLanguageStore((s) => s.language !== "en") && !translated;
  const related = PAGES.filter((p) => p.href !== current);

  return (
    <main className="flex-1">
      {/* Runs under the translucent navbar (-mt-16) like the other stages. */}
      <header className="over-art on-dark film-grain -mt-16 phone:mt-0 overflow-hidden bg-indigo-night text-on-dark">
        <div className="absolute inset-0" aria-hidden>
          <Image
            src={image}
            alt=""
            fill
            priority
            sizes="100vw"
            className="object-cover object-[center_40%] opacity-60 light:opacity-100 motion-safe:animate-[ken-burns_30s_ease-out_forwards]"
          />
          <div className="absolute inset-0 bg-[linear-gradient(90deg,rgb(var(--shade)/0.94)_0%,rgb(var(--shade)/0.82)_45%,rgb(var(--shade)/0.45)_100%)] max-md:bg-[linear-gradient(180deg,rgb(var(--shade)/0.8)_0%,rgb(var(--shade)/0.88)_100%)]" />
          <div className="absolute inset-x-0 bottom-0 h-2/5 bg-[linear-gradient(180deg,transparent,var(--color-limewash))]" />
        </div>
        <div
          className={cn(
            "page-shell relative z-10 px-4 pb-12 pt-28 sm:px-6 md:pb-16 md:pt-32 lg:pb-20 lg:pt-36",
            art && "grid items-end gap-10 lg:grid-cols-[minmax(0,1fr)_auto] 2xl:gap-20",
          )}
        >
          <div className="max-w-[52rem] motion-safe:animate-[title-rise_700ms_var(--ease-page)_both]">
            <p className="hud-label text-gold-ink">{say(kicker)}</p>
            <h1 className="text-display-2 mt-4 text-balance text-on-dark">{say(title)}</h1>
            <p className="mt-5 max-w-[58ch] text-lg leading-relaxed text-on-dark/90 md:text-xl">{say(description)}</p>
            {updated ? <p className="mt-5 text-[0.95rem] text-on-dark-soft">{say("Last updated {0}", updated)}</p> : null}
          </div>
          {art}
        </div>
      </header>

      {intro}

      <div className="page-shell px-4 py-10 sm:px-6 md:py-16">
        <div className="grid gap-8 lg:grid-cols-[14rem_minmax(0,68ch)] lg:gap-12 xl:gap-16 2xl:max-w-[110rem] 2xl:grid-cols-[15rem_minmax(0,68ch)_minmax(17rem,24rem)] 2xl:justify-between 3xl:max-w-none 3xl:grid-cols-[16rem_minmax(0,1fr)_minmax(18rem,26rem)] 4xl:grid-cols-[18rem_minmax(0,1fr)_28rem]">
          <div className="lg:sticky lg:top-24 lg:row-span-2 lg:max-h-[calc(100dvh-7rem)] lg:self-start lg:overflow-y-auto lg:pb-4">
            <TableOfContents sections={sections} />
          </div>

          <div className="min-w-0 3xl:mx-auto 3xl:w-full 3xl:max-w-[42rem]">
            {inEnglish ? (
              <p className="mb-8 rounded-[var(--radius-card)] border border-turmeric/25 bg-turmeric-soft p-5 leading-relaxed text-ink">
                {say("This page is in English only, because the English text is the one that counts in law.")}
              </p>
            ) : null}
            <article lang={inEnglish ? "en" : undefined} className="legal-prose [&_a]:[overflow-wrap:anywhere] [&_code]:[overflow-wrap:anywhere] [&_h2]:scroll-mt-24 lg:[&_h2]:scroll-mt-28">
              {children}
            </article>
            {after}
          </div>

          <aside
            aria-label={say("Related pages")}
            className="space-y-6 border-t border-tint/10 pt-8 lg:col-start-2 2xl:sticky 2xl:top-24 2xl:col-start-3 2xl:row-start-1 2xl:self-start 2xl:border-t-0 2xl:pt-0"
          >
            <div className="rounded-[var(--radius-card)] border border-tint/10 bg-paper p-5 sm:p-6">
              <h2 className="font-display text-[1.2rem] font-semibold leading-tight text-ink">{say("Related pages")}</h2>
              <ul className="mt-3 divide-y divide-line">
                {related.map((p) => (
                  <li key={p.href}>
                    <Link href={p.href} className="group block rounded-md py-3 focus-visible:outline-gold-ink">
                      <span className="font-semibold text-ink decoration-turmeric decoration-2 underline-offset-4 group-hover:underline">
                        {say(p.label)}
                      </span>
                      <span className="mt-0.5 block text-[0.95rem] text-ink-soft">{say(p.note)}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
            <div className="rounded-[var(--radius-card)] border border-turmeric/25 bg-turmeric-soft p-5 sm:p-6">
              <h2 className="font-display text-[1.2rem] font-semibold leading-tight text-ink">{say("Questions or a complaint?")}</h2>
              <p className="mt-2 text-[0.95rem] leading-relaxed text-ink-soft">
                {say("Email Gowtham Ram M, who built and runs the site. Messages go straight to him.")}
              </p>
              <a
                href="mailto:gowthamm161@gmail.com"
                className="mt-3 inline-flex min-h-11 items-center gap-2 rounded-md font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 [overflow-wrap:anywhere] hover:decoration-ink focus-visible:outline-gold-ink"
              >
                <Mail className="size-4 shrink-0 text-ink-soft" aria-hidden />
                gowthamm161@gmail.com
              </a>
            </div>
          </aside>
        </div>
      </div>
    </main>
  );
}
