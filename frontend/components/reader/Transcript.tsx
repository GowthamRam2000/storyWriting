"use client";

import { useEffect, useMemo, useRef } from "react";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

const SENTENCE = /[^.!?…]+(?:[.!?…]+["'”’)]*\s*|$)|[.!?…]+["'”’)]*\s*/g;
/** More than this is too much to take in at once under a painting. */
const CAPTION = 110;

/** Splits a paragraph and guesses when each piece is spoken: only paragraphs are timed, so from its length. */
function timed(paragraph: string, from: number, length: number, longest = Infinity) {
  const text = paragraph.replaceAll("*", "").trim();
  let at = 0;
  return (text.match(SENTENCE) ?? [])
    .flatMap((sentence) => {
      if (sentence.length <= longest) return [sentence];
      const pieces = [""];
      const size = sentence.length / Math.ceil(sentence.length / longest);
      for (const word of sentence.split(/(?<=\s)/)) {
        const last = pieces[pieces.length - 1];
        const full = last.length + word.length > longest || last.length >= size || (last.length > size * 0.6 && /[,;:—]\s*$/.test(last));
        if (last && full) pieces.push(word);
        else pieces[pieces.length - 1] += word;
      }
      return pieces;
    })
    .map((words) => {
      const begins = from + (at / text.length) * length;
      at += words.length;
      return { words, begins };
    });
}

/** The line being spoken, set under the painting. */
export function Caption({ paragraph, from, end, time, lang }: { paragraph: string; from: number; end: number; time: number; lang: string }) {
  const lines = useMemo(() => timed(paragraph, from, end - from, CAPTION), [paragraph, from, end]);
  const line = lines.findLast((l) => l.begins <= time) ?? lines[0];
  if (!line) return null;
  return (
    <p
      key={line.begins}
      lang={lang}
      className="text-balance text-center font-display text-[1.375rem] leading-[1.5] text-ink transition-opacity duration-500 [text-shadow:0_1px_2px_#070A1F,0_0_18px_#070A1F] starting:opacity-0 sm:text-[1.75rem]"
    >
      {line.words.trim()}
    </p>
  );
}

/** After the reader scrolls by hand, how long the text waits before following the voice again. */
const HOLD_MS = 5000;

/**
 * The words of one part, following the voice: the sentence being spoken is
 * brightest.
 */
export function Transcript({ paragraphs, starts, end, time, lang, still, onSeek, className }: {
  paragraphs: string[];
  /** The second at which each paragraph begins. */
  starts: number[];
  /** The second at which the part ends. */
  end: number;
  time: number;
  lang: string;
  still: boolean;
  onSeek: (time: number) => void;
  className?: string;
}) {
  const say = useSay();
  const box = useRef<HTMLDivElement>(null);
  const spoken = useRef<HTMLSpanElement>(null);
  const held = useRef(0);
  const lines = useMemo(
    () => paragraphs.map((paragraph, i) => timed(paragraph, starts[i], (starts[i + 1] ?? end) - starts[i])),
    [paragraphs, starts, end],
  );
  const current = Math.max(0, starts.filter((t) => t <= time).length - 1);
  const sentence = Math.max(0, (lines[current] ?? []).filter((s) => s.begins <= time).length - 1);

  useEffect(() => {
    const view = box.current;
    const line = spoken.current;
    if (!view || !line || Date.now() - held.current < HOLD_MS) return;
    const offset = line.getBoundingClientRect().top - view.getBoundingClientRect().top;
    view.scrollBy({ top: offset - view.clientHeight * 0.3, behavior: still ? "auto" : "smooth" });
  }, [current, sentence, lines, still]);

  const hold = () => {
    held.current = Date.now();
  };

  return (
    <div
      ref={box}
      lang={lang}
      onWheel={hold}
      onTouchMove={hold}
      className={cn(
        "overflow-y-auto overscroll-contain [mask-image:linear-gradient(transparent,#000_1.75rem,#000_calc(100%-3rem),transparent)]",
        className,
      )}
    >
      <div className="space-y-1 pb-[40%] pt-6">
        {lines.map((parts, i) =>
          parts.length ? (
            <button
              key={i}
              type="button"
              title={say("Play from here")}
              aria-current={i === current ? "true" : undefined}
              onClick={() => {
                held.current = 0;
                onSeek(starts[i]);
              }}
              className={cn(
                "block w-full rounded-[0.875rem] px-3 py-1.5 text-left font-display text-[1.25rem] leading-[1.6] text-pretty transition-colors duration-300 hover:bg-tint/5 lg:text-[1.5rem] 3xl:text-[1.875rem]",
                "[@media(orientation:landscape)_and_(max-height:520px)]:text-[1.125rem]",
                i === current ? "text-ink-soft" : "text-ink-faint",
              )}
            >
              {parts.map((part, j) => {
                const now = i === current && j === sentence;
                return (
                  <span key={j} ref={now ? spoken : undefined} className={cn("transition-colors duration-300", now && "text-ink")}>
                    {part.words}
                  </span>
                );
              })}
            </button>
          ) : null,
        )}
      </div>
    </div>
  );
}
