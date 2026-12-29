"use client";

import type { Say } from "@/stores/languageStore";

/**
 * User-visible copy for Lolita, the reader Q&A guide. Plain and warm: no
 * exclamation marks, no mascot chatter (DESIGN.md, Voice). Written in
 * English here; the Tamil for each line is in lib/tamil.ts.
 */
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

const en = {
  owlName: "Lolita",
  voiceLocale: "en-IN",
  panelTitle: "Ask about this story",
  panelAriaLabel: "Ask about this story: questions answered by Lolita, the story guide",
  launcherOpen: "Ask about this story",
  launcherClose: "Close",
  comeBackTomorrow: "No questions left today. More tomorrow.",
  emptyTitle: "Curious about something in the story?",
  emptyBody:
    "Ask about the people, places, words and customs behind it. Lolita answers from the story and from history, and says when historians are unsure.",
  languageHint: "You can ask in English, Hindi, Tamil or any Indian language.",
  selectionLabel: "About this passage:",
  selectionRemove: "Remove the passage",
  selectionPlaceholder: "What do you want to know about this?",
  askAboutSelection: "Ask about this",
  signInRequired: "Sign in to ask a question about this story.",
  aiNotice: "Lolita is an AI and can be wrong. Please don't type personal details.",
  gateSignedOutTitle: "Asking needs an adult's account",
  gateSignedOutBody:
    "Lolita is an AI guide, so questions are for account holders aged 18 and over. Reading together? A parent can sign in and ask with you. The story itself is open to everyone.",
  gateConsentTitle: "One thing before you ask",
  gateConsentBody: "Our terms and privacy policy have changed. Look them over in your profile, then come back to your question.",
  gateMinorTitle: "Questions are now for adults' accounts",
  gateMinorBody: "Every story is still open to you, with no account needed. Ask a parent if you'd like to put a question to Lolita together.",
  gateEmailTitle: "Confirm your email first",
  quotaReachedError:
    "You have used all of today's questions. You can ask more tomorrow.",
  quotaSleepTitle: "That's all the questions for today",
  quotaSleepBody: "Come back tomorrow to ask more about the story.",
  genericError: "The answer didn't come through. Check your connection and try again.",
  errorTitle: "Lolita couldn't answer that",
  retry: "Try again",
  voiceUnsupported: "Voice input doesn't work in this browser. Try Chrome, or type your question.",
  uncertainNote: "Historians aren't fully sure about this.",
  inputLabel: "Your question",
  inputPlaceholder: "Why was the temple built?",
  inputAriaLabel: "Your question about the story",
  sendAriaLabel: "Send question",
  clearChat: "Clear the conversation",
  closeChat: "Close questions",
  scrollToLatest: "Scroll to the latest answer",
  thinkingAriaLabel: "Lolita is writing an answer",
  listen: "Listen",
  stopListening: "Stop",
  listenAriaLabel: "Read the answer aloud",
  stopListeningAriaLabel: "Stop reading aloud",
  voiceInputTitle: "Speak your question",
  startVoiceInput: "Speak your question",
  stopVoiceInput: "Stop listening",
};

/** The guide's words in the reader's language. */
export function owlStrings(say: Say): OwlStrings {
  const said = Object.fromEntries(Object.entries(en).map(([key, words]) => [key, typeof words === "string" ? say(words) : words]));
  return {
    ...(said as unknown as OwlStrings),
    pageStatus: (page) => say("Lolita, on part {0}", page),
    questionsLeft: (remaining) => (remaining === 1 ? say("1 question left today") : say("{0} questions left today", remaining)),
    groundedInStory: (pages) =>
      pages.length === 1 ? say("Based on part {0} of the story", pages[0]) : say("Based on parts {0} of the story", pages.join(", ")),
    fallbackStarters: (empire) => [
      say("Who ruled the {0}?", empire),
      say("What does *empire* mean?"),
      say("Where was the {0}?", empire),
      say("What is one surprising fact about the {0}?", empire),
      say("How did people live in the {0}?", empire),
    ],
  };
}
