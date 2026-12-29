"use client";

import {
  FormEvent,
  useLayoutEffect,
  type KeyboardEvent as ReactKeyboardEvent,
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { createPortal } from "react-dom";
import toast from "react-hot-toast";
import { AnimatePresence, motion, useDragControls } from "framer-motion";
import { Send, Loader2, X, Trash2, Volume2, Mic, ChevronDown } from "lucide-react";
import {
  api,
  type ReaderQaMeta,
  type ReaderQaStream,
  type ReaderQaStreamError,
  READER_QA_SELECTION_MAX,
} from "@/lib/api";
import { renderSafeMarkdown } from "@/lib/safe-markdown";
import { owlStrings } from "@/components/reader/owlStrings";
import { useOwlAccess } from "@/components/reader/useOwlAccess";
import { useKeyboardBox } from "@/hooks/useKeyboardBox";
import { usePhone } from "@/hooks/usePhone";
import { FLICKED_AWAY, PULLED_AWAY } from "@/components/ui/Sheet";
import { OwlGate } from "@/components/reader/OwlGate";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { type Theme } from "@/stores/readerStore";
import { CHROME } from "@/components/reader/readerTheme";
import { Story } from "@/types";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { TypingDots } from "@/components/reader/TypingDots";
import { cn } from "@/lib/utils";
import { useLanguageStore, useSay } from "@/stores/languageStore";

type QaMessage = {
  role: "user" | "assistant";
  content: string;
  /** Story pages the answer was grounded in, from the server's meta frame. */
  storyPages?: number[];
  uncertain?: boolean;
  /** Passage the question was about, shown above the reader's message. */
  passage?: string;
};

/** Trimmed, whitespace collapsed, and cut to what the endpoint accepts. */
function normaliseSelection(text: string): string {
  return text.replace(/\s+/g, " ").trim().slice(0, READER_QA_SELECTION_MAX);
}

/**
 * One dark-glass skin in every reader theme, matching the HUD, so the guide
 * reads as an overlay above the page rather than part of it. The reader's own
 * messages are a gold-tinted bubble; the guide's answers a lighter glass.
 */
const QA = {
  shell: "on-dark border-tint/12 bg-indigo/[0.94] text-ink backdrop-blur-xl light:border-line light:bg-paper",
  answer: "bg-tint/[0.06] text-ink border-tint/10",
  chip: "border-tint/20 text-ink hover:border-turmeric/70 hover:bg-tint/[0.06]",
  field: "border-tint/15 bg-indigo-night/70 text-ink focus-within:border-turmeric/80",
  soft: "text-ink-soft",
  quiet: "text-ink-soft hover:bg-tint/10 hover:text-ink",
  userBubble: "border border-turmeric/30 bg-turmeric-soft text-ink",
};

const MAX_FOLLOW_UPS = 3;
const MAX_STARTERS = 3;

interface ReaderQaHelpProps {
  story: Story;
  currentPageNumber: number;
  /** Accepted for API stability; the panel uses one dark skin in every theme. */
  theme: Theme;
  /** Floating sheet open state; the reader owns it and renders the launcher. */
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /**
   * "sheet": bottom sheet on phones and tablets. "window": a floating chat
   * window anchored bottom-right above the reader's launcher bubble (lg+).
   */
  variant?: "sheet" | "window";
  /**
   * Opening questions. Defaults to the story's model-written starters, then a
   * generic set; pass a page-aware list here once the backend provides one.
   */
  starters?: string[];
  /**
   * Text of the page being read. Reserved for page-aware answers; not sent to
   * the backend yet (it already receives `pageNumber` from currentPageNumber).
   */
  pageText?: string;
  /** Passage highlighted in the story, attached to the next question. */
  selection?: string | null;
  onSelectionClear?: () => void;
}

interface MinimalSpeechRecognition {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  maxAlternatives: number;
  onresult: (e: SpeechRecognitionEvent) => void;
  onerror: () => void;
  onend: () => void;
  start: () => void;
  stop: () => void;
  abort?: () => void;
}

type SpeechRecognitionCtor = new () => MinimalSpeechRecognition;

function subscribeToFullscreenChange(onChange: () => void) {
  document.addEventListener("fullscreenchange", onChange);
  return () => document.removeEventListener("fullscreenchange", onChange);
}

function getReaderPortalTarget(): HTMLElement | null {
  return (document.fullscreenElement as HTMLElement | null) ?? document.body;
}

function getServerPortalTarget(): null {
  return null;
}

export function ReaderQaHelp({
  story,
  currentPageNumber,
  open,
  onOpenChange,
  variant = "sheet",
  starters,
  selection = null,
  onSelectionClear,
}: ReaderQaHelpProps) {
  const say = useSay();
  const { user } = useAuthStore();
  const access = useOwlAccess(open);
  const keyboard = useKeyboardBox(open && variant === "sheet");
  const phone = usePhone() && variant === "sheet";
  const drag = useDragControls();
  const unlockAchievement = useUiStore((s) => s.unlockAchievement);
  const chatHistory = useUiStore((s) => s.chatHistory);
  const setChatHistory = useUiStore((s) => s.setChatHistory);
  const clearChatHistory = useUiStore((s) => s.clearChatHistory);
  const recordStoryOpened = useUiStore((s) => s.recordStoryOpened);

  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<QaMessage[]>(() => chatHistory[story.id] ?? []);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dailyRemaining, setDailyRemaining] = useState<number | null>(null);
  const [speaking, setSpeaking] = useState(false);
  const [listening, setListening] = useState(false);
  const [showScrollDown, setShowScrollDown] = useState(false);
  const [streamText, setStreamText] = useState("");
  const [followUps, setFollowUps] = useState<string[]>([]);

  const messagesRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const recognitionRef = useRef<MinimalSpeechRecognition | null>(null);
  const streamRef = useRef<ReaderQaStream | null>(null);
  const requestIdRef = useRef(0);
  const tamil = useLanguageStore((s) => s.language === "ta");
  const strings = useMemo(() => owlStrings(say), [say]);
  const portalTarget = useSyncExternalStore(
    subscribeToFullscreenChange,
    getReaderPortalTarget,
    getServerPortalTarget,
  );

  const canSend = input.trim().length > 0 && !loading;
  const lastUserQuestion = useMemo(
    () => [...messages].reverse().find((item) => item.role === "user")?.content ?? "",
    [messages],
  );
  const rateLimited = dailyRemaining !== null && dailyRemaining <= 0;
  const empireLabel = useMemo(
    () =>
      story.empireId
        .split("-")
        .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
        .join(" "),
    [story.empireId],
  );
  const suggestionPrompts = useMemo(() => {
    const fromProps = starters?.filter((item) => item.trim().length > 0) ?? [];
    if (fromProps.length > 0) return fromProps.slice(0, MAX_STARTERS);
    const fromStory = story.readerQaStarters?.filter((item) => item.trim().length > 0) ?? [];
    // The story's own questions are written in English.
    return (fromStory.length > 0 && !tamil ? fromStory : strings.fallbackStarters(empireLabel)).slice(0, MAX_STARTERS);
  }, [starters, story.readerQaStarters, strings, empireLabel, tamil]);

  useEffect(() => {
    recordStoryOpened(story.id);
  }, [story.id, recordStoryOpened]);

  useEffect(() => {
    return () => {
      requestIdRef.current += 1;
      streamRef.current?.abort();
      streamRef.current = null;
      const recognition = recognitionRef.current;
      recognitionRef.current = null;
      try {
        if (recognition?.abort) recognition.abort();
        else recognition?.stop();
      } catch {
        // Safari may throw when recognition has already ended.
      }
    };
  }, []);

  useEffect(() => {
    setChatHistory(story.id, messages);
  }, [messages, story.id, setChatHistory]);

  const visible = open;

  // The question box grows with its text up to its CSS max-height (about five
  // lines), then scrolls, so the start of a long question never slides away.
  useLayoutEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight}px`;
  }, [input, visible]);

  useEffect(() => {
    if (!visible) return;
    const el = messagesRef.current;
    if (!el) return;
    // The newest question goes to the top, so a long answer is read from its first line.
    const asked = el.querySelectorAll<HTMLElement>("[data-asked]");
    const latest = asked[asked.length - 1];
    el.scrollTop = latest ? latest.getBoundingClientRect().top - el.getBoundingClientRect().top + el.scrollTop - 12 : 0;
  }, [visible, messages, loading, streamText]);

  useEffect(() => {
    if (open) inputRef.current?.focus({ preventScroll: true });
  }, [open, selection, access]);

  const onScroll = () => {
    const el = messagesRef.current;
    if (!el) return;
    const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 60;
    setShowScrollDown(!nearBottom);
  };

  const scrollToBottom = () => {
    const el = messagesRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
  };

  const askQuestion = (rawQuestion: string) => {
    const finalQuestion = rawQuestion.trim();
    if (!finalQuestion || loading) return;
    if (!user || !localStorage.getItem("id_token")) {
      setError(strings.signInRequired);
      return;
    }
    if (rateLimited) {
      setError(strings.quotaReachedError);
      return;
    }

    // A new question cancels whatever is still streaming.
    streamRef.current?.abort();
    streamRef.current = null;

    const requestId = ++requestIdRef.current;
    const isStale = () => requestIdRef.current !== requestId;
    const passage = selection ? normaliseSelection(selection) : "";
    const userMessage: QaMessage = { role: "user", content: finalQuestion, ...(passage ? { passage } : {}) };
    setMessages((items) => [...items, userMessage]);
    setInput("");
    if (passage) onSelectionClear?.();
    setError("");
    setFollowUps([]);
    setStreamText("");
    setLoading(true);

    // The server persists the conversation thread, so no history is sent.
    const requestBody = {
      question: finalQuestion,
      empireId: story.empireId,
      storyTitle: story.title,
      pageNumber: currentPageNumber,
      useThread: true,
      ...(passage ? { selection: passage } : {}),
    };

    let answer = "";
    let meta: ReaderQaMeta | null = null;
    let settled = false;

    const dropUserMessage = () =>
      setMessages((items) => items.filter((item) => item !== userMessage));

    const commit = (content: string, resolved: ReaderQaMeta | null) => {
      setMessages((items) => [
        ...items,
        {
          role: "assistant",
          content,
          storyPages: resolved?.grounding?.storyPages,
          uncertain: resolved?.grounding?.uncertain,
        },
      ]);
      setFollowUps((resolved?.followUps ?? []).slice(0, MAX_FOLLOW_UPS));
      setStreamText("");
      setLoading(false);
      streamRef.current = null;
      unlockAchievement("first-question-asked");
    };

    const failWith = (message: string) => {
      setError(message);
      setStreamText("");
      setLoading(false);
      streamRef.current = null;
    };

    // Streaming failed before a single token arrived — retry once, blocking.
    const fallbackToBlocking = async () => {
      try {
        const response = await api.askReaderQuestion(story.id, requestBody);
        if (isStale()) return;
        setDailyRemaining(response.dailyRemaining);
        commit(response.answer, {
          followUps: response.followUps ?? [],
          grounding: response.grounding ?? { storyPages: [], uncertain: false },
          dailyRemaining: response.dailyRemaining,
          dailyLimit: response.dailyLimit,
          model: response.model,
          storyId: story.id,
          pageNumber: currentPageNumber,
        });
      } catch (err) {
        if (isStale()) return;
        failWith(err instanceof Error ? err.message : strings.genericError);
        dropUserMessage();
      }
    };

    streamRef.current = api.askReaderQuestionStream(story.id, requestBody, {
      onToken: (token) => {
        if (isStale() || settled) return;
        answer += token;
        setStreamText(answer);
      },
      onMeta: (payload) => {
        if (isStale()) return;
        meta = payload;
        if (typeof payload.dailyRemaining === "number") {
          setDailyRemaining(payload.dailyRemaining);
        }
      },
      onError: (streamError: ReaderQaStreamError) => {
        if (isStale() || settled) return;
        settled = true;
        if (!answer) {
          void fallbackToBlocking();
          return;
        }
        // Tokens already reached the reader: keep them and explain politely.
        commit(answer, meta);
        setError(streamError.message || strings.genericError);
      },
      onDone: () => {
        if (isStale() || settled) return;
        settled = true;
        if (!answer) {
          void fallbackToBlocking();
          return;
        }
        commit(answer, meta);
      },
    });
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    askQuestion(input);
  };

  const stopSpeaking = () => {
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
    }
  };

  const speak = (text: string) => {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    if (speaking) {
      stopSpeaking();
      return;
    }
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = strings.voiceLocale;
    utter.rate = 0.95;
    utter.pitch = 1.05;
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utter);
    setSpeaking(true);
  };

  const stopListening = () => {
    const recognition = recognitionRef.current;
    recognitionRef.current = null;
    try {
      recognition?.stop();
    } catch {
      // Safari may throw when recognition has already ended.
    } finally {
      setListening(false);
    }
  };

  const closeChat = () => {
    stopListening();
    requestIdRef.current += 1;
    streamRef.current?.abort();
    streamRef.current = null;
    setStreamText("");
    setLoading(false);
    onOpenChange(false);
  };

  const startListening = () => {
    if (typeof window === "undefined") return;
    const w = window as unknown as {
      SpeechRecognition?: SpeechRecognitionCtor;
      webkitSpeechRecognition?: SpeechRecognitionCtor;
    };
    const SR = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!SR) {
      setError(strings.voiceUnsupported);
      return;
    }
    if (listening) {
      stopListening();
      return;
    }
    const rec = new SR();
    rec.lang = strings.voiceLocale;
    rec.continuous = false;
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (e: SpeechRecognitionEvent) => {
      if (recognitionRef.current !== rec) return;
      const transcript = e.results[0]?.[0]?.transcript || "";
      setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
      recognitionRef.current = null;
      try {
        rec.stop();
      } catch {
        // Safari may already have stopped after delivering the final result.
      } finally {
        setListening(false);
      }
    };
    rec.onerror = () => {
      if (recognitionRef.current !== rec) return;
      recognitionRef.current = null;
      setListening(false);
    };
    rec.onend = () => {
      if (recognitionRef.current !== rec) return;
      recognitionRef.current = null;
      setListening(false);
    };
    recognitionRef.current = rec;
    rec.start();
    setListening(true);
  };

  const renderMarkdown = (content: string) => {
    return renderSafeMarkdown(content);
  };

  const q = QA;
  const statusLine =
    dailyRemaining === null
      ? strings.pageStatus(currentPageNumber, story.pages?.length ?? 0)
      : dailyRemaining > 0
        ? strings.questionsLeft(dailyRemaining)
        : strings.comeBackTomorrow;
  const chipClass = cn(
    "min-h-11 rounded-full border bg-transparent px-4 py-2 text-left text-[0.95rem] font-medium leading-snug transition-colors",
    q.chip,
  );

  if (!portalTarget) return null;

  const panelBody = (
    <>
          <div
            className={cn("relative flex shrink-0 items-center gap-3 border-b border-tint/10 bg-tint/[0.04] py-2 pl-3 pr-1.5", phone && "touch-none pt-5")}
            onPointerDown={(e) => {
              if (phone && !(e.target as HTMLElement).closest("button")) drag.start(e);
            }}
          >
            {phone ? <span className="absolute left-1/2 top-2 h-1.5 w-11 -translate-x-1/2 rounded-full bg-tint/25" aria-hidden /> : null}
            <span className={cn("grid size-11 shrink-0 place-items-center rounded-full ring-2 ring-turmeric/60", CHROME.owlDisc)} aria-hidden>
              <StoryOwl
                size={34}
                crown={false}
                pose={rateLimited ? "sleep" : error ? "oops" : "think"}
                animate={false}
              />
            </span>
            <div className="min-w-0 flex-1">
              <h2 className="truncate font-display text-[1.125rem] font-semibold leading-tight">{strings.panelTitle}</h2>
              <p className="truncate text-sm text-ink-soft">{statusLine}</p>
            </div>
            {access === "ready" && messages.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setMessages([]);
                  setFollowUps([]);
                  clearChatHistory(story.id);
                  api.clearReaderThread(story.id).catch((err) => {
                    console.error("Failed to clear conversation:", err);
                    toast.error(say("Cleared on this device, but our copy wasn't deleted. Try again in a moment."));
                  });
                }}
                className="grid size-11 shrink-0 place-items-center rounded-[var(--radius-control)] text-ink-soft transition-colors hover:bg-tint/10 hover:text-ink"
                aria-label={strings.clearChat}
                title={strings.clearChat}
              >
                <Trash2 className="size-5" />
              </button>
            )}
            <button
              type="button"
              onClick={closeChat}
              className="grid size-11 shrink-0 place-items-center rounded-[var(--radius-control)] transition-colors hover:bg-tint/10"
              aria-label={strings.closeChat}
            >
              <X className="size-5" />
            </button>
          </div>

          {access !== "ready" ? (
            <OwlGate access={access} page={currentPageNumber} strings={strings} />
          ) : (
          <>
          <div
            ref={messagesRef}
            onScroll={onScroll}
            className="relative min-h-0 flex-1 overflow-y-auto px-3 py-4 scrollbar-thin sm:px-4"
            role="log"
            aria-live="polite"
          >
            {messages.length === 0 && !error && !loading && !rateLimited && (
              <div>
                <p className="font-display text-[1.25rem] font-semibold leading-snug">{strings.emptyTitle}</p>
                <p className={cn("mt-1.5 text-[0.95rem] leading-relaxed", q.soft)}>
                  {strings.emptyBody} {strings.languageHint}
                </p>
                <div className="mt-4 flex flex-wrap gap-2">
                  {suggestionPrompts.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      onClick={() => askQuestion(prompt.replace(/\*/g, ""))}
                      className={chipClass}
                    >
                      {prompt.replace(/\*/g, "")}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {rateLimited && messages.length === 0 && (
              <div className="flex flex-col items-center gap-2 py-8 text-center">
                <span className={cn("grid size-20 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
                  <StoryOwl size={60} crown={false} pose="sleep" animate={false} />
                </span>
                <p className="mt-2 font-display text-[1.25rem] font-semibold">{strings.quotaSleepTitle}</p>
                <p className={cn("max-w-[17rem] text-[0.95rem]", q.soft)}>{strings.quotaSleepBody}</p>
              </div>
            )}

            <div className="space-y-1">
              {messages.map((message, index) => {
                const prev = messages[index - 1];
                const grouped = prev && prev.role === message.role;
                const isUser = message.role === "user";
                return (
                  <div
                    key={`${message.role}-${index}`}
                    data-asked={isUser || undefined}
                    className={cn("flex", isUser ? "justify-end" : "justify-start", grouped ? "pt-1" : "pt-3 first:pt-0")}
                  >
                    <div className={cn("flex max-w-[88%] flex-col gap-1", isUser ? "items-end" : "items-start")}>
                      {isUser && message.passage ? (
                        <blockquote
                          className={cn(
                            "line-clamp-2 border-r-2 border-turmeric pr-2.5 text-right font-display text-[0.95rem] leading-snug",
                            q.soft,
                          )}
                        >
                          {message.passage}
                        </blockquote>
                      ) : null}
                      <div
                        className={cn(
                          "whitespace-pre-wrap break-words rounded-2xl px-4 py-2.5 text-[1rem] leading-relaxed",
                          isUser ? cn("rounded-br-md", q.userBubble) : cn("rounded-bl-md border", q.answer),
                        )}
                      >
                        {isUser ? (
                          message.content
                        ) : (
                          <span
                            className="reader-chat-prose block max-w-none"
                            dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
                          />
                        )}
                      </div>
                      {!isUser && (message.storyPages?.length || message.uncertain) ? (
                        <p className={cn("px-1 text-sm leading-snug", q.soft)}>
                          {message.storyPages?.length ? strings.groundedInStory(message.storyPages) : null}
                          {message.storyPages?.length && message.uncertain ? ". " : null}
                          {message.uncertain ? strings.uncertainNote : null}
                        </p>
                      ) : null}
                      {!isUser && (
                        <button
                          type="button"
                          onClick={() => speak(message.content)}
                          className={cn(
                            "inline-flex min-h-11 items-center gap-1.5 rounded-full border px-3.5 text-sm font-semibold transition-colors",
                            speaking ? "border-turmeric bg-turmeric text-on-gold" : q.chip,
                          )}
                          aria-label={speaking ? strings.stopListeningAriaLabel : strings.listenAriaLabel}
                        >
                          <Volume2 className="size-4" />
                          {speaking ? strings.stopListening : strings.listen}
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {loading && (
              <div className="flex justify-start pt-3">
                {streamText ? (
                  // Plain text while tokens land; markdown once the answer is committed.
                  <div
                    className={cn(
                      "max-w-[88%] whitespace-pre-wrap break-words rounded-2xl rounded-bl-md border px-4 py-2.5 text-[1rem] leading-relaxed",
                      q.answer,
                    )}
                  >
                    {streamText}
                  </div>
                ) : (
                  <div className={cn("rounded-2xl rounded-bl-md border px-4 py-3.5", q.answer, q.soft)}>
                    <TypingDots label={strings.thinkingAriaLabel} />
                  </div>
                )}
              </div>
            )}

            {error && !rateLimited && (
              <div
                className={cn(
                  "mt-3 rounded-2xl px-4 py-3 text-[0.95rem]",
                  // Light rose on the dark madder tint: 12.4:1. Madder text there is 4.3:1.
                  "border border-madder/50 bg-madder-soft text-madder-ink",
                )}
                role="alert"
              >
                <p className="font-semibold">{strings.errorTitle}</p>
                <p className="mt-0.5">{error}</p>
                <button
                  type="button"
                  onClick={() => askQuestion(lastUserQuestion || input)}
                  className="mt-1 min-h-11 font-semibold underline underline-offset-4 hover:no-underline"
                >
                  {strings.retry}
                </button>
              </div>
            )}

            {showScrollDown && (
              <button
                type="button"
                onClick={scrollToBottom}
                className={cn(
                  "sticky bottom-0 left-1/2 grid size-11 -translate-x-1/2 place-items-center rounded-full border shadow-lift",
                  q.shell,
                )}
                aria-label={strings.scrollToLatest}
              >
                <ChevronDown className="size-5" />
              </button>
            )}
          </div>

          {followUps.length > 0 && !loading && messages[messages.length - 1]?.role === "assistant" && (
            <div className={cn("flex shrink-0 gap-2 px-3 pb-2 sm:px-4", phone ? "scrollbar-none overflow-x-auto pt-2 *:shrink-0" : "flex-wrap")}>
              {followUps.map((chip) => (
                <button key={chip} type="button" onClick={() => askQuestion(chip)} className={chipClass}>
                  {chip}
                </button>
              ))}
            </div>
          )}

          <form onSubmit={handleSubmit} className="shrink-0 border-t border-tint/10 px-3 pb-3 pt-2.5 sm:px-4">
            {selection ? (
              <div className={cn("mb-2.5 flex items-start gap-1 rounded-[var(--radius-control)] border py-2 pl-3 pr-1", q.answer)}>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold">{strings.selectionLabel}</p>
                  <blockquote className="mt-0.5 line-clamp-3 border-l-2 border-turmeric pl-2.5 font-display text-[0.95rem] leading-snug">
                    {normaliseSelection(selection)}
                  </blockquote>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    onSelectionClear?.();
                    inputRef.current?.focus({ preventScroll: true });
                  }}
                  className={cn("grid size-11 shrink-0 place-items-center rounded-[0.6rem] transition-colors", q.quiet)}
                  aria-label={strings.selectionRemove}
                >
                  <X className="size-5" />
                </button>
              </div>
            ) : null}
            <label htmlFor={`reader-qa-input-${story.id}`} className="mb-1.5 block text-sm font-semibold">
              {strings.inputLabel}
            </label>
            <div className={cn("flex items-end gap-1.5 rounded-[var(--radius-control)] border p-1", q.field)}>
              <textarea
                id={`reader-qa-input-${story.id}`}
                ref={inputRef}
                value={input}
                onChange={(event) => setInput(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault();
                    askQuestion(input);
                  }
                }}
                rows={1}
                maxLength={1200}
                className={cn(
                  "max-h-[8.75rem] min-h-11 flex-1 resize-none overflow-y-auto bg-transparent px-2.5 py-2.5 text-[1.0625rem] leading-6 outline-none focus-visible:outline-none",
                  "placeholder:text-ink-soft/80",
                )}
                placeholder={selection ? strings.selectionPlaceholder : strings.inputPlaceholder}
                aria-label={strings.inputAriaLabel}
              />
              <button
                type="button"
                onClick={startListening}
                className={cn(
                  "grid size-11 shrink-0 place-items-center rounded-[0.6rem] transition-colors",
                  listening ? "bg-madder text-on-gold" : q.quiet,
                )}
                aria-label={listening ? strings.stopVoiceInput : strings.startVoiceInput}
                aria-pressed={listening}
                title={strings.voiceInputTitle}
              >
                <Mic className="size-5" />
              </button>
              <button
                type="submit"
                disabled={!canSend}
                className="grid size-11 shrink-0 place-items-center rounded-[0.6rem] bg-turmeric text-on-gold shadow-[inset_0_-2px_0_rgba(0,0,0,0.18)] transition-colors hover:bg-[#FFC85C] disabled:cursor-not-allowed disabled:opacity-45"
                aria-label={strings.sendAriaLabel}
              >
                {loading ? <Loader2 className="size-5 animate-spin" /> : <Send className="size-5" />}
              </button>
            </div>
            <p className={cn("mt-2 text-sm leading-snug", q.soft, keyboard && "hidden")}>{strings.aiNotice}</p>
          </form>
          </>
          )}
    </>
  );

  const keyHandler = (event: ReactKeyboardEvent) => {
    event.stopPropagation();
    if (event.key === "Escape") closeChat();
  };

  if (!portalTarget) return null;

  return createPortal(
    <AnimatePresence>
      {open && (
        <motion.div
          key="reader-qa"
          data-reader-qa="true"
          role="dialog"
          aria-label={strings.panelAriaLabel}
          initial={variant === "window" ? { opacity: 0, scale: 0.94 } : phone ? { y: "100%" } : { opacity: 0, y: 16 }}
          animate={variant === "window" ? { opacity: 1, scale: 1 } : { opacity: 1, y: 0 }}
          drag={phone ? "y" : false}
          dragControls={drag}
          dragListener={false}
          dragConstraints={{ top: 0, bottom: 0 }}
          dragElastic={{ top: 0, bottom: 0.9 }}
          onDragEnd={(_, info) => {
            if (info.offset.y > PULLED_AWAY || info.velocity.y > FLICKED_AWAY) closeChat();
          }}
          exit={variant === "window" ? { opacity: 0, scale: 0.94 } : phone ? { y: "100%" } : { opacity: 0, y: 12 }}
          transition={{ duration: phone ? 0.34 : 0.18, ease: [0.22, 1, 0.36, 1] }}
          className={cn(
            "fixed z-[80] flex flex-col overflow-hidden border font-sans shadow-float",
            variant === "window"
              ? // Sits above the launcher bubble, which itself sits above the page's nav row,
                // so Previous and Next stay reachable while the window is open.
                "bottom-[13.25rem] right-6 h-[min(640px,calc(100dvh-3.5rem-14.25rem))] w-[min(24rem,calc(100vw-2rem))] origin-bottom-right rounded-[var(--radius-card)]"
              : "inset-x-2 bottom-[calc(0.5rem+env(safe-area-inset-bottom))] h-[min(640px,calc(100dvh-4.5rem))] rounded-[var(--radius-pop)] sm:inset-x-auto sm:bottom-4 sm:right-4 sm:w-[26rem] phone:inset-x-0 phone:bottom-0 phone:h-[min(82dvh,44rem)] phone:w-auto phone:rounded-b-none phone:pb-[env(safe-area-inset-bottom)]",
            q.shell,
          )}
          style={keyboard ? { top: keyboard.top + 8, bottom: "auto", height: keyboard.height - 8 } : undefined}
          onClick={(event) => event.stopPropagation()}
          onKeyDown={keyHandler}
        >
          {panelBody}
        </motion.div>
      )}
    </AnimatePresence>,
    portalTarget,
  );
}
