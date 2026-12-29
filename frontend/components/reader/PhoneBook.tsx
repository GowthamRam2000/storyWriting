"use client";

import { useEffect, useLayoutEffect, useMemo, useRef, useState, type PointerEvent, type ReactNode, type RefObject } from "react";
import { animate, motion, useMotionValue, useTransform, type AnimationPlaybackControls, type MotionValue } from "framer-motion";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { LivePainting } from "@/components/fx/LivePainting";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { LookChip, type Looking } from "@/components/reader/LookInside";
import { OrnamentRule } from "@/components/reader/PageOrnament";
import { CHROME, FONT_SIZE_CLASS, LINE_HEIGHT_CLASS, faceClass, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { StoryArt } from "@/components/reader/Stage";
import { buttonVariants } from "@/components/ui/button";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import type { TextPrefs, Theme } from "@/stores/readerStore";
import type { Page, Story } from "@/types";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/** Just past edge-on, so a turned leaf is gone before it is taken away. */
const LIFT_DEG = 94;
const EASE = [0.32, 0.72, 0.24, 1] as const;
/** A finger has to mean it: this far sideways before the leaf lifts. */
const SLACK = 10;
/** Safari keeps this strip for its own back swipe. */
const EDGE = 22;

type Turn = { from: number; to: number; dir: 1 | -1 };

/**
 * The story on a phone: one leaf at a time, hinged on the left edge of the
 * glass. A thumb pulled sideways lifts the leaf and the next part is already
 * lying under it. A part with a painting opens on it, edge to edge, and the
 * words come up over it as they are scrolled.
 */
export function PhoneBook({
  story,
  pages,
  page,
  t,
  theme,
  prefs,
  color,
  still,
  barsAway,
  onPull,
  onPrev,
  onNext,
  onLook,
  onScene,
  listen,
  settings,
  onAsk,
  qaOpen,
  qaLauncherRef,
}: {
  story: Story;
  pages: Page[];
  page: number;
  t: ReaderThemeTokens;
  theme: Theme;
  prefs: TextPrefs;
  color?: string;
  still: boolean;
  barsAway: boolean;
  /** A leaf was turned by hand: to this part, or off the end of the story. */
  onPull: (dir: 1 | -1, page: number | null) => void;
  onPrev: () => void;
  onNext: () => void;
  onLook: (picture: Looking) => void;
  /** Whether a painting stands behind the top bar. */
  onScene: (over: boolean) => void;
  listen: ReactNode;
  settings: ReactNode;
  onAsk: () => void;
  qaOpen: boolean;
  qaLauncherRef: RefObject<HTMLButtonElement | null>;
}) {
  const say = useSay();
  const box = useRef<HTMLDivElement>(null);
  const [shown, setShown] = useState(page);
  const [turn, setTurn] = useState<Turn | null>(null);
  /** How far the leaf has gone, 0 to 1. */
  const gone = useMotionValue(0);
  const playing = useRef<AnimationPlaybackControls | null>(null);
  const pull = useRef<{ id: number; x: number; y: number; at: number; far: number; lifted: Turn | null } | null>(null);
  const isLast = page >= pages.length - 1;

  const settle = (to: number) => {
    playing.current = null;
    setShown(to);
    setTurn(null);
  };

  // Turned by a button, a key or the voice.
  useLayoutEffect(() => {
    if (page === shown || (pull.current?.lifted && pull.current.lifted.to === page)) return;
    if (playing.current) {
      playing.current.stop();
      playing.current = null;
    }
    if (still) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- the turn is a response to the page changing
      settle(page);
      return;
    }
    const next: Turn = { from: shown, to: page, dir: page > shown ? 1 : -1 };
    gone.set(0);
    setTurn(next);
    playing.current = animate(gone, 1, { duration: 0.62, ease: EASE, onComplete: () => settle(page) });
    // eslint-disable-next-line react-hooks/exhaustive-deps -- runs once for each change of page
  }, [page]);
  useEffect(() => () => playing.current?.stop(), []);

  const down = (e: PointerEvent) => {
    if (still || e.pointerType === "mouse" || playing.current || turn || !e.isPrimary || e.clientX < EDGE) return;
    if ((e.target as HTMLElement).closest("nav, [data-look]")) return;
    pull.current = { id: e.pointerId, x: e.clientX, y: e.clientY, at: e.timeStamp, far: 0, lifted: null };
  };
  const move = (e: PointerEvent) => {
    const held = pull.current;
    if (!held || held.id !== e.pointerId) return;
    const dx = e.clientX - held.x;
    if (!held.lifted) {
      if (Math.abs(dx) < SLACK || Math.abs(dx) < Math.abs(e.clientY - held.y) * 1.4) return;
      // A finger that is choosing words is not turning the page.
      if (window.getSelection()?.toString()) {
        pull.current = null;
        return;
      }
      const dir = dx < 0 ? 1 : -1;
      held.lifted = { from: shown, to: shown + dir, dir };
      held.x = e.clientX;
      box.current?.setPointerCapture(e.pointerId);
      gone.set(0);
      setTurn(held.lifted);
      return;
    }
    const wide = box.current?.clientWidth || 1;
    held.far = Math.min(1, Math.max(0, (-dx * held.lifted.dir) / (wide * 0.92)));
    gone.set(held.far);
  };
  const up = (e: PointerEvent) => {
    const held = pull.current;
    if (!held || held.id !== e.pointerId) return;
    const { lifted, far } = held;
    if (!lifted) {
      pull.current = null;
      return;
    }
    const speed = far / Math.max(1, e.timeStamp - held.at);
    const goes = e.type === "pointerup" && (far > 0.34 || (far > 0.06 && speed > 0.0011));
    const rest = goes ? 1 - far : far;
    playing.current = animate(gone, goes ? 1 : 0, {
      duration: Math.max(0.16, rest * 0.5),
      ease: EASE,
      onComplete: () => {
        const inside = lifted.to >= 0 && lifted.to < pages.length;
        if (!goes) settle(lifted.from);
        else if (inside) {
          settle(lifted.to);
          onPull(lifted.dir, lifted.to);
        } else {
          playing.current = null;
          onPull(lifted.dir, null);
        }
        pull.current = null;
      },
    });
  };

  const leaf = (i: number, role: "flat" | "under" | "turning") => {
    const data = pages[i];
    if (!data) return null;
    return (
      <Leaf
        key={i}
        role={role}
        dir={turn?.dir ?? 1}
        gone={gone}
        current={i === (turn ? turn.to : shown) || (turn !== null && !pages[turn.to])}
        story={story}
        page={data}
        number={i + 1}
        total={pages.length}
        t={t}
        theme={theme}
        prefs={prefs}
        color={color}
        still={still}
        onLook={onLook}
        onScene={onScene}
      />
    );
  };

  return (
    <div
      ref={box}
      className={cn("relative h-full overflow-hidden", t.ground)}
      onPointerDown={down}
      onPointerMove={move}
      onPointerUp={up}
      onPointerCancel={up}
    >
      {/* Keyed leaves in one list, so the one underneath keeps its place on the page when it becomes the only one. */}
      {turn
        ? turn.dir === 1
          ? [leaf(turn.to, "under"), leaf(turn.from, "turning")]
          : [leaf(turn.from, "under"), leaf(turn.to, "turning")]
        : [leaf(shown, "flat")]}

      <nav
        aria-label={say("Page navigation")}
        className={cn(
          "absolute inset-x-3 bottom-[max(0.75rem,env(safe-area-inset-bottom))] z-20 flex items-center justify-between gap-1 rounded-[1.375rem] border p-1.5 font-sans shadow-float transition-[translate,opacity] duration-300 ease-page",
          CHROME.bar,
          "bg-indigo-night/92 light:bg-paper/95",
          barsAway && "translate-y-[calc(100%+2rem)] opacity-0 focus-within:translate-y-0 focus-within:opacity-100",
          "[&_:focus-visible]:outline-gold-ink!",
        )}
      >
        <button
          type="button"
          onClick={onPrev}
          className={cn(buttonVariants({ variant: "ghost", size: "icon" }), CHROME.ghost, "size-12 rounded-2xl [&_svg]:size-6")}
          aria-label={page === 0 ? say("Back to the title page") : say("Previous part")}
        >
          <ArrowLeft aria-hidden />
        </button>
        {listen}
        <button
          ref={qaLauncherRef}
          type="button"
          onClick={onAsk}
          aria-expanded={qaOpen}
          aria-haspopup="dialog"
          aria-label={say("Ask about this story")}
          className={cn("inline-flex h-12 items-center gap-2 rounded-full pl-1 pr-3.5 text-[1rem] [:lang(ta)_&]:pr-1 font-semibold", CHROME.ghost)}
        >
          <span className={cn("grid size-10 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
            <StoryOwl size={28} crown={false} pose="think" animate={false} />
          </span>
          <span className="[:lang(ta)_&]:sr-only">{say("Ask")}</span>
        </button>
        {settings}
        <button type="button" onClick={onNext} className={cn(buttonVariants({ variant: "primary", size: "md" }), "h-12 rounded-2xl px-4 max-[374px]:[&_svg]:hidden")}>
          {isLast ? say("Finish") : say("Next")}
          <ArrowRight aria-hidden />
        </button>
      </nav>
    </div>
  );
}

function Leaf({
  role,
  dir,
  gone,
  current,
  story,
  page,
  number,
  total,
  t,
  theme,
  prefs,
  color,
  still,
  onLook,
  onScene,
}: {
  role: "flat" | "under" | "turning";
  dir: 1 | -1;
  gone: MotionValue<number>;
  /** The part being read, or about to be. */
  current: boolean;
  story: Story;
  page: Page;
  number: number;
  total: number;
  t: ReaderThemeTokens;
  theme: Theme;
  prefs: TextPrefs;
  color?: string;
  still: boolean;
  onLook: (picture: Looking) => void;
  onScene: (over: boolean) => void;
}) {
  const say = useSay();
  const [lost, setLost] = useState(false);
  const src = lost ? null : page.imageUrl;
  const alt = page.imageDescription || say("Illustration for part {0}", number);
  // One object per page: React rewrites the markup whenever this changes identity,
  // which would drop the reader's selection and the read-aloud highlight.
  const html = useMemo(() => ({ __html: renderStoryMarkdown(page.content || "") }), [page.content]);
  const view = useRef<HTMLDivElement>(null);
  const art = useRef<HTMLDivElement>(null);
  const [near, setNear] = useState(true);
  const flat = role === "flat";

  // Going back, the leaf comes down from where it was turned to.
  const lifted = useTransform(gone, (g) => (role === "turning" ? (dir === 1 ? g : 1 - g) : 0));
  const transform = useTransform(lifted, (l) => (l ? `perspective(1500px) rotateY(${(-l * LIFT_DEG).toFixed(2)}deg)` : "none"));
  const shade = useTransform(gone, (g) => (role === "under" ? (dir === 1 ? 1 - g : g) * 0.5 : role === "turning" ? Math.sin((dir === 1 ? g : 1 - g) * Math.PI * 0.5) * 0.55 : 0));

  // The painting sinks back and dims a little as the words come up over it.
  const report = useRef(onScene);
  useEffect(() => {
    report.current = onScene;
  });
  useEffect(() => {
    const el = view.current;
    if (!el || !current) return;
    let raf = 0;
    const place = () => {
      raf = 0;
      const picture = art.current;
      const tall = picture?.clientHeight ?? 0;
      report.current(tall > 0 && el.scrollTop < tall - 96);
      if (!picture) return;
      const up = Math.min(1, el.scrollTop / tall);
      setNear(up < 0.8);
      if (still) return;
      const inner = picture.firstElementChild as HTMLElement;
      inner.style.transform = `translate3d(0, ${(up * -7).toFixed(2)}%, 0) scale(${(1 + up * 0.09).toFixed(4)})`;
      inner.style.opacity = String(1 - up * 0.55);
    };
    const onScroll = () => {
      raf ||= requestAnimationFrame(place);
    };
    place();
    el.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      cancelAnimationFrame(raf);
      el.removeEventListener("scroll", onScroll);
    };
  }, [current, still, src]);

  return (
    <motion.article
      aria-label={say("Part {0} of {1}", number, total)}
      aria-hidden={!current || undefined}
      inert={!current}
      style={{ transform, transformOrigin: "0% 50%", zIndex: role === "turning" ? 2 : 1 }}
      className={cn("absolute inset-0 overflow-hidden [backface-visibility:hidden]", role === "turning" && "will-change-transform", t.page, t.text, t.focus, faceClass(prefs), FONT_SIZE_CLASS[prefs.fontSize])}
    >
      <div
        ref={view}
        data-prose-view={current ? "" : undefined}
        // Focusable, so the arrow keys can scroll it.
        tabIndex={0}
        role="group"
        aria-label={say("Story text")}
        className="relative h-full touch-pan-y overflow-y-auto overscroll-y-none outline-none scrollbar-none"
      >
        {src ? (
          <div ref={art} className="sticky top-0 aspect-[3/4] max-h-[68svh] w-full overflow-hidden bg-indigo-night">
            <div className="absolute inset-0">
              <span data-travel-plate="" className="absolute inset-0" aria-hidden />
              <StoryArt src={src} alt={alt} sizes="100vw" priority={current} className="object-cover object-[50%_25%]" onError={() => setLost(true)} />
              {still ? null : <LivePainting src={src} awake={flat && near} />}
            </div>
            <div className="pointer-events-none absolute inset-x-0 top-0 h-28 bg-[linear-gradient(180deg,rgb(7_10_31/0.72),transparent)]" aria-hidden />
          </div>
        ) : null}
        <div className={cn("relative", src ? "-mt-24" : "pt-[5.25rem]")}>
          {src ? (
            <>
              {/* The paper starts as a mist over the foot of the painting. */}
              <div className={cn("pointer-events-none h-24 [mask-image:linear-gradient(transparent,#000)]", t.page)} aria-hidden />
              <span data-look="" className="absolute -top-8 right-4 font-sans">
                <LookChip
                  onClick={(e) => {
                    e.stopPropagation();
                    onLook({ src, alt, from: art.current!.getBoundingClientRect() });
                  }}
                />
              </span>
            </>
          ) : null}
          <div className={cn("px-[1.375rem] pb-32", t.page)}>
            <div
              data-prose={current ? "" : undefined}
              className={cn("reader-story-prose", number === 1 && "reader-story-prose--opening", LINE_HEIGHT_CLASS[prefs.lineHeight])}
              dangerouslySetInnerHTML={html}
            />
            {theme === "contrast" ? null : <OrnamentRule empireId={story.empireId} color={color} onDark={t.onDark} />}
          </div>
        </div>
      </div>
      {flat ? null : (
        <motion.div
          aria-hidden
          style={{ opacity: shade }}
          className={cn("pointer-events-none absolute inset-0 z-10", role === "under" ? "bg-[linear-gradient(90deg,#000,rgb(0_0_0/0.35)_60%,transparent)]" : "bg-[linear-gradient(270deg,rgb(0_0_0/0.85),rgb(0_0_0/0.2)_45%,rgb(0_0_0/0.5))]")}
        />
      )}
    </motion.article>
  );
}

/**
 * The top bar over the story. One lamp-lit stroke for each part: those behind
 * are full, and the one being read fills as its words go by.
 */
export function PhoneTrail({ page, total }: { page: number; total: number }) {
  return (
      <div className="mx-4 flex gap-1 pb-2" aria-hidden>
        {Array.from({ length: total }, (_, i) => (
          <span key={i} className="h-[3px] flex-1 overflow-hidden rounded-full bg-current/25">
            <span
              className="block h-full origin-left rounded-full bg-turmeric light:bg-gold-ink"
              style={{ transform: i < page ? "none" : i === page ? "scaleX(max(0.08, var(--read, 0)))" : "scaleX(0)" }}
            />
          </span>
        ))}
      </div>
  );
}
