"use client";

/**
 * User-visible copy for Pranzita, the reader Q&A guide. Plain and warm: no
 * exclamation marks, no mascot chatter (DESIGN.md, Voice). Kept out of the component so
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
  /** The guide answers in the reader's language and script. */
  languageHint: string;
  selectionLabel: string;
  selectionRemove: string;
  selectionPlaceholder: string;
  /** Floating chip shown next to a passage the reader highlights. */
  askAboutSelection: string;
  fallbackStarters: (empireLabel: string) => string[];
  signInRequired: string;
  /** Always shown above the question box: the reader is talking to a machine. */
  aiNotice: string;
  gateSignedOutTitle: string;
  gateSignedOutBody: string;
  gateConsentTitle: string;
  gateConsentBody: string;
  gateMinorTitle: string;
  gateMinorBody: string;
  gateEmailTitle: string;
  quotaReachedError: string;
  quotaSleepTitle: string;
  quotaSleepBody: string;
  genericError: string;
  errorTitle: string;
  retry: string;
  voiceUnsupported: string;
  groundedInStory: (pages: number[]) => string;
  uncertainNote: string;
  /** Visible label above the question box. */
  inputLabel: string;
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
  panelTitle: "Ask about this story",
  panelAriaLabel: "Ask about this story: questions answered by Pranzita, the story guide",
  launcherOpen: "Ask about this story",
  launcherClose: "Close",
  pageStatus: (page) => `Pranzita, on page ${page}`,
  questionsLeft: (remaining) =>
    remaining === 1 ? "1 question left today" : `${remaining} questions left today`,
  comeBackTomorrow: "No questions left today. More tomorrow.",
  emptyTitle: "Curious about something in the story?",
  emptyBody:
    "Ask about the people, places, words and customs behind it. Pranzita answers from the story and from history, and says when historians are unsure.",
  languageHint: "You can ask in English, Hindi, Tamil or any Indian language.",
  selectionLabel: "About this passage:",
  selectionRemove: "Remove the passage",
  selectionPlaceholder: "What do you want to know about this?",
  askAboutSelection: "Ask about this",
  fallbackStarters: (empireLabel) => [
    `Who ruled the ${empireLabel}?`,
    "What does *empire* mean?",
    `Where was the ${empireLabel}?`,
    `What is one surprising fact about the ${empireLabel}?`,
    `How did people live in the ${empireLabel}?`,
  ],
  signInRequired: "Sign in to ask a question about this story.",
  aiNotice: "Pranzita is an AI and can be wrong. Please don't type personal details.",
  gateSignedOutTitle: "Asking needs an adult's account",
  gateSignedOutBody:
    "Pranzita is an AI guide, so questions are for account holders aged 18 and over. Reading together? A parent can sign in and ask with you. The story itself is open to everyone.",
  gateConsentTitle: "One thing before you ask",
  gateConsentBody: "Our terms and privacy policy have changed. Look them over in your profile, then come back to your question.",
  gateMinorTitle: "Questions are now for adults' accounts",
  gateMinorBody: "Every story is still open to you, with no account needed. Ask a parent if you'd like to put a question to Pranzita together.",
  gateEmailTitle: "Confirm your email first",
  quotaReachedError:
    "You have used all of today's questions. You can ask more tomorrow.",
  quotaSleepTitle: "That's all the questions for today",
  quotaSleepBody: "Come back tomorrow to ask more about the story.",
  genericError: "The answer didn't come through. Check your connection and try again.",
  errorTitle: "Pranzita couldn't answer that",
  retry: "Try again",
  voiceUnsupported: "Voice input doesn't work in this browser. Try Chrome, or type your question.",
  groundedInStory: (pages) =>
    pages.length === 1
      ? `Based on page ${pages[0]} of the story`
      : `Based on pages ${pages.join(", ")} of the story`,
  uncertainNote: "Historians aren't fully sure about this.",
  inputLabel: "Your question",
  inputPlaceholder: "Why was the temple built?",
  inputAriaLabel: "Your question about the story",
  sendAriaLabel: "Send question",
  clearChat: "Clear the conversation",
  closeChat: "Close questions",
  scrollToLatest: "Scroll to the latest answer",
  thinkingAriaLabel: "Pranzita is writing an answer",
  listen: "Listen",
  stopListening: "Stop",
  listenAriaLabel: "Read the answer aloud",
  stopListeningAriaLabel: "Stop reading aloud",
  voiceInputTitle: "Speak your question",
  startVoiceInput: "Speak your question",
  stopVoiceInput: "Stop listening",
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
