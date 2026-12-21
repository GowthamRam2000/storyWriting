import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";

// Mirrors the About page wording; make no human-review claims here (the Terms disclaim editorial control).
const STEPS = [
  {
    title: "Drafted from a historical brief",
    body: "An AI model writes the story from a brief: the empire, the period, a real place and the work people did there. The characters are invented.",
  },
  {
    title: "Challenged before it goes further",
    body: "Automated checks and a separate AI editor look for contradictions, modern language and endings that feel unearned. Weak spots get repaired and checked again.",
  },
  {
    title: "Published only if it passes",
    body: "Stories that pass the checks go on the shelf; ones that fail are repaired or dropped. The characters and many events are imagined, so read every story as fiction.",
  },
];

export function HowItsMade() {
  return (
    <section
      aria-labelledby="how-heading"
      className="film-grain relative overflow-hidden border-y border-line bg-indigo py-16 md:py-24 3xl:py-32"
    >
      <div
        className="pointer-events-none absolute -right-[10%] top-1/2 size-[60%] -translate-y-1/2 rounded-full bg-turmeric/[0.07] blur-[140px]"
        aria-hidden
      />
      <div className="page-shell relative grid gap-12 px-4 sm:px-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2.2fr)] lg:gap-16 3xl:gap-24">
        <div>
          <p className="hud-label text-turmeric">Behind the shelf</p>
          <h2 id="how-heading" className="mt-3 text-display-2 text-ink">
            How a story is made
          </h2>
          <p className="mt-4 max-w-[46ch] text-[1.0625rem] leading-relaxed text-ink-soft">
            These are works of fiction set in real history, not textbooks. Every story goes through the same three
            steps before it reaches the library.
          </p>
          <Link href="/about/" className={buttonVariants({ variant: "outline", size: "md", className: "mt-7" })}>
            Read how it works
            <ArrowRight className="size-4" aria-hidden />
          </Link>
        </div>

        {/* A quest line: three stages joined by a track that fills with gold toward the last. */}
        <ol className="relative grid gap-5 md:grid-cols-3 md:gap-6 3xl:gap-8">
          <span
            className="absolute left-[1.375rem] top-6 bottom-6 w-px bg-[linear-gradient(180deg,#F2B441,rgba(242,180,65,0.15))] md:inset-x-6 md:bottom-auto md:left-6 md:top-[1.375rem] md:h-px md:w-auto md:bg-[linear-gradient(90deg,rgba(242,180,65,0.15),#F2B441)]"
            aria-hidden
          />
          {STEPS.map((step, i) => (
            <li key={step.title} className="relative flex gap-5 md:flex-col md:gap-0">
              <span
                className="relative z-10 grid size-11 shrink-0 place-items-center rounded-full border border-turmeric/60 bg-indigo-night font-sans text-[0.95rem] font-bold tabular-nums text-turmeric shadow-[0_0_0_6px_var(--color-indigo)]"
                aria-hidden
              >
                {String(i + 1).padStart(2, "0")}
              </span>
              <div className="min-w-0 flex-1 rounded-[var(--radius-card)] border border-white/10 bg-paper/70 p-5 backdrop-blur-sm md:mt-6 md:p-6 3xl:p-8">
                <h3 className="font-display text-[1.4rem] font-semibold leading-[1.15] tracking-[-0.01em] text-ink 3xl:text-[1.6rem]">
                  <span className="sr-only">Step {i + 1}: </span>
                  {step.title}
                </h3>
                <p className="mt-2.5 max-w-[48ch] text-[1.0625rem] leading-relaxed text-ink-soft">{step.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
