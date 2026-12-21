import type { FontSize, LineHeight, Theme } from "@/stores/readerStore";

/**
 * Reader colour themes. Only the reading sheet follows the theme; the HUD,
 * settings and Q&A are one dark-glass skin in every theme. The light themes
 * spell out their hexes because the global tokens (ink, paper, line…) are
 * now the dark title-screen palette. Measured text/page contrast (WCAG):
 *   Night      #EEE8DC on #111015  15.5:1  (soft #BDB7AB 9.5:1)
 *   Palm leaf  #1A2150 on #F8F1DE  13.5:1  (soft #4A5280 6.6:1)
 *   Day        #1A2150 on #FFFFFF  15.3:1  (soft #4A5280 7.5:1)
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
    swatch: "#111015",
    onDark: true,
    ground: "bg-[#060608]",
    page: "bg-[#111015]",
    text: "text-[#EEE8DC]",
    soft: "text-[#BDB7AB]",
    line: "border-white/10",
    focus: "[&_:focus-visible]:outline-turmeric",
    gutterShade: "from-black/40",
  },
  palm: {
    label: "Palm leaf",
    swatch: "#F8F1DE",
    onDark: false,
    ground: "bg-[#060608]",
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
    ground: "bg-[#060608]",
    page: "bg-[#FFFFFF]",
    text: "text-[#1A2150]",
    soft: "text-[#4A5280]",
    line: "border-[#D8DBE7]",
    focus: "[&_:focus-visible]:outline-[#1A2150]",
    gutterShade: "from-[#1A2150]/[0.07]",
  },
};

/**
 * The reader's chrome (HUD bars, settings, Q&A, launchers): dark glass in
 * every theme, so it reads as one console overlay above whichever page.
 */
export const CHROME = {
  bar: "on-dark border-white/10 bg-[#0C0B0E]/80 text-[#F4EFE6] backdrop-blur-md",
  panel: "on-dark border border-white/12 bg-[#121116]/[0.94] text-[#F4EFE6] shadow-float backdrop-blur-xl",
  ghost: "text-[#F4EFE6] hover:bg-white/10",
  outline: "border border-white/20 bg-white/[0.04] text-[#F4EFE6] hover:border-white/40 hover:bg-white/10",
  soft: "text-[#BDB7AB]",
  /** Ask launchers and the selection chip. */
  launcher: "border border-turmeric/70 bg-[#121116]/90 text-[#F4EFE6] backdrop-blur-md hover:bg-[#24232B]",
  /** Cream disc behind the navy owl; a dark disc would swallow it (1.2:1). */
  owlDisc: "bg-[#F3EBD6]",
};

/** Bumped from 15/17/20: readers spend 15–20 minutes on a story. */
export const FONT_SIZE_CLASS: Record<FontSize, string> = {
  sm: "text-[18px]",
  md: "text-[20px]",
  lg: "text-[22px]",
};

export const FONT_SIZE_LABEL: Record<FontSize, string> = { sm: "Small", md: "Medium", lg: "Large" };

// Tightened from 2.0/1.85/1.65: the old scale was loose enough that paragraph
// gaps stopped reading as breaks between paragraphs. The floor then moved from
// 1.5 to 1.65 so every option stays inside DESIGN.md's 1.65–1.8 reader range.
export const LINE_HEIGHT_CLASS: Record<LineHeight, string> = {
  comfortable: "leading-[1.8]",
  normal: "leading-[1.72]",
  compact: "leading-[1.65]",
};

export const LINE_HEIGHT_LABEL: Record<LineHeight, string> = {
  compact: "Tight",
  normal: "Normal",
  comfortable: "Relaxed",
};
