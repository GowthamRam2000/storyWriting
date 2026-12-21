"use client";

import { useEffect, useId, useRef, type ReactNode, type RefObject } from "react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { THEMES, type FontSize, type LineHeight, type Theme } from "@/stores/readerStore";
import { CHROME, FONT_SIZE_LABEL, LINE_HEIGHT_LABEL, READER_THEMES } from "@/components/reader/readerTheme";

interface ReaderSettingsProps {
  theme: Theme;
  fontSize: FontSize;
  lineHeight: LineHeight;
  setTheme: (theme: Theme) => void;
  setFontSize: (size: FontSize) => void;
  setLineHeight: (lh: LineHeight) => void;
  onClose: () => void;
  /** The button that opened the popover: clicks on it are not "outside". */
  triggerRef: RefObject<HTMLButtonElement | null>;
}

const SIZE_GLYPH: Record<FontSize, string> = { sm: "text-[15px]", md: "text-[19px]", lg: "text-[23px]" };

/**
 * Reading settings popover. Native radio inputs give each group arrow-key
 * movement for free; the reader's page-turn handler ignores keys from inputs.
 */
export function ReaderSettings({
  theme,
  fontSize,
  lineHeight,
  setTheme,
  setFontSize,
  setLineHeight,
  onClose,
  triggerRef,
}: ReaderSettingsProps) {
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
    ref.current?.querySelector<HTMLInputElement>("input:checked")?.focus();
    return () => {
      document.removeEventListener("pointerdown", onPointer);
      document.removeEventListener("keydown", onKey);
    };
  }, [onClose, triggerRef]);

  return (
    <motion.div
      ref={ref}
      role="dialog"
      aria-label="Reading settings"
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      transition={{ duration: 0.14 }}
      className={cn(
        "absolute right-2 top-full z-40 mt-2 max-h-[calc(100dvh-4.5rem)] w-[min(23rem,calc(100vw-1rem))] space-y-5 overflow-y-auto rounded-[var(--radius-pop)] p-4 font-sans sm:right-4 sm:p-5 [@media(orientation:landscape)_and_(max-height:520px)]:grid [@media(orientation:landscape)_and_(max-height:520px)]:w-[min(42rem,calc(100vw-1rem))] [@media(orientation:landscape)_and_(max-height:520px)]:grid-cols-3 [@media(orientation:landscape)_and_(max-height:520px)]:gap-4 [@media(orientation:landscape)_and_(max-height:520px)]:space-y-0 [@media(orientation:landscape)_and_(max-height:520px)]:p-4",
        CHROME.panel,
      )}
    >
      <Segmented
        legend="Theme"
        value={theme}
        options={THEMES}
        onChange={setTheme}
        stacked
        render={(value) => (
          <>
            <span
              className="size-4 shrink-0 rounded-full border border-white/35"
              style={{ backgroundColor: READER_THEMES[value].swatch }}
              aria-hidden
            />
            {READER_THEMES[value].label}
          </>
        )}
      />
      <Segmented
        legend="Text size"
        value={fontSize}
        options={["sm", "md", "lg"] as FontSize[]}
        onChange={setFontSize}
        stacked
        render={(value) => (
          <>
            <span className={cn("font-display font-semibold leading-none", SIZE_GLYPH[value])} aria-hidden>
              A
            </span>
            {FONT_SIZE_LABEL[value]}
          </>
        )}
      />
      <Segmented
        legend="Line spacing"
        value={lineHeight}
        options={["compact", "normal", "comfortable"] as LineHeight[]}
        onChange={setLineHeight}
        render={(value) => LINE_HEIGHT_LABEL[value]}
      />
    </motion.div>
  );
}

function Segmented<T extends string>({
  legend,
  value,
  options,
  onChange,
  render,
  stacked = false,
}: {
  legend: string;
  /** Icon above the label, for options whose labels are long. */
  stacked?: boolean;
  value: T;
  options: T[];
  onChange: (value: T) => void;
  render: (value: T) => ReactNode;
}) {
  const name = useId();
  return (
    <fieldset>
      <legend className="mb-2 text-[0.95rem] font-semibold text-[#BDB7AB]">{legend}</legend>
      <div className="grid grid-cols-3 gap-1 rounded-[var(--radius-control)] bg-white/[0.06] p-1">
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
                stacked ? "flex-col gap-1 py-2" : "gap-1.5",
                "text-[0.95rem] font-semibold leading-tight transition-colors",
                "hover:bg-white/10",
                // Gold fill takes on-gold text: ivory on gold is unreadable.
                "peer-checked:bg-turmeric peer-checked:text-on-gold peer-checked:hover:bg-[#F7C45F] peer-checked:shadow-[inset_0_-2px_0_rgba(0,0,0,0.18)]",
                "peer-focus-visible:outline-3 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-turmeric",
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
