import Image from "next/image";
import { cn } from "@/lib/utils";

/**
 * Full-height indigo band for system pages (404, errors): a plain headline,
 * one sentence saying what to do, and the actions. On wide screens a row of
 * temple niches sits beside it, the middle one empty: the page that isn't here.
 */
export function StatusBand({
  title,
  children,
  actions,
  className,
}: {
  title: string;
  children: React.ReactNode;
  actions: React.ReactNode;
  className?: string;
}) {
  return (
    <main className={cn("on-dark flex min-h-[min(46rem,calc(100dvh-4rem))] flex-col bg-indigo text-on-dark", className)}>
      <div className="page-shell grid flex-1 items-center gap-12 px-4 py-16 sm:px-6 md:py-24 lg:grid-cols-[minmax(0,1fr)_auto] 2xl:gap-24">
        <div className="max-w-[48rem]">
          <h1 className="text-display-2 text-on-dark">{title}</h1>
          <div className="mt-5 max-w-[56ch] text-lg leading-relaxed text-on-dark-soft md:text-xl">{children}</div>
          <div className="mt-9 flex flex-col gap-3 min-[420px]:flex-row min-[420px]:flex-wrap">{actions}</div>
        </div>
        <EmptyNiches />
      </div>
    </main>
  );
}

function EmptyNiches() {
  const frame = "arch relative aspect-[4/5] w-36 overflow-hidden xl:w-44 2xl:w-52 3xl:w-60 4xl:w-72";
  return (
    <div className="hidden items-end gap-4 lg:flex xl:gap-5" aria-hidden>
      <div className={cn(frame, "bg-indigo-raised")}>
        <Image src="/images/empires/hoysala-empire.jpg" alt="" fill sizes="288px" className="object-cover opacity-70" />
      </div>
      <div className={cn(frame, "mb-10 border-2 border-dashed border-on-dark-soft/40 bg-indigo-night/40")} />
      <div className={cn(frame, "bg-indigo-raised")}>
        <Image src="/images/empires/pallava-empire.jpg" alt="" fill sizes="288px" className="object-cover opacity-70" />
      </div>
    </div>
  );
}
