import Link from "next/link";
import { Mail } from "lucide-react";
import { cn } from "@/lib/utils";
import { TableOfContents, type TocSection } from "@/components/legal/TableOfContents";

const PAGES = [
  { href: "/about/", label: "How the stories are made", note: "How they're written and checked" },
  { href: "/disclaimer/", label: "Disclaimer", note: "What these stories are, and are not" },
  { href: "/terms/", label: "Terms & Conditions", note: "Rules for using the site" },
  { href: "/privacy/", label: "Privacy Policy", note: "How your data is handled" },
];

/**
 * Shared layout for About and the legal pages: an indigo title band, then a
 * sticky "On this page" list beside the prose (68ch at most). On wide screens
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
  intro,
  after,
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
  /** Optional full-width block between the band and the prose. */
  intro?: React.ReactNode;
  /** Optional block under the prose, outside .legal-prose (for buttons). */
  after?: React.ReactNode;
  children: React.ReactNode;
}) {
  const related = PAGES.filter((p) => p.href !== current);

  return (
    <main className="flex-1">
      <header className="on-dark bg-indigo text-on-dark">
        <div
          className={cn(
            "page-shell px-4 py-12 sm:px-6 md:py-16 lg:py-20",
            art && "grid items-center gap-10 lg:grid-cols-[minmax(0,1fr)_auto] 2xl:gap-20",
          )}
        >
          <div className="max-w-[46rem]">
            <h1 className="text-display-2 text-on-dark">{title}</h1>
            <p className="mt-4 max-w-[58ch] text-lg leading-relaxed text-on-dark-soft md:text-xl">{description}</p>
            {updated ? <p className="mt-5 text-[0.95rem] text-on-dark-soft">Last updated {updated}</p> : null}
          </div>
          {art}
        </div>
        <div className="blockprint-edge" aria-hidden />
      </header>

      {intro}

      <div className="page-shell px-4 py-10 sm:px-6 md:py-16">
        <div className="grid gap-8 lg:grid-cols-[14rem_minmax(0,68ch)] lg:gap-12 xl:gap-16 2xl:max-w-[110rem] 2xl:grid-cols-[15rem_minmax(0,68ch)_minmax(17rem,24rem)] 2xl:justify-between 3xl:max-w-none 3xl:grid-cols-[16rem_minmax(0,1fr)_minmax(18rem,26rem)] 4xl:grid-cols-[18rem_minmax(0,1fr)_28rem]">
          <div className="lg:sticky lg:top-24 lg:row-span-2 lg:max-h-[calc(100dvh-7rem)] lg:self-start lg:overflow-y-auto lg:pb-4">
            <TableOfContents sections={sections} />
          </div>

          <div className="min-w-0 3xl:mx-auto 3xl:w-full 3xl:max-w-[42rem]">
            <article className="legal-prose [&_a]:[overflow-wrap:anywhere] [&_code]:[overflow-wrap:anywhere] [&_h2]:scroll-mt-24 lg:[&_h2]:scroll-mt-28">
              {children}
            </article>
            {after}
          </div>

          <aside
            aria-label="Related pages"
            className="space-y-6 border-t border-line pt-8 lg:col-start-2 2xl:sticky 2xl:top-24 2xl:col-start-3 2xl:row-start-1 2xl:self-start 2xl:border-t-0 2xl:pt-0"
          >
            <div className="rounded-[var(--radius-card)] border border-line bg-paper p-5 sm:p-6">
              <h2 className="font-sans text-base font-semibold text-ink">Related pages</h2>
              <ul className="mt-3 divide-y divide-line">
                {related.map((p) => (
                  <li key={p.href}>
                    <Link href={p.href} className="group block rounded-md py-3">
                      <span className="font-semibold text-ink decoration-turmeric decoration-2 underline-offset-4 group-hover:underline">
                        {p.label}
                      </span>
                      <span className="mt-0.5 block text-[0.95rem] text-ink-soft">{p.note}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
            <div className="rounded-[var(--radius-card)] bg-limewash-deep p-5 sm:p-6">
              <h2 className="font-sans text-base font-semibold text-ink">Questions or a complaint?</h2>
              <p className="mt-2 text-[0.95rem] leading-relaxed text-ink-soft">
                Email Gowtham Ram M, who built and runs the site. Messages go straight to him.
              </p>
              <a
                href="mailto:gowthamm161@gmail.com"
                className="mt-3 inline-flex min-h-11 items-center gap-2 rounded-md font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 [overflow-wrap:anywhere] hover:decoration-ink"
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
