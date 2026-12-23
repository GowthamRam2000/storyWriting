import { Marked, marked, type Tokens } from "marked";

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

export function renderSafeMarkdown(value: string): string {
  return marked.parse(escapeHtml(value), { breaks: false, gfm: true }) as string;
}

/** A paragraph opening with a quote or dash is a spoken turn. */
const DIALOGUE_OPENER = /^\s*(?:["“”'‘’]|—|--)/;

/** Above this, a paragraph carries enough text to stand as its own block. */
const BEAT_MAX_WORDS = 12;

export type ParagraphKind = "rs-dialogue" | "rs-beat" | "rs-para";

/**
 * Story prose is ~31% short blocks, and roughly two thirds of those are
 * dialogue turns that belong on their own line. Uniform paragraph margins
 * space a two-word reply like a hundred-word paragraph, which fragments the
 * page. Tagging the kind lets CSS give each its own rhythm.
 */
export function classifyParagraph(text: string): ParagraphKind {
  if (DIALOGUE_OPENER.test(text)) return "rs-dialogue";
  const words = text.trim().split(/\s+/).filter(Boolean).length;
  if (words > 0 && words <= BEAT_MAX_WORDS) return "rs-beat";
  return "rs-para";
}

/**
 * Straight marks to typographic ones. Runs on already-escaped source, before
 * markdown parsing — story prose has no code spans or link targets for the
 * quote rules to damage, and the HTML entities left by escaping contain none
 * of these characters.
 */
export function applySmartTypography(value: string): string {
  return value
    .replace(/\.\.\./g, "…")
    .replace(/(^|[\s([{—-])"(?=\S)/gm, "$1“")
    .replace(/"/g, "”")
    .replace(/(\p{L})'(\p{L})/gu, "$1’$2")
    .replace(/(^|[\s([{—])'/gm, "$1‘")
    .replace(/'/g, "’");
}

const storyMarked = new Marked({
  breaks: false,
  gfm: true,
  renderer: {
    paragraph(this: { parser: { parseInline: (tokens: Tokens.Paragraph["tokens"]) => string } }, token: Tokens.Paragraph) {
      return `<p class="${classifyParagraph(token.text)}">${this.parser.parseInline(token.tokens)}</p>\n`;
    },
  },
});

/**
 * Reader-only variant of {@link renderSafeMarkdown}: same escape-then-parse
 * safety model, plus paragraph-kind classes and book typography. Kept separate
 * so the Q&A chat bubbles keep their own plain rendering.
 */
export function renderStoryMarkdown(value: string): string {
  return storyMarked.parse(applySmartTypography(escapeHtml(value))) as string;
}
