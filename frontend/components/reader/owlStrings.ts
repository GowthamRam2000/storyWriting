"use client";

/**
 * User-visible copy for Pranzita, the reader Q&A owl. Kept out of the component so
 * new locales only need a new entry in `OWL_STRINGS`.
 */
export type OwlLocale = "en";

export interface OwlStrings {
  /** Owl persona name, reused inside the other strings. */
  owlName: string;
  /** BCP-47 tag handed to SpeechRecognition and SpeechSynthesis. */
  voiceLocale: string;
  panelTitle: string;
  panelAriaLabel: string;
  launcherOpen: string;
  launcherClose: string;
  pageStatus: (page: number, total: number) => string;
  questionsLeft: (remaining: number) => string;
  comeBackTomorrow: string;
  emptyTitle: string;
  emptyBody: string;
  fallbackStarters: (empireLabel: string) => string[];
  signInRequired: string;
  quotaReachedError: string;
  quotaSleepTitle: string;
  quotaSleepBody: string;
  genericError: string;
  errorTitle: string;
  retry: string;
  voiceUnsupported: string;
  groundedInStory: (pages: number[]) => string;
  uncertainNote: string;
  inputPlaceholder: string;
  inputAriaLabel: string;
  sendAriaLabel: string;
  clearChat: string;
  closeChat: string;
  scrollToLatest: string;
  thinkingAriaLabel: string;
  listen: string;
  stopListening: string;
  listenAriaLabel: string;
  stopListeningAriaLabel: string;
  voiceInputTitle: string;
  startVoiceInput: string;
  stopVoiceInput: string;
}

const en: OwlStrings = {
  owlName: "Pranzita",
  voiceLocale: "en-IN",
  panelTitle: "Ask Pranzita",
  panelAriaLabel: "Ask Pranzita — story helper chat",
  launcherOpen: "Ask Pranzita",
  launcherClose: "Close",
  pageStatus: (page, total) => `Page ${page} of ${total}`,
  questionsLeft: (remaining) =>
    remaining === 1 ? "1 question left today ✨" : `${remaining} questions left today ✨`,
  comeBackTomorrow: "Come back tomorrow for more ✨",
  emptyTitle: "Ask Pranzita about the history behind the story!",
  emptyBody:
    "Pranzita explains the people, places, words, and culture behind the tale — and says so when historians are uncertain.",
  fallbackStarters: (empireLabel) => [
    `Who ruled the ${empireLabel}?`,
    "What does *empire* mean?",
    `Where was the ${empireLabel}?`,
    `Share a ${empireLabel} fun fact!`,
    `How did people live in the ${empireLabel}?`,
  ],
  signInRequired: "Please sign in to ask Pranzita a question.",
  quotaReachedError:
    "Pranzita has answered all your questions for today. Come back tomorrow for more!",
  quotaSleepTitle: "Pranzita is resting for today!",
  quotaSleepBody:
    "Come back tomorrow and Pranzita will answer more of your questions. ✨",
  genericError: "Pranzita can't answer right now.",
  errorTitle: "Hmm, Pranzita couldn't answer that.",
  retry: "Try again",
  voiceUnsupported: "Voice input isn't supported on this browser. Try Chrome.",
  groundedInStory: (pages) =>
    pages.length === 1
      ? `From this story — page ${pages[0]}`
      : `From this story — pages ${pages.join(", ")}`,
  uncertainNote: "Pranzita isn't fully sure about this one.",
  inputPlaceholder: "Ask Pranzita about the history behind this story...",
  inputAriaLabel: "Ask Pranzita a question",
  sendAriaLabel: "Send question to Pranzita",
  clearChat: "Clear chat",
  closeChat: "Close chat",
  scrollToLatest: "Scroll to latest message",
  thinkingAriaLabel: "Pranzita is thinking",
  listen: "Listen",
  stopListening: "Stop",
  listenAriaLabel: "Read answer aloud",
  stopListeningAriaLabel: "Stop reading aloud",
  voiceInputTitle: "Voice input",
  startVoiceInput: "Start voice input",
  stopVoiceInput: "Stop voice input",
};

const OWL_STRINGS: Record<OwlLocale, OwlStrings> = { en };

const DEFAULT_LOCALE: OwlLocale = "en";

function isOwlLocale(value: string): value is OwlLocale {
  return value in OWL_STRINGS;
}

/** Base language tag of the browser preference; "en" when unavailable. */
export function getOwlLocale(): OwlLocale {
  if (typeof navigator === "undefined") return DEFAULT_LOCALE;
  const base = (navigator.language || "").split("-")[0]?.toLowerCase() ?? "";
  return isOwlLocale(base) ? base : DEFAULT_LOCALE;
}

export function getOwlStrings(locale: OwlLocale = getOwlLocale()): OwlStrings {
  return OWL_STRINGS[locale] ?? OWL_STRINGS[DEFAULT_LOCALE];
}
