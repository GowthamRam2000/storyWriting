import Link from "next/link";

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
    <section aria-labelledby="how-heading" className="border-t border-line py-16 md:py-24">
      <div className="page-shell grid gap-10 px-4 sm:px-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2.2fr)] lg:gap-16 3xl:gap-24">
        <div>
          <h2 id="how-heading" className="text-display-2 text-ink">
            How a story is made
          </h2>
          <p className="mt-4 max-w-[46ch] text-[1.0625rem] leading-relaxed text-ink-soft">
            These are works of fiction set in real history, not textbooks. Every story goes through the same three
            steps before it reaches the library.
          </p>
          <Link
            href="/about/"
            className="mt-6 inline-flex min-h-11 items-center rounded text-[1.0625rem] font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink"
          >
            Read how it works
          </Link>
        </div>

        <ol className="grid gap-6 md:grid-cols-3 md:gap-8">
          {STEPS.map((step, i) => (
            <li key={step.title} className="flex flex-col border-t-4 border-indigo pt-5">
              <span className="font-display text-[3rem] font-bold leading-none text-indigo 3xl:text-[3.75rem]" aria-hidden>
                {i + 1}
              </span>
              <h3 className="mt-4 font-display text-[1.4rem] font-semibold leading-[1.15] tracking-[-0.01em] text-ink 3xl:text-[1.6rem]">
                <span className="sr-only">Step {i + 1}: </span>
                {step.title}
              </h3>
              <p className="mt-2.5 max-w-[48ch] text-[1.0625rem] leading-relaxed text-ink-soft">{step.body}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
