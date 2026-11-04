import type { FontSize, LineHeight, Theme } from "@/stores/readerStore";

/**
 * Reader colour themes. Measured text/page contrast (WCAG):
 *   Palm leaf  ink #1A2150 on #F8F1DE  13.5:1  (ink-soft 6.6:1)
 *   Day        ink #1A2150 on #FFFFFF  15.3:1  (ink-soft 7.5:1)
 *   Night      #E6E4F0 on #1A2147      12.4:1  (on-dark-soft 8.5:1)
 * Class strings are spelled out in full so Tailwind can see them.
 */
export interface ReaderThemeTokens {
  label: string;
  /** Swatch shown in the theme picker. */
  swatch: string;
  onDark: boolean;
  ground: string;
  page: string;
  text: string;
  soft: string;
  line: string;
  /** Progress track and segmented-control well. */
  track: string;
  /** Icon buttons in the top bar and other quiet controls. */
  ghost: string;
  /** Secondary buttons (Previous, Start from the beginning). */
  outline: string;
  /** Raised surfaces: the settings popover. */
  popover: string;
  /** Inner edge of the text page in the open-book spread. */
  gutterShade: string;
}

export const READER_THEMES: Record<Theme, ReaderThemeTokens> = {
  palm: {
    label: "Palm leaf",
    swatch: "#F8F1DE",
    onDark: false,
    ground: "bg-[#EDE2C4]",
    page: "bg-[#F8F1DE]",
    text: "text-ink",
    soft: "text-ink-soft",
    line: "border-[#DCCCA2]",
    track: "bg-[#E8DCBA]",
    ghost: "text-ink hover:bg-[#EDE2C4]",
    outline: "border border-[#D2BF8E] bg-transparent text-ink hover:border-[#B9A26C] hover:bg-[#EFE5CA]",
    popover: "border-[#DCCCA2] bg-paper text-ink",
    gutterShade: "from-[#5A4A20]/10",
  },
  day: {
    label: "Day",
    swatch: "#FFFFFF",
    onDark: false,
    ground: "bg-limewash",
    page: "bg-paper",
    text: "text-ink",
    soft: "text-ink-soft",
    line: "border-line",
    track: "bg-limewash-deep",
    ghost: "text-ink hover:bg-limewash-deep",
    outline: "border border-line bg-paper text-ink hover:border-ink-faint hover:bg-limewash",
    popover: "border-line bg-paper text-ink",
    gutterShade: "from-ink/[0.07]",
  },
  night: {
    label: "Night",
    swatch: "#1A2147",
    onDark: true,
    ground: "bg-indigo-night",
    page: "bg-[#1A2147]",
    text: "text-[#E6E4F0]",
    soft: "text-on-dark-soft",
    line: "border-white/12",
    track: "bg-white/10",
    ghost: "text-[#E6E4F0] hover:bg-white/10",
    outline: "border border-white/25 bg-transparent text-[#E6E4F0] hover:border-white/45 hover:bg-white/10",
    popover: "border-white/15 bg-indigo-raised text-[#E6E4F0]",
    gutterShade: "from-black/30",
  },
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
