import type { FontSize, LetterSpacing, LineHeight, TextPrefs, Theme, Typeface } from "@/stores/readerStore";

/**
 * Reader colour themes. Only the reading sheet follows the theme; the HUD,
 * settings and Q&A are one dark-glass skin in every theme. The light themes
 * spell out their hexes because the global tokens (ink, paper, line…) are
 * now the dark title-screen palette. Measured text/page contrast (WCAG):
 *   Night      #F3ECDD on #0E1230  15.5:1  (soft #C3C4DE 9.5:1)
 *   Palm leaf  #1A2150 on #F8F1DE  13.5:1  (soft #4A5280 6.6:1)
 *   Day        #1A2150 on #FFFFFF  15.3:1  (soft #4A5280 7.5:1)
 *   Contrast   #FFFFFF on #000000  21:1    (soft #E6E6E6 16.8:1)
 * Class strings are spelled out in full so Tailwind can see them.
 */
export interface ReaderThemeTokens {
  label: string;
  /** Swatch shown in the theme picker. */
  swatch: string;
  onDark: boolean;
  /** Behind the sheet. Always obsidian: the page is lit, the room is dark. */
  ground: string;
  page: string;
  text: string;
  soft: string;
  line: string;
  /** Focus ring inside the sheet; the global ivory ring vanishes on a light page. */
  focus: string;
  /** Inner edge of the text page in the open-book spread. */
  gutterShade: string;
}

export const READER_THEMES: Record<Theme, ReaderThemeTokens> = {
  night: {
    label: "Night",
    swatch: "#0E1230",
    onDark: true,
    ground: "bg-[#070A1F]",
    page: "bg-[#0E1230]",
    text: "text-[#F3ECDD]",
    soft: "text-[#C3C4DE]",
    line: "border-white/10",
    focus: "[&_:focus-visible]:outline-turmeric",
    gutterShade: "from-black/40",
  },
  palm: {
    label: "Palm leaf",
    swatch: "#F8F1DE",
    onDark: false,
    ground: "bg-[#070A1F]",
    page: "bg-[#F8F1DE]",
    text: "text-[#1A2150]",
    soft: "text-[#4A5280]",
    line: "border-[#DCCCA2]",
    focus: "[&_:focus-visible]:outline-[#1A2150]",
    gutterShade: "from-[#5A4A20]/10",
  },
  day: {
    label: "Day",
    swatch: "#FFFFFF",
    onDark: false,
    ground: "bg-[#070A1F]",
    page: "bg-[#FFFFFF]",
    text: "text-[#1A2150]",
    soft: "text-[#4A5280]",
    line: "border-[#D8DBE7]",
    focus: "[&_:focus-visible]:outline-[#1A2150]",
    gutterShade: "from-[#1A2150]/[0.07]",
  },
  contrast: {
    label: "High contrast",
    swatch: "#000000",
    onDark: true,
    ground: "bg-black",
    page: "bg-black",
    text: "text-white",
    soft: "text-[#E6E6E6]",
    line: "border-white/60",
    focus: "[&_:focus-visible]:outline-turmeric",
    gutterShade: "from-black",
  },
};

/**
 * The reader's chrome (HUD bars, settings, Q&A, launchers): dark glass in
 * every theme, so it reads as one console overlay above whichever page.
 */
export const CHROME = {
  bar: "on-dark border-tint/10 bg-limewash/80 text-ink backdrop-blur-md",
  panel: "on-dark border border-tint/12 bg-indigo/[0.94] text-ink light:border-line light:bg-paper shadow-float backdrop-blur-xl",
  ghost: "text-ink hover:bg-tint/10",
  outline: "border border-tint/20 bg-tint/[0.04] text-ink hover:border-tint/40 hover:bg-tint/10",
  soft: "text-ink-soft",
  /** Ask launchers and the selection chip. */
  launcher: "border border-turmeric/70 bg-indigo/90 text-ink light:bg-paper backdrop-blur-md hover:bg-indigo-raised",
  /** Cream disc behind the navy owl; a dark disc would swallow it (1.2:1). */
  owlDisc: "bg-[#F3EBD6]",
};

/**
 * In rem, so a larger default set in the browser carries through. Readers
 * spend 15–20 minutes on a story; the top two sizes are for low vision.
 */
export const FONT_SIZE_CLASS: Record<FontSize, string> = {
  sm: "text-[1.125rem]",
  md: "text-[1.25rem]",
  lg: "text-[1.4375rem]",
  xl: "text-[1.6875rem]",
  xxl: "text-[2rem]",
};

/** The open book grows from 1800px up, so the measure holds as the pages widen. */
export const BOOK_FONT_CLASS: Record<FontSize, string> = {
  sm: "text-[1.125rem] 3xl:text-[1.3125rem] 4xl:text-[1.5rem]",
  md: "text-[1.25rem] 3xl:text-[1.4375rem] 4xl:text-[1.6875rem]",
  lg: "text-[1.4375rem] 3xl:text-[1.625rem] 4xl:text-[1.875rem]",
  xl: "text-[1.6875rem] 3xl:text-[1.9375rem] 4xl:text-[2.25rem]",
  xxl: "text-[2rem] 3xl:text-[2.3125rem] 4xl:text-[2.6875rem]",
};

export const FONT_SIZE_LABEL: Record<FontSize, string> = {
  sm: "Small",
  md: "Medium",
  lg: "Large",
  xl: "Extra large",
  xxl: "Largest",
};

export const TYPEFACE_CLASS: Record<Typeface, string> = {
  book: "font-display",
  clear: "font-[family-name:var(--font-atkinson)]",
  wide: "font-[family-name:var(--font-lexend)]",
};

export const TYPEFACE_LABEL: Record<Typeface, string> = { book: "Book", clear: "Clear", wide: "Wide" };

/** "Extra" is the spacing WCAG 1.4.12 asks text to survive: 0.12em letters, 0.16em words. */
export const LETTER_SPACING_CLASS: Record<LetterSpacing, string> = {
  normal: "",
  wide: "tracking-[0.05em] [word-spacing:0.08em]",
  wider: "tracking-[0.12em] [word-spacing:0.16em]",
};

export const LETTER_SPACING_LABEL: Record<LetterSpacing, string> = { normal: "Normal", wide: "Open", wider: "Extra" };

/** Face and spacing go on the page box, not the prose, so `ch` widths follow them. */
export const faceClass = (prefs: TextPrefs) => `${TYPEFACE_CLASS[prefs.typeface]} ${LETTER_SPACING_CLASS[prefs.letterSpacing]}`;

// Tightened from 2.0/1.85/1.65: the old scale was loose enough that paragraph
// gaps stopped reading as breaks between paragraphs. The floor then moved from
// 1.5 to 1.65. "Double" is an aid for readers who lose their line.
export const LINE_HEIGHT_CLASS: Record<LineHeight, string> = {
  loose: "leading-[2.05]",
  comfortable: "leading-[1.8]",
  normal: "leading-[1.72]",
  compact: "leading-[1.65]",
};

export const LINE_HEIGHT_LABEL: Record<LineHeight, string> = {
  compact: "Tight",
  normal: "Normal",
  comfortable: "Relaxed",
  loose: "Double",
};
