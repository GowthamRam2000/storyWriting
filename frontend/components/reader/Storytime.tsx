"use client";

import { type KeyboardEvent, useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowLeft, ChevronLeft, ChevronRight, LetterText, LoaderCircle, Moon, Pause, Play, RotateCcw, RotateCw, X } from "lucide-react";
import type { AudioTrack, Story, StoryAudio } from "@/types";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { buttonVariants } from "@/components/ui/button";
import { api } from "@/lib/api";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { cn } from "@/lib/utils";
import { useLanguageStore, useSay } from "@/stores/languageStore";
import { MovingPainting } from "./MovingPainting";
import { StoryArt } from "./Stage";
import { Caption, Transcript } from "./Transcript";

type Language = keyof StoryAudio;
const LANGUAGES = ["en", "ta"] as const;
const RATES = [0.85, 1, 1.25, 1.5];
/** Left alone this long, the controls step back and leave the painting. */
const QUIET_MS = 4500;
const RATE_KEY = "storytime-rate";
/** Minutes until the voice stops, or the end of the part being read. */
type Sleep = "off" | "part" | "15" | "30";
/** Asides the owl can tell between pages. So far only the Kaveri story has them. */
const asides: Record<string, { base: string; questions: Record<number, string> }> = {
  "9d970a4e-b447-4649-b51e-5cf8015cd9d0": {
    base: "/audio/kaveri/",
    questions: {
      1: "How does clay become a lamp?",
      3: "Why does wet clay crack?",
      5: "What is Karthigai Deepam?",
    },
  },
};
const clock = (t: number) => Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0");
const round = "relative grid size-12 shrink-0 place-items-center rounded-full transition-colors hover:bg-tint/10 disabled:opacity-30";
const picker = "h-11 cursor-pointer appearance-none rounded-full bg-tint/10 text-center font-sans text-[0.95rem] font-semibold text-ink hover:bg-tint/15 [&>option]:bg-paper";

function stored<T>(key: string, fallback: T): T {
  try {
    return (JSON.parse(localStorage.getItem(key) || "null") as T) ?? fallback;
  } catch {
    return fallback;
  }
}
function store(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch { /* Storage may be disabled. */ }
}

/** Narrations that still fit the story: one made before a rewrite would show the wrong lines. */
export function fittingTracks(story: Story, audio: StoryAudio): StoryAudio {
  const shape = (rows: unknown[][]) => rows.map((row) => row.length).join();
  const want = shape(story.pages.map((p) => p.content.split("\n\n")));
  return Object.fromEntries(
    Object.entries(audio).filter(([, t]) => shape(t.starts) === want && (!t.pages || shape(t.pages) === want)),
  );
}

function paragraphAt(starts: number[][], time: number) {
  const page = Math.max(0, starts.filter(row => row[0] <= time).length - 1);
  return { page, part: Math.max(0, starts[page].filter(t => t <= time).length - 1) };
}

/** The painting a part is told in front of: its own, else the last one shown, else the first to come. */
function paintingAt(pages: Story["pages"], page: number) {
  return pages.slice(0, page + 1).findLast((p) => p.imageUrl) ?? pages.find((p) => p.imageUrl);
}

/**
 * Listening to a story: its paintings as a slow film, the line being spoken
 * under them, and controls that step back when left alone. On its side the
 * screen has room for all the words beside the painting; upright they are asked for.
 * It plays as soon as it opens, since the button that opened it said Listen.
 */
