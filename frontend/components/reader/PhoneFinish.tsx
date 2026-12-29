"use client";

import { useEffect, useRef, useState, type PointerEvent } from "react";
import Link from "next/link";
import { ArrowLeft, RotateCcw } from "lucide-react";
import { WonCard } from "@/components/stories/PaintedCard";
import { StoryArt } from "@/components/reader/Stage";
import type { ReaderViewProps } from "@/components/reader/ReaderViews";
import { buttonVariants } from "@/components/ui/button";
import { api, getCachedEmpireDetail } from "@/lib/api";
import { buzz } from "@/lib/buzz";
import { SEATS } from "@/lib/geo";
import { useReaderStore } from "@/stores/readerStore";
import type { Story } from "@/types";
import { cn } from "@/lib/utils";
import { useSay, useTitled } from "@/stores/languageStore";

/** The finger only has to come this close to the wick. */
const CATCH = 62;
const SPARKS = 70;

/**
 * The end of a story on a phone. The painting has gone dark and the reader's
 * finger carries the only light, until it reaches the lamp: then the colours
 * come back from there outwards, and the story's card is theirs. A tap on the
 * button does the same, and a story finished before is already lit.
 */
export function PhoneFinish({ story, empireName, empireHref, empireArt, still, fresh, onReadAgain, onBack }: ReaderViewProps & { still: boolean; fresh: boolean; onReadAgain: () => void; onBack: () => void }) {
  const say = useSay();
  const titled = useTitled();
  const src = [...(story.pages || [])].reverse().find((p) => p.imageUrl)?.imageUrl || empireArt || null;
  const finished = useReaderStore((s) => s.finishedStories);
  const [shelf, setShelf] = useState<Story[]>(() => getCachedEmpireDetail(story.empireId)?.stories ?? []);
  useEffect(() => {
    // Opened from a link, the story's neighbours have not been fetched yet.
    if (shelf.length) return;
    let live = true;
    void api
      .getEmpire(story.empireId, true)
      .then((detail) => live && setShelf(detail.stories ?? []))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [shelf.length, story.empireId]);
  const count = shelf.filter((s) => s.id === story.id || finished.includes(s.id)).length;
  const at = shelf.findIndex((s) => s.id === story.id);
  const next = [...shelf.slice(at + 1), ...shelf.slice(0, Math.max(0, at))].find((s) => !finished.includes(s.id)) ?? null;
  const place = SEATS[story.empireId]?.place ?? empireName;

  const [lit, setLit] = useState(!fresh || still);
  const [held, setHeld] = useState(false);
  const [lost, setLost] = useState(false);
  const stage = useRef<HTMLElement>(null);
  const lamp = useRef<HTMLSpanElement>(null);
  const [wick, setWick] = useState({ x: 200, y: 330 });
  const heading = useRef<HTMLHeadingElement>(null);

  const light = () => {
    if (lit) return;
    const box = lamp.current!.getBoundingClientRect();
    const host = stage.current!.getBoundingClientRect();
    setWick({ x: box.left - host.left + box.width / 2, y: box.top - host.top + box.height * 0.42 });
    setLit(true);
    buzz([18, 60, 30]);
  };
  useEffect(() => {
    // The button that was pressed has gone; say what came instead.
    if (lit && fresh) heading.current?.focus({ preventScroll: true });
  }, [lit, fresh]);

  const carry = (e: PointerEvent) => {
    if (lit || !stage.current || !lamp.current) return;
    const host = stage.current.getBoundingClientRect();
    const [x, y] = [e.clientX - host.left, e.clientY - host.top];
    stage.current.style.setProperty("--fx", `${x}px`);
    stage.current.style.setProperty("--fy", `${y}px`);
    setHeld(true);
    const box = lamp.current.getBoundingClientRect();
    if (Math.hypot(e.clientX - (box.left + box.width / 2), e.clientY - 26 - (box.top + box.height * 0.42)) < CATCH) light();
  };

  const picture = () => (src && !lost ? <StoryArt src={src} alt="" sizes="100vw" priority onError={() => setLost(true)} className="object-cover object-[50%_25%]" /> : null);

  return (
    <article
      ref={stage}
      aria-labelledby="reader-finished"
      className="over-art on-dark relative h-full overflow-hidden bg-[#03040C] text-ink"
      style={{ "--fx": "50%", "--fy": "66%" } as React.CSSProperties}
    >
      {/* The painting as ink in the dark, and again in colour wherever there is light. */}
      <div className="absolute inset-0 brightness-[0.2] grayscale" aria-hidden>
        {picture()}
      </div>
      {/* One layer throughout, so nothing has to be decoded at the moment the lamp catches. */}
      <div
        className={cn("absolute inset-0", !lit ? "finger-light" : fresh && !still && "animate-[lamp-spread_1500ms_var(--ease-page)_both]")}
        style={{ "--wx": `${wick.x}px`, "--wy": `${wick.y}px` } as React.CSSProperties}
        aria-hidden
      >
        {picture()}
        {lit ? <div className="absolute inset-0 bg-[linear-gradient(180deg,rgb(7_10_31/0.55),rgb(7_10_31/0.5)_30%,rgb(7_10_31/0.93)_66%,rgb(7_10_31/0.97))]" /> : null}
      </div>
      {lit && fresh && !still ? <Sparks at={wick} /> : null}

      {lit ? (
        <div className="relative z-10 flex h-full flex-col overflow-y-auto scrollbar-none">
          <div className="mx-auto mt-auto flex w-full max-w-[26rem] flex-col items-center px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-16 text-center">
            <WonCard story={story} still={still || !fresh} className="aspect-[3/4] w-[min(56vw,30svh)] shrink-0" />
            <h1 ref={heading} tabIndex={-1} id="reader-finished" className="mt-6 font-title text-[clamp(2.25rem,10.5vw,3rem)] leading-none outline-none">
              {say("This lamp is yours")}
            </h1>
            <p className="mt-3 max-w-[32ch] font-display text-[1.1875rem] leading-snug text-pretty">
              {shelf.length
                ? count === shelf.length
                  ? say("You have finished every story from {0}.", place)
                  : count === 1
                    ? say("Your first of {0} stories from {1}.", shelf.length, place)
                    : say("You have finished {0} of {1} stories from {2}.", count, shelf.length, place)
                : say("You finished {0}.", story.title)}
            </p>
            <div className="mt-6 grid w-full gap-3">
              <Link href={empireHref} className={cn(buttonVariants({ variant: "primary", size: "lg" }), "w-full")}>
                {say("Back to {0}", place)}
              </Link>
              {next ? (
                <Link
                  href={`/empires/${story.empireId}/story/${next.id}/`}
                  className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "h-auto min-h-14 w-full whitespace-normal bg-indigo-night/60 py-3")}
                >
                  {say("Next: {0}", titled(next).title)}
                </Link>
              ) : null}
              <div className="flex justify-center gap-2 text-[1rem] font-semibold">
                <button type="button" onClick={onBack} className="inline-flex min-h-11 items-center gap-2 px-3">
                  <ArrowLeft className="size-5" aria-hidden />
                  {say("Last part")}
                </button>
                <button type="button" onClick={onReadAgain} className="inline-flex min-h-11 items-center gap-2 px-3">
                  <RotateCcw className="size-5" aria-hidden />
                  {say("Read it again")}
                </button>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="absolute inset-0 z-10 touch-none select-none" onPointerDown={carry} onPointerMove={(e) => (e.pointerType === "mouse" || held ? carry(e) : undefined)} onPointerUp={() => setHeld(false)} onPointerCancel={() => setHeld(false)}>
          <span ref={lamp} className="absolute left-1/2 top-[30%] block size-36 -translate-x-1/2 text-[#B8682C]" aria-hidden>
            <svg viewBox="0 0 24 24" className="size-full overflow-visible">
              <path d="M12 14.500V11.500" stroke="#E9D9B4" strokeWidth="0.900" strokeLinecap="round" />
              <path d="M3 14.500h18c-.5 4-4 6-9 6s-8.500-2-9-6Z" fill="currentColor" />
              <path d="M3 14.500h18c-.1.700-.3 1.400-.7 2H3.700c-.4-.600-.6-1.300-.7-2Z" fill="#DE9C62" />
            </svg>
          </span>
          <span className={cn("finger-flame", !held && "motion-safe:animate-[flame-sway_2.600s_ease-in-out_2]")} aria-hidden>
            <svg viewBox="0 0 24 40" className="size-full overflow-visible">
              <path d="M12 38C2 32 2 20 12 2c10 18 10 30 0 36Z" fill="#FF8A1F" />
              <path d="M12 37C6 33 6 25 12 13c6 12 6 20 0 24Z" fill="#FFE08A" />
            </svg>
          </span>
          <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-[linear-gradient(0deg,#03040C_60%,transparent)] px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-24 text-center">
            <h1 id="reader-finished" className="font-title text-[2rem] leading-[1.05]">
              {say("Bring the flame to the lamp")}
            </h1>
            <p className="mx-auto mt-2 max-w-[30ch] text-[1.0625rem] leading-snug text-ink-soft">{say("{0} is over. Your finger carries the light.", story.title)}</p>
            <button
              type="button"
              onPointerDown={(e) => e.stopPropagation()}
              onClick={light}
              className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "pointer-events-auto mt-5 w-full bg-indigo-night/60")}
            >
              {say("Light it for me")}
            </button>
          </div>
        </div>
      )}
    </article>
  );
}

