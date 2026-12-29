"use client";

import { useEffect, useId, useRef, type ReactNode, type RefObject } from "react";
import { LanguageButton } from "@/components/layout/LanguageButton";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { BookGlyph, ScrollGlyph } from "@/components/icons/Glyphs";
import {
  FONT_SIZES,
  THEMES,
  type Layout,
  type LetterSpacing,
  type LineHeight,
  type ReadingAids,
  type TextPrefs,
  type Theme,
  type Typeface,
} from "@/stores/readerStore";
import {
  CHROME,
  FONT_SIZE_CLASS,
  FONT_SIZE_LABEL,
  LETTER_SPACING_LABEL,
  LINE_HEIGHT_CLASS,
  LINE_HEIGHT_LABEL,
  READER_THEMES,
  TYPEFACE_CLASS,
  TYPEFACE_LABEL,
  faceClass,
} from "@/components/reader/readerTheme";
import { useSay } from "@/stores/languageStore";

interface ReaderSettingsProps {
  theme: Theme;
  setTheme: (theme: Theme) => void;
  prefs: TextPrefs;
  aids: ReadingAids;
  setPrefs: (prefs: Partial<TextPrefs & ReadingAids>) => void;
  /** Whether this device can read aloud. */
  hasVoice: boolean;
  /** Only offered where the screen has room for the open book. */
  layout?: Layout;
  setLayout: (layout: Layout) => void;
  onClose: () => void;
  /** The button that opened the popover: clicks on it are not "outside". */
  triggerRef: RefObject<HTMLButtonElement | null>;
}

const VOICE_RATES = [
  { id: "0.75", label: "Slow" },
  { id: "1", label: "Normal" },
  { id: "1.25", label: "Fast" },
];

/**
 * Reading settings popover. Every change shows at once in the sample line and
 * on the page behind. Native inputs give each group arrow-key movement for
 * free; the reader's page-turn handler ignores keys from inputs.
 */