export function Storytime({ story, english, tracks, start, empireName, still, onPart, close, finish }: {
  story: Story;
  /** The same story as it was written: its words go with the English voice whatever the site is set to. */
  english: Story;
  /** At least one language. */
  tracks: StoryAudio;
  /** The part to begin at, or null to go on from where this reader stopped listening. */
  start: number | null;
  empireName: string;
  still: boolean;
  /** A part has been reached. */
  onPart: (page: number) => void;
  close: (page: number) => void;
  finish: () => void;
}) {
  const say = useSay();
  const dialog = useRef<HTMLDialogElement>(null);
  const audio = useRef<HTMLAudioElement>(null);
  const owl = useRef<HTMLAudioElement>(null);
  const playButton = useRef<HTMLButtonElement>(null);
  const resume = useRef(false);
  const positionKey = `storytime-${story.id}`;
  const offered = LANGUAGES.filter((l) => tracks[l]);
  const reading = useLanguageStore((s) => s.language);
  const [saved] = useState(() => stored<{ time?: number; lang?: Language }>(positionKey, {}));
  const [lang, setLang] = useState<Language>(offered.find((l) => l === reading) ?? offered[0]);
  const track = (l: Language) => tracks[l] as AudioTrack;
  const { duration, starts, pages } = track(lang);
  const [time, setTime] = useState(() => {
    if (start !== null) return starts[start][0];
    let from = saved.time ?? 0;
    // The same second is another line in the other language, so go by the paragraph.
    if (from && saved.lang && saved.lang !== lang && tracks[saved.lang]) {
      const heard = paragraphAt(track(saved.lang).starts, from);
      from = starts[heard.page][heard.part];
    }
    return from > 0 && from < duration ? from : 0;
  });
  const [playing, setPlaying] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const [ended, setEnded] = useState(false);
  const [discover, setDiscover] = useState(false);
  const [rate, setRate] = useState(() => {
    const kept = stored(RATE_KEY, 1);
    return RATES.includes(kept) ? kept : 1;
  });
  const [sleep, setSleep] = useState<Sleep>("off");
  const [error, setError] = useState(false);
  const { page, part } = paragraphAt(starts, time);
  const art = paintingAt(story.pages, page);
  const next = paintingAt(story.pages, Math.min(page + 1, starts.length - 1))?.imageUrl;
  const wide = useMediaQuery("(orientation: landscape)");
  // Named in the language being heard, which need not be the site's.
  const [tamilTitle, setTamilTitle] = useState<string | null>(null);
  const missing = lang === "ta" && reading !== "ta" && !tamilTitle;
  useEffect(() => {
    if (!missing) return;
    let live = true;
    api.getStoryText(story.id, "ta").then((t) => live && setTamilTitle(t.title)).catch(() => {});
    return () => {
      live = false;
    };
  }, [missing, story.id]);
  const title = lang === "en" ? english.title : (tamilTitle ?? story.title);
  const [words, setWords] = useState(false);
  /** How far the spoken line may sink once the controls are gone; 0 while they are here. */
  const [quiet, setQuiet] = useState(0);
  const controls = useRef<HTMLDivElement>(null);
  const settling = useRef<ReturnType<typeof setTimeout>>(undefined);
  const aside = asides[story.id];
  const question = aside?.questions[page + 1];
  // Keep React from loading the same track again after a user-initiated switch.
  const [initialTrack] = useState(lang);
  // Where a track still loading should begin: some phones forget a place set before then.
  const wanted = useRef<number | null>(time);
  const rateNow = useRef(rate);

  const play = useCallback((player: HTMLAudioElement) => {
    setError(false);
    setEnded(false);
    player.playbackRate = rateNow.current;
    player.play().catch((e) => {
      // Not allowed: the browser wants a press on the play button itself.
      if (e.name !== "AbortError" && e.name !== "NotAllowedError") setError(true);
    });
  }, [setError, setEnded]);
  const seek = useCallback((next: number) => {
    const player = audio.current!;
    const value = Math.max(0, Math.min(duration - 0.2, next));
    if (player.readyState === 0) wanted.current = value;
    player.currentTime = value;
    setTime(value);
    setEnded(false);
  }, [duration, setTime, setEnded]);

  useEffect(() => {
    const modal = dialog.current!;
    const player = audio.current!;
    modal.showModal();
    playButton.current?.focus({ preventScroll: true });
    if (wanted.current) player.currentTime = wanted.current;
    play(player);
    return () => {
      player.pause();
      modal.close();
    };
  }, [play]);

  useEffect(() => store(positionKey, { time: time >= duration - 0.5 ? 0 : time, lang }), [time, duration, positionKey, lang]);
  useEffect(() => onPart(page), [page, onPart]);
  useEffect(() => {
    if (sleep !== "15" && sleep !== "30") return;
    const timer = setTimeout(() => {
      audio.current?.pause();
      setSleep("off");
    }, Number(sleep) * 60_000);
    return () => clearTimeout(timer);
  }, [sleep]);

  // The phone's lock screen, headphone buttons and keyboard media keys.
  const artUrl = art?.imageUrl;
  useEffect(() => {
    if (!("mediaSession" in navigator)) return;
    navigator.mediaSession.metadata = new MediaMetadata({
      title,
      artist: empireName,
      album: say("Part {0} of {1}", page + 1, starts.length),
      artwork: artUrl ? [{ src: new URL(artUrl, location.href).href }] : [],
    });
  }, [title, empireName, say, page, starts.length, artUrl]);
  useEffect(() => {
    if (!("mediaSession" in navigator)) return;
    const now = () => audio.current?.currentTime ?? 0;
    const at = () => paragraphAt(starts, now()).page;
    const actions: Partial<Record<MediaSessionAction, MediaSessionActionHandler>> = {
      play: () => audio.current && play(audio.current),
      pause: () => audio.current?.pause(),
      seekbackward: (d) => seek(now() - (d.seekOffset ?? 10)),
      seekforward: (d) => seek(now() + (d.seekOffset ?? 10)),
      seekto: (d) => d.seekTime != null && seek(d.seekTime),
      previoustrack: () => seek(starts[Math.max(0, at() - 1)][0]),
      nexttrack: () => at() < starts.length - 1 && seek(starts[at() + 1][0]),
    };
    const names = Object.keys(actions) as MediaSessionAction[];
    const set = (name: MediaSessionAction, handler: MediaSessionActionHandler | null) => {
      try {
        navigator.mediaSession.setActionHandler(name, handler);
      } catch { /* This browser does not know the action. */ }
    };
    names.forEach((name) => set(name, actions[name] ?? null));
    return () => names.forEach((name) => set(name, null));
  }, [starts, seek, play]);
  useEffect(() => () => {
    if ("mediaSession" in navigator) navigator.mediaSession.metadata = null;
  }, []);

  function onTime(player: HTMLAudioElement) {
    if (wanted.current !== null) return;
    const now = player.currentTime;
    if (sleep === "part" && !player.paused && now >= (starts[page + 1]?.[0] ?? Infinity) - 0.3 && now - time < 2) {
      player.pause();
      setSleep("off");
    }
    setTime(now);
  }
  function switchTrack(next: Language) {
    if (next === lang) return;
    const player = audio.current!;
    const offset = track(next).starts[page][part];
    const active = !player.paused;
    wanted.current = offset;
    player.src = track(next).url;
    player.currentTime = offset;
    setLang(next);
    setTime(offset);
    setEnded(false);
    if (active) play(player);
  }
  function changeRate(value: number) {
    rateNow.current = value;
    setRate(value);
    store(RATE_KEY, value);
    audio.current!.playbackRate = value;
  }
  const wake = useCallback(() => {
    clearTimeout(settling.current);
    setQuiet(0);
    settling.current = setTimeout(() => {
      if (audio.current && !audio.current.paused && controls.current) setQuiet(controls.current.offsetHeight - 24);
    }, QUIET_MS);
  }, [setQuiet]);
  useEffect(() => () => clearTimeout(settling.current), []);
  const toggle = () => (audio.current!.paused ? play(audio.current!) : audio.current!.pause());
  function toggleOwl() {
    if (discover) {
      owl.current!.pause();
      setDiscover(false);
      if (resume.current) play(audio.current!);
    } else {
      resume.current = !audio.current!.paused;
      audio.current!.pause();
      setDiscover(true);
      play(owl.current!);
    }
  }
  function onKey(e: KeyboardEvent) {
    wake();
    const on = e.target as HTMLElement;
    if (discover || on.closest("select, input")) return;
    if (e.key === "ArrowLeft") seek(time - 10);
    else if (e.key === "ArrowRight") seek(time + 10);
    else if (e.key === " " && !on.closest("button")) toggle();
    else return;
    e.preventDefault();
  }

  const text = pages?.[page] ?? english.pages[page].content.split("\n\n");
  const left = Math.max(0, duration - time);

  const ends = starts[page + 1]?.[0] ?? duration;
  const reads = wide || words || !artUrl;
  // Beside words the controls stay: fading them would only leave a hole.
  const hidden = quiet > 0 && !reads;
  const steps = cn("transition-opacity duration-700", hidden && "pointer-events-none opacity-0");

  return (
    <dialog
      ref={dialog}
      aria-label={say("Storytime")}
      onCancel={() => close(page)}
      onKeyDown={onKey}
      // A click, not a press: the press that brings the controls back must not also land on one.
      onClick={wake}
      onPointerMove={(e) => e.pointerType === "mouse" && wake()}
      className={cn("over-art m-0 h-dvh max-h-none w-screen max-w-none overflow-hidden bg-indigo-night font-sans text-ink backdrop:bg-black", hidden && "cursor-none")}
    >
      {artUrl ? (
        <>
          {/* The painting's own colours light the room round it. */}
          <div aria-hidden className="absolute inset-0 hidden opacity-20 blur-3xl landscape:block">
            <StoryArt key={artUrl} src={artUrl} alt="" sizes="20vw" className="object-cover" />
          </div>
          <div className={cn("absolute inset-x-0 top-0 h-full overflow-hidden transition-[height] duration-700 ease-out [container-type:size] landscape:left-[env(safe-area-inset-left)] landscape:right-auto landscape:h-full landscape:w-[min(75dvh,50vw)] landscape:[mask-image:linear-gradient(90deg,#000_82%,transparent)]", words && "h-[46dvh]")}>
            {next && next !== artUrl ? <StoryArt key={next} src={next} alt="" sizes="(orientation: landscape) 50vw, 160vw" className="opacity-0" /> : null}
            <AnimatePresence initial={false}>
              <motion.div key={artUrl} className="absolute inset-0" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0.99 }} transition={{ duration: still ? 0.3 : 1.6, ease: "easeInOut" }}>
                <MovingPainting
                  src={artUrl}
                  alt={art?.imageDescription || ""}
                  from={starts[page][0]}
                  length={ends - starts[page][0]}
                  back={!story.pages[page].imageUrl}
                  time={time}
                  playing={playing}
                  rate={rate}
                  still={still}
                />
              </motion.div>
            </AnimatePresence>
            <div aria-hidden className={cn("pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,rgb(7_10_31/0.6),transparent_16%,transparent_36%,rgb(7_10_31/0.82)_68%,#070A1F)] transition-opacity duration-700 landscape:hidden", hidden && "opacity-80", words && "opacity-0")} />
            <div aria-hidden className={cn("pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,rgb(7_10_31/0.5),transparent_28%,transparent_48%,rgb(7_10_31/0.85)_82%,#070A1F)] opacity-0 transition-opacity duration-700 landscape:hidden", words && "opacity-100")} />
          </div>
        </>
      ) : null}

      <div className={cn("relative flex h-full flex-col", artUrl && "landscape:ml-[calc(min(75dvh,50vw)+env(safe-area-inset-left))] landscape:pl-4 xl:landscape:pl-10", "landscape:pr-[max(1.25rem,env(safe-area-inset-right))] xl:landscape:pr-14")}>
        <header className={cn("flex shrink-0 items-center gap-2 px-3 pb-2 pt-[max(0.75rem,env(safe-area-inset-top))] landscape:px-0 lg:pt-5", steps)}>
          <button type="button" className="mr-auto flex min-h-11 items-center gap-2 rounded-full bg-indigo-night/75 px-4 text-[0.95rem] font-semibold hover:bg-indigo-raised" onClick={() => close(page)}>
            <ArrowLeft size={18} aria-hidden /> {say("Book")}
          </button>
          {artUrl && !wide ? (
            <button
              type="button"
              aria-pressed={words}
              className="flex min-h-11 items-center gap-2 rounded-full bg-indigo-night/75 px-4 text-[0.95rem] font-semibold hover:bg-indigo-raised aria-pressed:bg-ink aria-pressed:text-indigo-night"
              onClick={() => setWords(!words)}
            >
              <LetterText size={18} aria-hidden /> {say("Words")}
            </button>
          ) : null}
          {offered.length > 1 ? (
            <div className="flex rounded-full bg-indigo-night/75">
              {offered.map((l) => (
                <button
                  key={l}
                  type="button"
                  lang={l}
                  disabled={discover}
                  aria-pressed={lang === l}
                  aria-label={l === "ta" ? "தமிழ்" : say("English")}
                  className="min-h-11 min-w-12 rounded-full px-3 text-[0.95rem] font-semibold aria-pressed:bg-turmeric aria-pressed:text-on-gold sm:px-4"
                  onClick={() => switchTrack(l)}
                >
                  {l === "ta" ? <><span className="sm:hidden">த</span><span className="max-sm:hidden">தமிழ்</span></> : <><span className="sm:hidden">En</span><span className="max-sm:hidden">{say("English")}</span></>}
                </button>
              ))}
            </div>
          ) : null}
        </header>

        <section className="mx-auto flex min-h-0 w-full max-w-3xl flex-1 3xl:max-w-5xl flex-col justify-end px-4 pb-[max(1rem,env(safe-area-inset-bottom))] landscape:mx-0 landscape:px-0 landscape:pb-[max(0.75rem,env(safe-area-inset-bottom))] lg:landscape:pb-8">
          <h2 className={cn("shrink-0 px-3 font-title text-ink [text-shadow:0_2px_16px_#070A1F] landscape:[@media(max-height:520px)]:sr-only", reads ? "text-[1.75rem] leading-tight lg:mt-4 lg:text-[2.75rem]" : "sr-only", words && "portrait:sr-only")}>{title}</h2>
          {reads ? (
            <Transcript
              key={`${lang}-${page}`}
              paragraphs={text}
              starts={starts[page]}
              end={ends}
              time={time}
              lang={lang}
              still={still}
              onSeek={(t) => {
                seek(t);
                if (!discover) play(audio.current!);
              }}
              className={cn("min-h-0 flex-1", words && "portrait:mt-[26dvh]")}
            />
          ) : (
            <div className="pb-3 transition-transform duration-700 ease-out" style={{ transform: `translateY(${quiet}px)` }}>
              <Caption paragraph={text[part]} from={starts[page][part]} end={starts[page][part + 1] ?? ends} time={time} lang={lang} />
            </div>
          )}

          <audio
            ref={audio}
            src={track(initialTrack).url}
            preload="auto"
            onLoadedMetadata={(e) => {
              const player = e.currentTarget;
              if (wanted.current !== null && Math.abs(player.currentTime - wanted.current) > 0.5) player.currentTime = wanted.current;
              wanted.current = null;
              player.playbackRate = rateNow.current;
            }}
            onTimeUpdate={(e) => onTime(e.currentTarget)}
            onPlay={() => {
              setPlaying(true);
              wake();
            }}
            onPause={(e) => {
              setPlaying(!e.currentTarget.paused);
              wake();
            }}
            onWaiting={() => setWaiting(true)}
            onPlaying={() => setWaiting(false)}
            onCanPlay={() => setWaiting(false)}
            onEnded={() => {
              setEnded(true);
              setWords(false);
              setSleep("off");
            }}
            onError={() => setError(true)}
          />
          <audio ref={owl} src={question ? aside.base + lang + "-" + (page + 1) + ".mp3" : undefined} preload="none" onEnded={toggleOwl} />

          <div ref={controls} className={cn("shrink-0 pt-2", steps)}>
            {question ? (
              <button type="button" onClick={toggleOwl} className="mx-auto mb-2 flex min-h-11 items-center gap-2 rounded-full border border-tint/20 bg-indigo-night/75 py-1 pl-2 pr-4 text-[0.95rem] hover:bg-indigo-raised">
                <StoryOwl size={32} pose={discover ? "wave" : "idle"} />
                {discover ? <>{say("Back to narration")} <X size={16} aria-hidden /></> : say(question)}
              </button>
            ) : null}
            {error ? <p role="alert" className="pb-2 text-center text-madder-ink">{say("Audio unavailable. Return to the book to read this part.")}</p> : null}
            {ended ? (
              <div className="flex flex-wrap justify-center gap-3 py-4">
                <button type="button" autoFocus className={buttonVariants({ variant: "primary", size: "lg" })} onClick={finish}>
                  {say("Finish story")}
                </button>
                <button type="button" className={buttonVariants({ variant: "outline-dark", size: "lg" })} onClick={() => { seek(0); play(audio.current!); }}>
                  <RotateCcw size={18} aria-hidden /> {say("Listen again")}
                </button>
              </div>
            ) : (
              <fieldset disabled={discover} className="disabled:opacity-50">
                <ol className="mb-1 flex gap-2 max-[380px]:-mx-1 max-[380px]:gap-1 [@media(max-height:520px)]:hidden">
                  {starts.map((row, i) => {
                    const scene = paintingAt(story.pages, i)?.imageUrl;
                    return (
                      <li key={row[0]} className="min-w-0 flex-1">
                        <button
                          type="button"
                          aria-label={say("Part {0} of {1}", i + 1, starts.length)}
                          aria-current={i === page ? "true" : undefined}
                          onClick={() => seek(row[0])}
                          className={cn(
                            "relative block h-14 w-full overflow-hidden rounded-[var(--radius-control)] bg-indigo-raised transition-[opacity,box-shadow] duration-300 hover:opacity-100 lg:h-20",
                            i === page ? "shadow-[0_0_0_2px_var(--color-indigo-night),0_0_0_4px_var(--color-turmeric)]" : "opacity-60",
                          )}
                        >
                          {scene ? <StoryArt src={scene} alt="" sizes="8rem" className="object-cover object-[50%_25%]" /> : null}
                          <span aria-hidden className="absolute bottom-1 left-1 grid size-5 place-items-center rounded-full bg-indigo-night/80 text-[0.8125rem] font-semibold tabular-nums">{i + 1}</span>
                        </button>
                      </li>
                    );
                  })}
                </ol>
                <div className="relative">
                  {/* Drawn here because Safari leaves the played side of a range grey. */}
                  <div aria-hidden className="absolute inset-x-0 top-1/2 h-1.5 -translate-y-1/2 overflow-hidden rounded-full bg-ink/25">
                    <div className="h-full bg-turmeric" style={{ width: `${(time / duration) * 100}%` }} />
                  </div>
                  {/* Where each part begins; a range's thumb stops half its width short of either end. */}
                  {starts.slice(1).map((row) => (
                    <span key={row[0]} aria-hidden className="pointer-events-none absolute top-1/2 h-1.5 w-0.5 -translate-y-1/2 bg-indigo-night" style={{ left: `calc(8px + ${row[0] / duration} * (100% - 16px))` }} />
                  ))}
                  <input
                    aria-label={say("Story position")}
                    aria-valuetext={`${clock(time)} / ${clock(duration)}`}
                    type="range"
                    className="relative block h-8 w-full cursor-pointer appearance-none rounded-full bg-transparent [&::-moz-range-thumb]:size-4 [&::-moz-range-thumb]:border-0 [&::-moz-range-thumb]:bg-turmeric [&::-webkit-slider-thumb]:size-4 [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-turmeric [&::-webkit-slider-thumb]:shadow-float"
                    min={0}
                    max={duration}
                    step="any"
                    value={time}
                    onChange={(e) => seek(+e.target.value)}
                  />
                </div>
                <div className="flex justify-between gap-3 text-sm tabular-nums text-ink-soft">
                  <span>{clock(time)}</span>
                  <span className="text-gold-ink">{say("Part {0} of {1} · AI voice", page + 1, starts.length)}</span>
                  <span>−{clock(left)}</span>
                </div>
                <div className="mt-2 flex items-center justify-between gap-1 landscape:[@media(max-height:520px)]:mt-0">
                  <select aria-label={say("Playback speed")} title={say("Playback speed")} className={cn(picker, "w-16")} value={rate} onChange={(e) => changeRate(+e.target.value)}>
                    {RATES.map((r) => <option key={r} value={r}>{r}×</option>)}
                  </select>
                  <div className="flex items-center sm:gap-2">
                    <button type="button" aria-label={say("Previous part")} className={cn(round, "[@media(min-height:521px)]:hidden")} disabled={!page} onClick={() => seek(starts[page - 1][0])}><ChevronLeft aria-hidden /></button>
                    <button type="button" aria-label={say("Back 10 seconds")} className={round} onClick={() => seek(time - 10)}><RotateCcw className="size-7" strokeWidth={1.5} aria-hidden /><span aria-hidden className="absolute text-[0.65rem] font-semibold">10</span></button>
                    <button
                      ref={playButton}
                      type="button"
                      aria-label={playing ? say("Pause story") : say("Play story")}
                      className="mx-1 grid size-16 shrink-0 place-items-center rounded-full bg-turmeric text-on-gold transition-transform hover:brightness-110 active:scale-95 landscape:[@media(max-height:520px)]:size-12"
                      onClick={toggle}
                    >
                      {waiting && playing ? <LoaderCircle className="size-7 animate-spin" aria-hidden /> : playing ? <Pause className="size-7 fill-current" aria-hidden /> : <Play className="size-7 fill-current" aria-hidden />}
                    </button>
                    <button type="button" aria-label={say("Forward 10 seconds")} className={round} onClick={() => seek(time + 10)}><RotateCw className="size-7" strokeWidth={1.5} aria-hidden /><span aria-hidden className="absolute text-[0.65rem] font-semibold">10</span></button>
                    <button type="button" aria-label={say("Next part")} className={cn(round, "[@media(min-height:521px)]:hidden")} disabled={page === starts.length - 1} onClick={() => seek(starts[page + 1][0])}><ChevronRight aria-hidden /></button>
                  </div>
                  <div className={cn("relative w-16 rounded-full", sleep !== "off" && "text-gold-ink")}>
                    <select aria-label={say("Sleep timer")} title={say("Sleep timer")} className={cn(picker, "w-full text-transparent [&>option]:text-ink")} value={sleep} onChange={(e) => setSleep(e.target.value as Sleep)}>
                      <option value="off">{say("Sleep timer off")}</option>
                      {page < starts.length - 1 ? <option value="part">{say("Stop after this part")}</option> : null}
                      <option value="15">{say("Stop in {0} min", 15)}</option>
                      <option value="30">{say("Stop in {0} min", 30)}</option>
                    </select>
                    <Moon aria-hidden className={cn("pointer-events-none absolute inset-0 m-auto size-5", sleep !== "off" && "fill-current")} />
                  </div>
                </div>
              </fieldset>
            )}
          </div>
        </section>
      </div>
    </dialog>
  );
}