/** What flies up when the oil catches. */
function Sparks({ at }: { at: { x: number; y: number } }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current;
    const pen = canvas?.getContext("2d");
    if (!canvas || !pen) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const [w, h] = [canvas.clientWidth, canvas.clientHeight];
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    pen.scale(dpr, dpr);
    pen.globalCompositeOperation = "lighter";
    const sparks = Array.from({ length: SPARKS }, () => {
      const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.4;
      const v = 90 + Math.random() * 330;
      return { x: at.x, y: at.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 0.8 + Math.random() * 1.3, size: 1 + Math.random() * 2.2 };
    });
    let raf = 0;
    let last = 0;
    const from = performance.now();
    const frame = (now: number) => {
      const dt = last ? Math.min(0.05, (now - last) / 1000) : 0;
      last = now;
      const t = (now - from) / 1000;
      pen.clearRect(0, 0, w, h);
      let alive = false;
      for (const s of sparks) {
        const left = 1 - t / s.life;
        if (left <= 0) continue;
        alive = true;
        s.vx *= Math.exp(-dt * 1.4);
        s.vy = s.vy * Math.exp(-dt * 1.4) - 26 * dt;
        s.x += s.vx * dt;
        s.y += s.vy * dt;
        pen.fillStyle = `rgb(255 ${Math.round(130 + 100 * left)} ${Math.round(40 + 90 * left)} / ${left})`;
        pen.beginPath();
        pen.arc(s.x, s.y, s.size * (0.5 + left * 0.5), 0, 7);
        pen.fill();
      }
      if (alive) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [at]);
  return <canvas ref={ref} aria-hidden className="pointer-events-none absolute inset-0 z-[5] size-full" />;
}