export function ReaderSettings({
  theme,
  setTheme,
  prefs,
  aids,
  setPrefs,
  hasVoice,
  layout,
  setLayout,
  onClose,
  triggerRef,
}: ReaderSettingsProps) {
  const say = useSay();
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onPointer = (e: PointerEvent) => {
      const target = e.target as Node;
      if (ref.current?.contains(target) || triggerRef.current?.contains(target)) return;
      onClose();
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      onClose();
      triggerRef.current?.focus();
    };
    document.addEventListener("pointerdown", onPointer);
    document.addEventListener("keydown", onKey);
    ref.current?.focus({ preventScroll: true });
    return () => {
      document.removeEventListener("pointerdown", onPointer);
      document.removeEventListener("keydown", onKey);
    };
  }, [onClose, triggerRef]);

  const size = FONT_SIZES.indexOf(prefs.fontSize);
  const t = READER_THEMES[theme];

  return (
    <motion.div
      ref={ref}
      role="dialog"
      aria-label={say("Reading settings")}
      tabIndex={-1}
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      transition={{ duration: 0.14 }}
      className={cn(
        "absolute right-2 top-full z-40 mt-2 max-h-[calc(100dvh-4.5rem)] w-[min(25rem,calc(100vw-1rem))] overflow-y-auto rounded-[var(--radius-pop)] font-sans scrollbar-thin focus:outline-none sm:right-4",
        // On a phone it rises from the foot, and the page above it is the sample.
        "phone:fixed phone:inset-x-0 phone:bottom-0 phone:top-auto phone:mt-0 phone:max-h-[62svh] phone:w-full phone:rounded-b-none phone:pb-[env(safe-area-inset-bottom)]",
        CHROME.panel,
      )}
    >
      {/* Stays in view while the controls scroll beneath it. */}
      <div className={cn("sticky top-0 z-10 grid h-28 place-items-center overflow-hidden border-b border-tint/15 px-5 text-center phone:hidden [@media(max-height:520px)]:h-20", t.page, t.text)} aria-hidden>
        <p className={cn(faceClass(prefs), FONT_SIZE_CLASS[prefs.fontSize], LINE_HEIGHT_CLASS[prefs.lineHeight])}>
          {say("The river bent here, and the road bent with it.")}
        </p>
      </div>

      <div className="space-y-6 p-4 sm:p-5">
        <div className="flex items-center justify-between gap-4">
          <Legend>{say("Language")}</Legend>
          <LanguageButton className="border border-tint/20 px-5" />
        </div>
        <div role="group" aria-label={say("Text size")}>
          <Legend>{say("Text size")}</Legend>
          <div className="flex items-center gap-2 rounded-[var(--radius-control)] bg-tint/[0.06] p-1">
            <SizeButton label={say("Smaller text")} disabled={size <= 0} onClick={() => setPrefs({ fontSize: FONT_SIZES[size - 1] })} glyph="text-[1rem]" />
            <p className="flex-1 text-center text-[0.95rem] font-semibold" aria-live="polite">
              {say(FONT_SIZE_LABEL[prefs.fontSize])}
            </p>
            <SizeButton label={say("Larger text")} disabled={size >= FONT_SIZES.length - 1} onClick={() => setPrefs({ fontSize: FONT_SIZES[size + 1] })} glyph="text-[1.6rem]" />
          </div>
        </div>
        <Segmented
          legend={say("Letter shapes")}
          value={prefs.typeface}
          options={["book", "clear", "wide"] as Typeface[]}
          onChange={(typeface) => setPrefs({ typeface })}
          stacked
          render={(value) => (
            <>
              <span className={cn("text-[1.35rem] leading-none", TYPEFACE_CLASS[value])} aria-hidden>
                Aagl
              </span>
              {say(TYPEFACE_LABEL[value])}
            </>
          )}
        />
        <Segmented
          legend={say("Letter and word spacing")}
          value={prefs.letterSpacing}
          options={["normal", "wide", "wider"] as LetterSpacing[]}
          onChange={(letterSpacing) => setPrefs({ letterSpacing })}
          render={(value) => say(LETTER_SPACING_LABEL[value])}
        />
        <Segmented
          legend={say("Line spacing")}
          value={prefs.lineHeight}
          options={["compact", "normal", "comfortable", "loose"] as LineHeight[]}
          onChange={(lineHeight) => setPrefs({ lineHeight })}
          render={(value) => say(LINE_HEIGHT_LABEL[value])}
        />
        <Segmented
          legend={say("Page colour")}
          value={theme}
          options={THEMES}
          onChange={setTheme}
          columns={2}
          render={(value) => (
            <>
              <span
                className="grid size-7 shrink-0 place-items-center rounded-full border border-tint/50 font-display text-[0.95rem] leading-none"
                style={{ backgroundColor: READER_THEMES[value].swatch, color: READER_THEMES[value].onDark ? "#FFFFFF" : "#1A2150" }}
                aria-hidden
              >
                A
              </span>
              {say(READER_THEMES[value].label)}
            </>
          )}
        />
        {hasVoice ? (
          <Segmented
            legend={say("Reading voice speed")}
            value={String(aids.voiceRate)}
            options={VOICE_RATES.map((r) => r.id)}
            onChange={(id) => setPrefs({ voiceRate: Number(id) })}
            render={(id) => VOICE_RATES.find((r) => r.id === id)?.label}
          />
        ) : null}
        <div className="space-y-1">
          <Toggle
            label={say("Line guide")}
            hint={say("Dims the page except the lines you are on.")}
            checked={aids.guide}
            onChange={(guide) => setPrefs({ guide })}
          />
          <Toggle
            label={say("Keep pages still")}
            hint={say("No turning leaves or moving light.")}
            checked={aids.still}
            onChange={(still) => setPrefs({ still })}
          />
          {layout === "book" ? (
            <Toggle
              label={say("Page sounds")}
              hint={say("A soft rustle when you pull a page over.")}
              checked={aids.pageSound}
              onChange={(pageSound) => setPrefs({ pageSound })}
            />
          ) : null}
        </div>
        {layout ? (
          <Segmented
            legend={say("Pages")}
            value={layout}
            options={["book", "scroll"] as Layout[]}
            onChange={setLayout}
            stacked
            render={(value) => (
              <>
                {value === "book" ? <BookGlyph className="size-6" /> : <ScrollGlyph className="size-6" />}
                {value === "book" ? say("Open book") : say("Scrolling page")}
              </>
            )}
          />
        ) : null}
      </div>
    </motion.div>
  );
}

