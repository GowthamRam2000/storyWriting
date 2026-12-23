"use client";

import { useEffect, useImperativeHandle, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type Ref } from "react";
import type { Page, Story } from "@/types";
import type { TextPrefs } from "@/stores/readerStore";
import { BOOK_FONT_CLASS, LINE_HEIGHT_CLASS, READER_THEMES, faceClass, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { BookCover } from "@/components/reader/BookCover";
import { PageLeaf } from "@/components/reader/PageLeaf";
import { OrnamentRule, PageOrnament } from "@/components/reader/PageOrnament";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { StoryArt } from "@/components/reader/Stage";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import { inkOf, lightOf } from "@/lib/geo";
import { useTravelStore } from "@/stores/travelStore";
import { cn } from "@/lib/utils";

const TOP = 44;
const FOOT = 56;

/** Line spacing and letter size to try, as shares of the reader's own. Too little to notice, enough to save a page. */
const TIGHTER = [[1, 1], [0.96, 1], [0.92, 1], [0.9, 1], [0.9, 0.97], [0.9, 0.94]] as const;
const LEADING_MIN = 1.5;
/** Shares of the left column a portrait picture may be cut to, so the text can start beneath it. */
const ART_CUTS = [0.78, 0.72, 0.66, 0.6];

/** How one story page is set so that it fills its paper. */
type Layout = {
  spreads: number;
  /** Line height in px, when tighter than the reader's setting. */
  leading?: number;
  /** Letter size, as a share of the reader's setting. */
  size?: number;
  /** Share of the left column a portrait picture takes; whole page when absent. */
  art?: number;
  /** Paragraphs (from 1) that start a new page, to share a short ending across facing pages. */
  breaks?: number[];
  /** Room under the last line for the printer's mark. */
  tail?: boolean;
  /** The last right-hand page has no words at all, so it carries the empire's emblem. */
  bare?: boolean;
};

/**
 * Text a few lines too long used to spill onto a spread of its own and leave the
 * rest of it bare. In order of preference: set the text slightly closer, shorten the
 * picture and start beneath it, or share the ending between the last pages. `proof` is
 * a real page set out of sight, so every answer is what the reader's page will do.
 */
function fit(proof: HTMLElement, box: { w: number; h: number }, picture: "none" | "tall" | number, prefs: TextPrefs): Layout {
  const [spacer, prose] = proof.children as unknown as [HTMLElement, HTMLElement];
  const columnH = box.h - TOP - FOOT;
  const origin = proof.getBoundingClientRect();
  /** Pages from the start of the story page to a point in the text: 1.5 is halfway down the second. */
  const pageAt = (rect: DOMRect, y: number) => Math.floor((rect.left - origin.left) / (box.w / 2)) + Math.min(0.999, Math.max(0, (y - origin.top) / columnH));
  const wear = (c: { leading?: number; size?: number }, art: number) => {
    prose.style.lineHeight = c.leading ? `${c.leading}px` : "";
    prose.style.fontSize = c.size ? `${c.size}em` : "";
    spacer.style.height = `${art * columnH}px`;
  };
  const words = document.createRange();
  const end = () => {
    words.selectNodeContents(prose.lastElementChild ?? prose);
    const last = Array.from(words.getClientRects()).at(-1);
    return last ? pageAt(last, last.bottom) : 0;
  };

  const whole = picture === "none" ? 0 : picture === "tall" ? 1 : picture;
  wear({}, whole);
  const own = getComputedStyle(prose);
  const [line, letter] = [parseFloat(own.lineHeight), parseFloat(own.fontSize)];
  // Someone who asked for bigger letters or wide-set lines keeps exactly those.
  const steps = TIGHTER.filter(([k, size]) => (k === 1 || prefs.lineHeight !== "loose") && (size === 1 || prefs.fontSize === "sm" || prefs.fontSize === "md")).map(([k, size]) => ({
    leading: k === 1 ? undefined : Math.max(LEADING_MIN * letter, line * k) * size,
    size: size === 1 ? undefined : size,
  }));
  const cuts = picture === "tall" ? ART_CUTS : [];
  const tries = [...steps.map((step) => ({ step, art: whole })), ...steps.flatMap((step) => cuts.map((art) => ({ step, art })))];

  // As few spreads as the tightest setting allows, then the gentlest setting that keeps to them.
  wear(steps[steps.length - 1], cuts.at(-1) ?? whole);
  const spreads = Math.floor(end() / 2) + 1;
  const set = tries.find(({ step, art }) => {
    wear(step, art);
    return end() < spreads * 2;
  }) ?? { step: steps[steps.length - 1], art: cuts.at(-1) ?? whole };
  wear(set.step, set.art);

  const layout: Layout = { spreads, ...set.step, art: set.art === whole ? undefined : set.art };
  const before = spreads * 2 - 2;
  const stop = end();
  let foot = stop - (before + 1);
  if (stop - before < 1.35 && (spreads > 1 || picture === "none")) {
    // `from` may reach back into the spread before, when the ending alone has no paragraph to share.
    const starts = Array.from(prose.children, (el) => {
      const rect = el.getClientRects()[0];
      return rect ? pageAt(rect, rect.top) : 0;
    });
    let best = 0.12;
    const weigh = (score: number, breaks: number[], last: number) => {
      if (score <= best) return;
      best = score;
      layout.breaks = breaks;
      foot = last;
    };
    starts.forEach((at, k) => {
      if (k && at > before && at - before < 0.95 && stop - at < 0.95) weigh(Math.min(at - before, stop - at), [k + 1], stop - at);
    });
    if (best < 0.25 && spreads > 1) {
      starts.forEach((from, j) => {
        if (!j || from >= before || from < before - 0.65) return;
        starts.forEach((at, k) => {
          if (k > j && at - from < 0.95 && stop - at < 0.95) weigh(Math.min(from - (before - 1), at - from, stop - at), [j + 1, k + 1], stop - at);
        });
      });
    }
  }
  layout.bare = foot <= 0;
  layout.tail = foot > 0 && (1 - foot) * columnH > 130;
  return layout;
}

export interface BookHandle {
  /** Turns within the current story page. False when the turn belongs to the next or previous one. */
  turn: (dir: 1 | -1) => boolean;
  /** Turns to the spread holding this text, if it is not the one showing. */
  reach: (range: Range) => void;
  /** Shuts the book on one of its boards, then calls back. */
  close: (board: Board, then: () => void) => void;
}

export type Board = "front" | "back";

type Place = { page: number; spread: number };
type Turn = { from: Place & { spreads: number }; dir: 1 | -1; id: number };

/**
 * An open book for wide screens. Each story page is typeset across facing
 * pages with CSS columns, so nothing scrolls: the text always ends where the
 * paper does. A hidden copy of every page is measured first, to fit each to its paper. Turning lifts a real leaf, printed on both sides, over the
 * settled spread beneath; the copies on that leaf are hidden from assistive
 * tech and the live text is only ever in the document once.
 */
export function BookSpread({
  story,
  color,
  pages,
  page,
  t,
  prefs,
  reduceMotion,
  openAtEnd = false,
  openFrom = null,
  onOpened,
  onSpread,
  ref,
}: {
  story: Story;
  color?: string;
  pages: Page[];
  /** 0-based story page. */
  page: number;
  t: ReaderThemeTokens;
  prefs: TextPrefs;
  reduceMotion: boolean;
  /** Open on the last spread of the page. Read once, on mount. */
  openAtEnd?: boolean;
  /** The board to swing open first. Read once, on mount. */
  openFrom?: Board | null;
  onOpened?: () => void;
  /** Reports how far through the current story page the reader is, 0 to 1. */
  onSpread?: (fraction: number) => void;
  ref?: Ref<BookHandle>;
}) {
  const bookRef = useRef<HTMLDivElement>(null);
  const proseRef = useRef<HTMLDivElement>(null);
  const [box, setBox] = useState({ w: 0, h: 0 });
  const [spread, setSpread] = useState(0);
  const [spreads, setSpreads] = useState(1);
  const proofRef = useRef<HTMLDivElement>(null);
  const [layouts, setLayouts] = useState<Layout[]>([]);
  const [turning, setTurning] = useState<Turn | null>(null);
  const [failed, setFailed] = useState<ReadonlySet<string>>(() => new Set());
  // Story art is painted portrait; a landscape picture is noticed once it loads.
  const [wideArt, setWideArt] = useState<ReadonlySet<string>>(() => new Set());
  // Going back lands on the last spread, which is only known once measured.
  const landAtEnd = useRef(openAtEnd);
  const shown = useRef({ page, spread: 0, spreads: 1 });
  const turnId = useRef(0);
  const travelling = useTravelStore((s) => !!s.trip);
  const [cover, setCover] = useState<{ board: Board; then?: () => void } | null>(openFrom && !reduceMotion ? { board: openFrom } : null);

  // A new story page starts at its first spread, unless we arrived backwards.
  const [lastPage, setLastPage] = useState(page);
  if (page !== lastPage) {
    setLastPage(page);
    setSpread(0);
  }

  useLayoutEffect(() => {
    const el = bookRef.current;
    if (!el) return;
    const measure = () => setBox({ w: Math.floor(el.clientWidth / 2) * 2, h: el.clientHeight });
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const margin = Math.round(Math.min(92, Math.max(40, box.w * 0.043)));

  // Count spreads from where the last word fell. Re-run when webfonts land.
  const [fontsReady, setFontsReady] = useState(0);
  useEffect(() => {
    const landed = () => setFontsReady((n) => n + 1);
    document.fonts?.addEventListener("loadingdone", landed);
    return () => document.fonts?.removeEventListener("loadingdone", landed);
  }, []);
  useLayoutEffect(() => {
    const proofs = proofRef.current;
    if (!proofs || !box.w) return;
    setLayouts(
      Array.from(proofs.children, (el, i) => {
        const url = pages[i]?.imageUrl;
        const picture = !url || failed.has(url) ? "none" : wideArt.has(url) ? wideSpacer(box) / (box.h - TOP - FOOT) : "tall";
        return fit(el as HTMLElement, box, picture, prefs);
      }),
    );
  }, [pages, box, margin, prefs, fontsReady, failed, wideArt]);
  useLayoutEffect(() => {
    const prose = proseRef.current;
    if (!prose || !box.w) return;
    const words = document.createRange();
    words.selectNodeContents(prose.lastElementChild ?? prose);
    const last = Array.from(words.getClientRects()).at(-1);
    const count = last ? Math.max(1, Math.floor((last.left - prose.parentElement!.getBoundingClientRect().left) / box.w) + 1) : 1;
    setSpreads(count);
    if (landAtEnd.current) {
      landAtEnd.current = false;
      setSpread(count - 1);
    } else {
      setSpread((s) => Math.min(s, count - 1));
    }
  }, [page, box, margin, prefs, fontsReady, failed, wideArt, layouts]);

  useEffect(() => {
    shown.current = { page, spread, spreads };
    onSpread?.((spread + 1) / spreads);
  }, [page, spread, spreads, onSpread]);

  const markSize = (url: string, w: number, h: number) => {
    if (w > h) setWideArt((prev) => (prev.has(url) ? prev : new Set(prev).add(url)));
  };
  const markFailed = (url: string) => setFailed((prev) => new Set(prev).add(url));

  // The pictures either side are fetched and decoded early, so a turning leaf is printed from its first
  // frame, and a landscape one is known before its page is set.
  const early = useRef(new Map<string, HTMLImageElement>());
  useEffect(() => {
    for (const { imageUrl: url } of pages.slice(Math.max(0, page - 1), page + 3)) {
      if (!url || early.current.has(url)) continue;
      const img = new window.Image();
      early.current.set(url, img);
      img.src = url;
      img.decode().then(
        () => markSize(url, img.naturalWidth, img.naturalHeight),
        () => early.current.delete(url),
      );
    }
  }, [pages, page]);

  const opened = () => {
    setCover(null);
    onOpened?.();
  };

  const lift = (dir: 1 | -1) => {
    if (reduceMotion) return;
    turnId.current += 1;
    setTurning({ from: shown.current, dir, id: turnId.current });
  };

  useImperativeHandle(ref, () => ({
    close(board, then) {
      if (reduceMotion) then();
      else setCover({ board, then });
    },
    turn(dir) {
      // Shutting: nothing more to turn. Still opening: get on with it.
      if (cover?.then) return true;
      if (cover) opened();
      const next = spread + dir;
      if (next >= 0 && next < spreads) {
        lift(dir);
        setSpread(next);
        return true;
      }
      if (dir === 1 && page >= pages.length - 1) return false;
      if (dir === -1 && page === 0) return false;
      if (dir === -1) landAtEnd.current = true;
      lift(dir);
      return false;
    },
    reach(range) {
      const rect = range.getBoundingClientRect();
      const book = bookRef.current?.getBoundingClientRect();
      if (!book || !rect.height) return;
      const move = Math.floor((rect.left - book.left) / box.w);
      const next = Math.min(spreads - 1, Math.max(0, spread + move));
      if (next === spread) return;
      lift(next > spread ? 1 : -1);
      setSpread(next);
    },
  }));

  const typeset = { margin, box, prefs, t, pages, failed, wideArt, layouts, empireId: story.empireId, color, decorated: t !== READER_THEMES.contrast };
  const here: Place = { page, spread };
  const from = turning?.from;
  // A leaf carries everything printed on the page, the valley and the page number too: without
  // them the book flashed bare at the start of a turn and snapped back at the end.
  // Numbered as a bound book is: every sheet of paper counts, not the story's sections.
  const folio = (place: Place, count: number) => {
    const counts = pages.map((_, i) => (i === place.page ? count : i === page ? spreads : (layouts[i]?.spreads ?? 1)));
    const upTo = (n: number) => counts.slice(0, n).reduce((sum, c) => sum + c, 0);
    const url = pages[place.page]?.imageUrl;
    const plate = !!url && !failed.has(url) && !wideArt.has(url) && !layouts[place.page]?.art && place.spread === 0;
    return <Folios left={(upTo(place.page) + place.spread) * 2 + 1} total={upTo(pages.length) * 2} plate={plate} margin={margin} t={t} />;
  };
  const printed = (place: Place, count: number) => (
    <>
      <Typeset {...typeset} place={place} onArtError={markFailed} />
      {folio(place, count)}
      <Gutter t={t} />
    </>
  );

  return (
    <div data-book="" className="relative mx-auto h-full w-full max-w-[104rem] 4xl:max-w-[132rem]">
      {/* The block of pages beneath, thinning on the right as the story is read. */}
      <PageBlock side="left" amount={(page + spread / spreads) / pages.length} t={t} />
      <PageBlock side="right" amount={1 - (page + spread / spreads) / pages.length} t={t} />

      <div
        ref={bookRef}
        data-prose-view=""
        className={cn("relative h-full overflow-hidden rounded-[6px] shadow-[var(--shadow-book)]", t.page, t.text, t.focus)}
        // Find-in-page scrolls clipped boxes; put the text back and follow it instead.
        onScroll={(e) => {
          const { scrollLeft } = e.currentTarget;
          if (!scrollLeft || !box.w) return;
          e.currentTarget.scrollLeft = 0;
          setSpread((s) => Math.min(spreads - 1, s + Math.round(scrollLeft / box.w)));
        }}
      >
        {box.w ? (
          <>
            <div ref={proofRef} inert aria-hidden className={cn("invisible absolute left-0 top-0", faceClass(prefs), BOOK_FONT_CLASS[prefs.fontSize])}>
              {pages.map((p, i) => (
                <div key={i} className="absolute left-0 top-0" style={columnsOf(box, margin)}>
                  <div className="transition-none!" />
                  <Prose content={p.content} opening={i === 0} prefs={prefs} t={t} />
                </div>
              ))}
            </div>
            <Typeset {...typeset} place={here} live plate={!cover} proseRef={proseRef} onArtError={markFailed} onArtSize={markSize} />
            {folio(here, spreads)}
            <Gutter t={t} />
          </>
        ) : null}
      </div>
      {/* Outside the book's own clipping: a lifted sheet rises past the edge of the book. */}
      {turning && from && box.w ? (
        <PageLeaf
          key={turning.id}
          forward={turning.dir === 1}
          half={box.w / 2}
          height={box.h}
          paperClass={cn(t.page, t.text)}
          onDark={t.onDark}
          earlier={turning.dir === 1 ? printed(from, from.spreads) : printed(here, spreads)}
          later={turning.dir === 1 ? printed(here, spreads) : printed(from, from.spreads)}
          onDone={() => setTurning((cur) => (cur?.id === turning.id ? null : cur))}
        />
      ) : null}
      {cover && box.w ? (
        <BookCover
          board={cover.board}
          opening={!cover.then}
          waiting={travelling}
          half={box.w / 2}
          height={box.h}
          story={story}
          color={color}
          onDone={cover.then ?? opened}
        />
      ) : null}
    </div>
  );
}

/** Two columns to a spread, and as many spreads to the right as the text needs. */
const columnsOf = (box: { w: number; h: number }, margin: number): CSSProperties => ({
  width: box.w - margin * 2,
  height: box.h - TOP - FOOT,
  columnWidth: box.w / 2 - margin * 2,
  columnGap: margin * 2,
  columnFill: "auto",
});

/** How far down the left column a landscape picture, and the gap under it, reach. */
const wideArtHeight = (box: { w: number; h: number }) => Math.round(Math.min((box.w / 2) * 0.64, box.h * 0.6));
const wideSpacer = (box: { w: number; h: number }) => wideArtHeight(box) - TOP + 26;

/** The words of one story page. */
function Prose({ content, opening, prefs, t, live = false, layout, className, ref }: { content?: string; opening: boolean; prefs: TextPrefs; t: ReaderThemeTokens; live?: boolean; layout?: Layout; className?: string; ref?: Ref<HTMLDivElement> }) {
  // One object per page: React rewrites the markup whenever this changes identity,
  // which would drop the reader's selection and the read-aloud highlight.
  const html = useMemo(() => ({ __html: renderStoryMarkdown(content || "") }), [content]);
  return (
    <div
      ref={ref}
      data-prose={live ? "" : undefined}
      data-break={layout?.breaks?.join(" ")}
      // Reduced motion gives every property a hair of a transition, and a size read mid-way is the old one.
      className={cn("reader-story-prose max-w-none! transition-none! [&_*]:transition-none! [orphans:2] [widows:2]", opening && "reader-story-prose--opening", LINE_HEIGHT_CLASS[prefs.lineHeight], t.text, className)}
      style={layout?.leading ? { lineHeight: `${layout.leading}px`, fontSize: layout.size && `${layout.size}em` } : undefined}
      dangerouslySetInnerHTML={html}
    />
  );
}

type TypesetProps = {
  empireId: string;
  color?: string;
  /** Printed borders; left off the high-contrast page. */
  decorated: boolean;
  /** Where a picture travelling in from the last screen should land. */
  plate?: boolean;
  pages: Page[];
  place: Place;
  box: { w: number; h: number };
  margin: number;
  t: ReaderThemeTokens;
  prefs: TextPrefs;
  failed: ReadonlySet<string>;
  wideArt: ReadonlySet<string>;
  layouts: Layout[];
  /** The one readable copy; leaves use inert duplicates. */
  live?: boolean;
  proseRef?: Ref<HTMLDivElement>;
  onArtError: (url: string) => void;
  onArtSize?: (url: string, width: number, height: number) => void;
};

/** One story page set in book columns and slid to the wanted spread. */
function Typeset({ pages, place, box, margin, t, prefs, failed, wideArt, layouts, empireId, color, decorated, live = false, plate = false, proseRef, onArtError, onArtSize }: TypesetProps) {
  const page = pages[place.page];
  if (!page) return null;
  const layout = layouts[place.page];
  const half = box.w / 2;
  const artUrl = page.imageUrl && !failed.has(page.imageUrl) ? page.imageUrl : null;
  // A portrait fills the left page to its edges, or as much of it as the text can spare; a landscape sits at the top with text beneath.
  const columnH = box.h - TOP - FOOT;
  const wide = !!artUrl && wideArt.has(artUrl);
  const spacer = wide ? wideSpacer(box) : layout?.art ? Math.round(layout.art * columnH) : columnH;
  const artH = spacer === columnH ? box.h : spacer + TOP - 26;

  return (
    <>
      {decorated
        ? (["left", "right"] as const).map((side) => (
            <PageOrnament key={side} side={side} empireId={empireId} color={color} onDark={t.onDark} margin={margin} width={half} height={box.h} />
          ))
        : null}
      <div
        className={cn("absolute inset-y-0 left-0", faceClass(prefs), BOOK_FONT_CLASS[prefs.fontSize])}
        style={{ width: box.w, transform: `translateX(${-place.spread * box.w}px)` }}
      >
        {artUrl ? (
          <div
            className="absolute left-0 top-0 overflow-hidden"
            style={{ width: half, height: artH }}
            data-travel-plate={plate && place.spread === 0 ? "" : undefined}
          >
            <StoryArt
              src={artUrl}
              alt={live ? page.imageDescription || `Illustration for page ${place.page + 1}` : ""}
              sizes="50vw"
              priority={live}
              decoding="sync"
              key={artUrl}
              className="object-cover object-[50%_25%]"
              onError={() => onArtError(artUrl)}
              onSize={onArtSize && ((w, h) => onArtSize(artUrl, w, h))}
            />
          </div>
        ) : null}
        <div
          className="absolute"
          style={{ left: margin, top: TOP, ...columnsOf(box, margin) }}
        >
          {artUrl ? <div aria-hidden className="transition-none!" style={{ height: spacer }} /> : null}
          {layout?.breaks ? (
            <style>{`${layout.breaks.map((n) => `[data-break="${layout.breaks!.join(" ")}"] > :nth-child(${n})`).join(",")} { break-before: column; margin-top: 0; }`}</style>
          ) : null}
          <Prose content={page.content} opening={place.page === 0} prefs={prefs} t={t} live={live} layout={layout} ref={proseRef} />
          {decorated && layout?.tail ? (
            <div aria-hidden className="break-inside-avoid opacity-70">
              <OrnamentRule empireId={empireId} color={color} onDark={t.onDark} />
            </div>
          ) : null}
        </div>
        {decorated && layout?.bare ? (
          <div
            aria-hidden
            className={cn("absolute inset-y-0 flex flex-col items-center justify-center", t.onDark ? "opacity-60" : "opacity-70")}
            style={{ width: half, left: layout.spreads * box.w - half, color: t.onDark ? lightOf(color) : inkOf(color) }}
          >
            <svg viewBox="0 0 32 32" className="size-28">
              <EmpireEmblem id={empireId} />
            </svg>
            <OrnamentRule empireId={empireId} color={color} onDark={t.onDark} />
          </div>
        ) : null}
      </div>
    </>
  );
}

/** The valley where the two pages meet. */
function Gutter({ t }: { t: ReaderThemeTokens }) {
  const strength = t.onDark ? 0.5 : 0.2;
  return (
    <span
      aria-hidden
      className="pointer-events-none absolute inset-y-0 left-1/2 z-10 w-28 -translate-x-1/2"
      style={{
        background: `linear-gradient(90deg, transparent, rgb(20 14 40 / ${strength * 0.35}) 38%, rgb(20 14 40 / ${strength}) 50%, rgb(20 14 40 / ${strength * 0.25}) 58%, transparent)`,
      }}
    />
  );
}

/** The numbers at the foot of both pages. A page that is all picture goes without, as in print. */
function Folios({ left, total, plate, margin, t }: { left: number; total: number; plate: boolean; margin: number; t: ReaderThemeTokens }) {
  return (
    <div className={cn("pointer-events-none absolute inset-x-0 bottom-4 z-10 flex justify-between font-sans text-[1rem] tabular-nums", t.soft)} style={{ paddingInline: margin }}>
      <span aria-hidden>{plate ? "" : left}</span>
      <span>
        <span className="sr-only">Pages {left} and </span>
        {left + 1} of {total}
      </span>
    </div>
  );
}

/** Stacked page edges: how much story lies on each side, felt rather than counted. */
function PageBlock({ side, amount, t }: { side: "left" | "right"; amount: number; t: ReaderThemeTokens }) {
  const width = Math.round(3 + Math.max(0, Math.min(1, amount)) * 15);
  return (
    <span
      aria-hidden
      data-block={side}
      className={cn("absolute inset-y-[5px] rounded-[3px] transition-[width] duration-700 ease-page", t.page, side === "left" ? "right-[calc(100%-4px)]" : "left-[calc(100%-4px)]")}
      style={{
        width: width + 4,
        backgroundImage: `repeating-linear-gradient(90deg, ${t.onDark ? "rgb(150 160 230 / 0.28)" : "rgb(60 45 20 / 0.3)"} 0 1px, transparent 1px 3px)`,
      }}
    />
  );
}
