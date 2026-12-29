"use client";

import { useEffect, useMemo, useState } from "react";
import toast from "react-hot-toast";
import type { Story, StoryText } from "@/types";
import { api } from "@/lib/api";
import { useLanguageStore } from "@/stores/languageStore";

/** Only a text with the same paragraphs keeps bookmarks, pictures and narration in their places. */
const fits = (story: Story, text: StoryText) =>
  text.pages.length === story.pages.length &&
  text.pages.every((page, i) => page.length === story.pages[i].content.split("\n\n").length);

/**
 * The story in the language the reader has chosen. Null while its words are on
 * the way; the English when there are none in that language.
 */
export function useStoryInLanguage(story: Story | null): Story | null {
  const known = useLanguageStore((s) => s.known);
  const language = useLanguageStore((s) => s.language);
  const say = useLanguageStore((s) => s.say);
  const [text, setText] = useState<{ id: string; words: StoryText | null } | null>(null);
  const wanted = language === "ta" ? story?.id : undefined;

  useEffect(() => {
    if (!story || !wanted || text?.id === wanted) return;
    let live = true;
    api
      .getStoryText(wanted, "ta")
      .then((words) => (fits(story, words) ? words : null))
      .catch(() => null)
      .then((words) => {
        if (!live) return;
        setText({ id: wanted, words });
        if (!words) toast(say("This story could not be opened in Tamil, so here it is in English."));
      });
    return () => {
      live = false;
    };
  }, [story, wanted, text, say]);

  return useMemo(() => {
    if (!story || !known) return null;
    if (!wanted) return story;
    if (text?.id !== story.id) return null;
    if (!text.words) return story;
    const { title, subtitle, pages } = text.words;
    return {
      ...story,
      title,
      subtitle,
      // Written in English only, and the line under the title already says it.
      summary: "",
      pages: story.pages.map((page, i) => ({ ...page, content: pages[i].join("\n\n"), imageDescription: undefined })),
    };
  }, [story, known, wanted, text]);
}
