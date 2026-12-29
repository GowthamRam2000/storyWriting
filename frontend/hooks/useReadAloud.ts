"use client";

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";
import { useLanguageStore } from "@/stores/languageStore";

const SENTENCE_MARK = "read-sentence";
const WORD_MARK = "read-word";

interface Sentence {
  text: string;
  /** Start of each character run, so a spoken offset maps back to the page. */
  range: (from: number, to: number) => Range;
}

/** Sentences of the prose in reading order, as live ranges: the page's own markup is never touched. */
function sentencesIn(root: HTMLElement): Sentence[] {
  const out: Sentence[] = [];
  root.querySelectorAll<HTMLElement>("p, li, h1, h2, h3, h4").forEach((block) => {
    if (block.querySelector("p")) return;
    const nodes: { node: Text; start: number }[] = [];
    let text = "";
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode as Text;
      nodes.push({ node, start: text.length });
      text += node.data;
    }
    if (!text.trim()) return;
    const at = (offset: number): [Text, number] => {
      let hit = nodes[0];
      for (const n of nodes) if (n.start <= offset) hit = n;
      return [hit.node, Math.min(offset - hit.start, hit.node.length)];
    };
    const pieces =
      typeof Intl.Segmenter === "function"
        ? [...new Intl.Segmenter("en", { granularity: "sentence" }).segment(text)].map((s) => ({ from: s.index, text: s.segment }))
        : [{ from: 0, text }];
    for (const piece of pieces) {
      if (!/[\p{L}\p{N}]/u.test(piece.text)) continue;
      const length = piece.text.trimEnd().length;
      out.push({
        text: piece.text,
        range: (from, to) => {
          const r = document.createRange();
          r.setStart(...at(piece.from + Math.min(from, length)));
          r.setEnd(...at(piece.from + Math.min(to, length)));
          return r;
        },
      });
    }
  });
  return out;
}

function mark(name: string, range: Range | null) {
  if (typeof Highlight === "undefined" || !CSS.highlights) return;
  if (range) CSS.highlights.set(name, new Highlight(range));
  else CSS.highlights.delete(name);
}

const inTamil = () => useLanguageStore.getState().language === "ta";

/** An Indian English voice says the names in these stories best; any English one will do. */
function pickVoice(): SpeechSynthesisVoice | null {
  const voices = window.speechSynthesis.getVoices();
  if (inTamil()) return voices.find((v) => /^ta/i.test(v.lang)) ?? null;
  return (
    voices.find((v) => /^en[-_]IN/i.test(v.lang)) ??
    voices.find((v) => /^en[-_]GB/i.test(v.lang)) ??
    voices.find((v) => /^en/i.test(v.lang)) ??
    null
  );
}

interface Options {
  /** The prose now on the page, and the box it can be seen through. */
  getPage: () => { prose: HTMLElement; view: HTMLElement } | null;
  rate: number;
  /** Bring this range on screen: turn a leaf, or scroll. */
  onReach: (range: Range) => void;
  /** The page has been read to its end. Return true if another one follows. */
  onPageEnd: () => boolean;
  onError: () => void;
}

/**
 * Reads the page aloud with the device's own voice, one sentence at a time so
 * it can stop, change speed and pick up again anywhere. The sentence being
 * spoken is highlighted, and the word too where the voice reports it.
 */
export function useReadAloud(options: Options) {
  const live = useRef(options);
  useEffect(() => {
    live.current = options;
  });
  const [reading, setReading] = useState(false);
  // Every start or stop takes a new number; callbacks from older speech see they are stale.
  const run = useRef(0);
  const settle = useRef<ReturnType<typeof setTimeout>>(undefined);
  const supported = useSyncExternalStore(
    () => () => {},
    () => "speechSynthesis" in window,
    () => false,
  );

  const halt = useCallback(() => {
    run.current += 1;
    clearTimeout(settle.current);
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    mark(SENTENCE_MARK, null);
    mark(WORD_MARK, null);
  }, []);

  const stop = useCallback(() => {
    halt();
    setReading(false);
  }, [halt]);

  const begin = useCallback(() => {
    halt();
    const mine = run.current;
    const page = live.current.getPage();
    if (!page) return setReading(false);
    const list = sentencesIn(page.prose);
    const box = page.view.getBoundingClientRect();
    // Start with what can be seen, not always at the top of the page.
    const first = list.findIndex((s) => {
      const r = s.range(0, 1).getBoundingClientRect();
      return r.left >= box.left - 1 && r.left < box.right && r.top >= box.top - 1 && r.top < box.bottom;
    });
    const speak = (i: number) => {
      if (mine !== run.current) return;
      const sentence = list[i];
      if (!sentence) {
        mark(SENTENCE_MARK, null);
        mark(WORD_MARK, null);
        if (!live.current.onPageEnd()) stop();
        return;
      }
      const utterance = new SpeechSynthesisUtterance(sentence.text);
      const voice = pickVoice();
      if (voice) utterance.voice = voice;
      utterance.lang = voice?.lang ?? (inTamil() ? "ta-IN" : "en-IN");
      utterance.rate = live.current.rate;
      utterance.onstart = () => {
        if (mine !== run.current) return;
        mark(WORD_MARK, null);
        mark(SENTENCE_MARK, sentence.range(0, sentence.text.length));
        live.current.onReach(sentence.range(0, 1));
      };
      utterance.onboundary = (e) => {
        if (mine !== run.current || e.name === "sentence") return;
        const word = /^[\p{L}\p{N}'’-]+/u.exec(sentence.text.slice(e.charIndex))?.[0].length ?? 0;
        if (!word) return;
        const range = sentence.range(e.charIndex, e.charIndex + word);
        mark(WORD_MARK, range);
        // A long sentence can run over the leaf.
        live.current.onReach(range);
      };
      utterance.onend = () => speak(i + 1);
      utterance.onerror = (e) => {
        if (mine !== run.current || e.error === "canceled" || e.error === "interrupted") return;
        stop();
        live.current.onError();
      };
      window.speechSynthesis.speak(utterance);
    };
    setReading(true);
    speak(Math.max(0, first));
  }, [halt, stop]);

  /** The page moved under the voice: go on from what is now showing, once it has settled. */
  const resync = useCallback(
    (delay: number) => {
      halt();
      settle.current = setTimeout(begin, delay);
    },
    [halt, begin],
  );

  const toggle = useCallback(() => (reading ? stop() : begin()), [reading, stop, begin]);

  // Speech outlives the page unless it is told to stop.
  useEffect(() => {
    window.addEventListener("pagehide", halt);
    return () => {
      window.removeEventListener("pagehide", halt);
      halt();
    };
  }, [halt]);

  return { supported, reading, toggle, stop, resync };
}
