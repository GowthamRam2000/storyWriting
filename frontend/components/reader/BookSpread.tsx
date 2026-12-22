"use client";

import { useEffect, useImperativeHandle, useLayoutEffect, useMemo, useRef, useState, type Ref } from "react";
import type { Page, Story } from "@/types";
import type { TextPrefs } from "@/stores/readerStore";
import { BOOK_FONT_CLASS, LINE_HEIGHT_CLASS, READER_THEMES, faceClass, type ReaderThemeTokens } from "@/components/reader/readerTheme";
import { BookCover } from "@/components/reader/BookCover";
import { PageLeaf } from "@/components/reader/PageLeaf";
import { PageOrnament } from "@/components/reader/PageOrnament";
import { StoryArt } from "@/components/reader/Stage";
import { renderStoryMarkdown } from "@/lib/safe-markdown";
import { useTravelStore } from "@/stores/travelStore";
import { cn } from "@/lib/utils";

const TOP = 44;
const FOOT = 56;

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
type Turn = { from: Place; dir: 1 | -1; id: number };

/**
 * An open book for wide screens. Each story page is typeset across facing
 * pages with CSS columns, so nothing scrolls: the text always ends where the
 * paper does. Turning lifts a real leaf, printed on both sides, over the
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
  const endRef = useRef<HTMLSpanElement>(null);
  const [box, setBox] = useState({ w: 0, h: 0 });
  const [spread, setSpread] = useState(0);
  const [spreads, setSpreads] = useState(1);
  const [turning, setTurning] = useState<Turn | null>(null);
  const [failed, setFailed] = useState<ReadonlySet<string>>(() => new Set());
  // Story art is painted portrait; a landscape picture is noticed once it loads.
  const [wideArt, setWideArt] = useState<ReadonlySet<string>>(() => new Set());
  // Going back lands on the last spread, which is only known once measured.
  const landAtEnd = useRef(openAtEnd);
  const shown = useRef<Place>({ page, spread: 0 });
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

  // Count spreads from where the end marker fell. Re-run when webfonts land.
  const [fontsReady, setFontsReady] = useState(0);
  useEffect(() => {
    const landed = () => setFontsReady((n) => n + 1);
    document.fonts?.addEventListener("loadingdone", landed);
    return () => document.fonts?.removeEventListener("loadingdone", landed);
  }, []);
  useLayoutEffect(() => {
    const end = endRef.current;
    if (!end || !box.w) return;
    const count = Math.max(1, Math.floor(end.offsetLeft / box.w) + 1);
    setSpreads(count);
    if (landAtEnd.current) {
      landAtEnd.current = false;
      setSpread(count - 1);
    } else {
      setSpread((s) => Math.min(s, count - 1));
    }
  }, [page, box, margin, prefs, fontsReady, failed, wideArt]);

  useEffect(() => {
    shown.current = { page, spread };
    onSpread?.((spread + 1) / spreads);
  }, [page, spread, spreads, onSpread]);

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

  const typeset = { margin, box, prefs, t, pages, failed, wideArt, empireId: story.empireId, color, decorated: t !== READER_THEMES.contrast };
  const here: Place = { page, spread };
  const markSize = (url: string, w: number, h: number) => {
    if (w > h && !wideArt.has(url)) setWideArt((prev) => new Set(prev).add(url));
  };
  const markFailed = (url: string) => setFailed((prev) => new Set(prev).add(url));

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
            <Typeset {...typeset} place={here} live plate={!cover} endRef={endRef} onArtError={markFailed} onArtSize={markSize} />
            <Folios place={here} spreads={spreads} total={pages.length} margin={margin} t={t} />
            <Gutter t={t} />
          </>
        ) : null}
      </div>
      {/* Outside the book's own clipping: a lifted sheet rises past the edge of the book. */}
      {turning && box.w ? (
        <PageLeaf
          key={turning.id}
          forward={turning.dir === 1}
          half={box.w / 2}
          height={box.h}
          paperClass={cn(t.page, t.text)}
          onDark={t.onDark}
          earlier={<Typeset {...typeset} place={turning.dir === 1 ? turning.from : here} onArtError={markFailed} />}
          later={<Typeset {...typeset} place={turning.dir === 1 ? here : turning.from} onArtError={markFailed} />}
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
  /** The one readable copy; leaves use inert duplicates. */
  live?: boolean;
  endRef?: Ref<HTMLSpanElement>;
  onArtError: (url: string) => void;
  onArtSize?: (url: string, width: number, height: number) => void;
};

/** One story page set in book columns and slid to the wanted spread. */
function Typeset({ pages, place, box, margin, t, prefs, failed, wideArt, empireId, color, decorated, live = false, plate = false, endRef, onArtError, onArtSize }: TypesetProps) {
  const page = pages[place.page];
  // One object per page: React rewrites the markup whenever this changes identity,
  // which would drop the reader's selection and the read-aloud highlight.
  const html = useMemo(() => ({ __html: renderStoryMarkdown(page?.content || "") }), [page?.content]);
  if (!page) return null;
  const half = box.w / 2;
  const artUrl = page.imageUrl && !failed.has(page.imageUrl) ? page.imageUrl : null;
  // A portrait fills the left page to its edges; a landscape sits at the top with text beneath.
  const columnH = box.h - TOP - FOOT;
  const wide = !!artUrl && wideArt.has(artUrl);
  const artH = wide ? Math.round(Math.min(half * 0.64, box.h * 0.6)) : box.h;
  const column = half - margin * 2;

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
              className="object-cover object-[50%_25%]"
              onError={() => onArtError(artUrl)}
              onSize={onArtSize && ((w, h) => onArtSize(artUrl, w, h))}
            />
          </div>
        ) : null}
        <div
          className="absolute"
          style={{
            left: margin,
            top: TOP,
            width: box.w - margin * 2,
            height: columnH,
            columnWidth: column,
            columnGap: margin * 2,
            columnFill: "auto",
          }}
        >
          {artUrl ? <div aria-hidden style={{ height: wide ? artH - TOP + 26 : columnH }} /> : null}
          <div
            data-prose={live ? "" : undefined}
            className={cn(
              "reader-story-prose max-w-none! [orphans:2] [widows:2]",
              place.page === 0 && "reader-story-prose--opening",
              LINE_HEIGHT_CLASS[prefs.lineHeight],
              t.text,
            )}
            dangerouslySetInnerHTML={html}
          />
          <span ref={endRef} aria-hidden className="inline-block h-0 w-0" />
        </div>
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

function Folios({ place, spreads, total, margin, t }: { place: Place; spreads: number; total: number; margin: number; t: ReaderThemeTokens }) {
  return (
    <div className={cn("pointer-events-none absolute right-0 bottom-4 left-1/2 z-10 flex items-center justify-between font-sans text-[1rem]", t.soft)} style={{ paddingInline: margin }}>
      <span>
        Page {place.page + 1} of {total}
      </span>
      {spreads > 1 ? (
        <span className="flex items-center gap-1.5" aria-label={`Part ${place.spread + 1} of ${spreads} of this page`} role="img">
          {Array.from({ length: spreads }, (_, i) => (
            <span key={i} className={cn("h-1.5 rounded-full bg-current transition-[width,opacity] duration-300", i === place.spread ? "w-5" : "w-1.5 opacity-45")} />
          ))}
        </span>
      ) : null}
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