const LEGEND = "mb-2 text-[0.95rem] font-semibold text-ink-soft";
const Legend = ({ children }: { children: ReactNode }) => (
  <p className={LEGEND} aria-hidden>
    {children}
  </p>
);

function SizeButton({ label, glyph, ...props }: { label: string; glyph: string } & React.ComponentProps<"button">) {
  return (
    <button
      type="button"
      aria-label={label}
      className="grid h-12 w-16 place-items-center rounded-[0.6rem] bg-tint/10 transition-colors hover:bg-tint/20 disabled:opacity-40"
      {...props}
    >
      <span className={cn("font-display font-semibold leading-none", glyph)} aria-hidden>
        A
      </span>
    </button>
  );
}

function Toggle({ label, hint, checked, onChange }: { label: string; hint: string; checked: boolean; onChange: (on: boolean) => void }) {
  const id = useId();
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-labelledby={`${id}-label`}
      aria-describedby={`${id}-hint`}
      onClick={() => onChange(!checked)}
      className="flex min-h-14 w-full items-center justify-between gap-4 rounded-[0.6rem] px-1 py-2 text-left"
    >
      <span>
        <span id={`${id}-label`} className="block text-[1rem] font-semibold leading-snug">
          {label}
        </span>
        <span id={`${id}-hint`} className="block text-[0.95rem] leading-snug text-ink-soft">
          {hint}
        </span>
      </span>
      <span
        className={cn(
          "relative h-7 w-12 shrink-0 rounded-full transition-colors",
          checked ? "bg-turmeric" : "bg-tint/10 ring-1 ring-inset ring-tint/50",
        )}
        aria-hidden
      >
        <span className={cn("absolute left-1 top-1 size-5 rounded-full transition-transform", checked ? "translate-x-5 bg-on-gold" : "bg-ink-soft")} />
      </span>
    </button>
  );
}

const COLUMNS: Record<number, string> = { 2: "grid-cols-2", 3: "grid-cols-3", 4: "grid-cols-4" };

function Segmented<T extends string>({
  legend,
  value,
  options,
  onChange,
  render,
  stacked = false,
  columns = options.length,
}: {
  legend: string;
  /** Sample above the label, for options whose labels are long. */
  stacked?: boolean;
  columns?: number;
  value: T;
  options: T[];
  onChange: (value: T) => void;
  render: (value: T) => ReactNode;
}) {
  const name = useId();
  return (
    <fieldset>
      <legend className={LEGEND}>{legend}</legend>
      <div className={cn("grid gap-1 rounded-[var(--radius-control)] bg-tint/[0.06] p-1", COLUMNS[columns])}>
        {options.map((option) => (
          <label key={option} className="relative">
            <input
              type="radio"
              name={name}
              value={option}
              checked={value === option}
              onChange={() => onChange(option)}
              className="peer sr-only"
            />
            <span
              className={cn(
                "flex min-h-11 cursor-pointer items-center justify-center rounded-[0.6rem] px-2 text-center",
                stacked ? "flex-col gap-1.5 py-2.5" : "gap-2",
                "text-[0.95rem] font-semibold leading-tight transition-colors",
                "hover:bg-tint/10",
                // Gold fill takes on-gold text: ivory on gold is unreadable.
                "peer-checked:bg-turmeric peer-checked:text-on-gold peer-checked:hover:bg-[#FFC85C]",
                "peer-focus-visible:outline-3 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-gold-ink",
              )}
            >
              {render(option)}
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}
