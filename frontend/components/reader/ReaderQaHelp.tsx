"use client";

import {
  FormEvent,
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion } from "framer-motion";
import {
  HelpCircle,
  MessageCircle,
  Send,
  Sparkles,
  X,
  Trash2,
  Volume2,
  Mic,
  ChevronDown,
} from "lucide-react";
import {
  api,
  type ReaderQaMeta,
  type ReaderQaStream,
  type ReaderQaStreamError,
} from "@/lib/api";
import { renderSafeMarkdown } from "@/lib/safe-markdown";
import { getOwlStrings } from "@/components/reader/owlStrings";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { type Theme } from "@/stores/readerStore";
import { Story } from "@/types";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { ChatSkeleton } from "@/components/ui/Skeleton";

type QaMessage = {
  role: "user" | "assistant";
  content: string;
  /** Story pages the answer was grounded in, from the server's meta frame. */
  storyPages?: number[];
  uncertain?: boolean;
};

const shellClass: Record<Theme, string> = {
  parchment: "bg-[#FFF8F0] text-[#2C2416] border-[#D4C5B0]",
  white: "bg-white text-gray-900 border-gray-200",
  dark: "bg-[#1E1E1E] text-[#E0D8C8] border-gray-700",
  kids: "bg-white/95 text-[#2C2416] border-candy/30",
};

const subtleClass: Record<Theme, string> = {
  parchment: "bg-[#F5EBD0] border-[#D4C5B0]",
  white: "bg-gray-50 border-gray-200",
  dark: "bg-[#141414] border-gray-700",
  kids: "bg-gradient-to-br from-saffron/10 to-candy/10 border-saffron/20",
};

const CHIP_COLORS = ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0"];

const MAX_FOLLOW_UPS = 3;

interface ReaderQaHelpProps {
  story: Story;
  currentPageNumber: number;
  theme: Theme;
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

function KidTypingDots({ label }: { label: string }) {
  return (
    <span className="inline-flex items-center gap-1.5" aria-label={label} role="status">
      {CHIP_COLORS.slice(0, 3).map((c, i) => (
        <span
          key={i}
          className="inline-block h-2 w-2 rounded-full"
          style={{
            backgroundColor: c,
            animation: `typing-dot 1.2s ease-in-out ${i * 0.18}s infinite`,
          }}
        />
      ))}
    </span>
  );
}

export function ReaderQaHelp({ story, currentPageNumber, theme }: ReaderQaHelpProps) {
  const { user } = useAuthStore();
  const unlockAchievement = useUiStore((s) => s.unlockAchievement);
  const chatHistory = useUiStore((s) => s.chatHistory);
  const setChatHistory = useUiStore((s) => s.setChatHistory);
  const clearChatHistory = useUiStore((s) => s.clearChatHistory);
  const recordStoryOpened = useUiStore((s) => s.recordStoryOpened);

  const [open, setOpen] = useState(false);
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
  const recognitionRef = useRef<MinimalSpeechRecognition | null>(null);
  const streamRef = useRef<ReaderQaStream | null>(null);
  const requestIdRef = useRef(0);
  const strings = useMemo(() => getOwlStrings(), []);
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
    const starters = story.readerQaStarters?.filter((item) => item.trim().length > 0) ?? [];
    return starters.length > 0 ? starters : strings.fallbackStarters(empireLabel);
  }, [story.readerQaStarters, strings, empireLabel]);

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

  useEffect(() => {
    if (!open) return;
    const el = messagesRef.current;
    if (!el) return;
    el.scrollTop = el.scrollHeight;
  }, [open, messages, loading, streamText]);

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
    const userMessage: QaMessage = { role: "user", content: finalQuestion };
    setMessages((items) => [...items, userMessage]);
    setInput("");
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
    setOpen(false);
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

  const accentColor = theme === "kids" ? "#FF5C8A" : "#FF9933";

  if (!portalTarget) return null;

  return createPortal(
    <div
      data-reader-qa="true"
      className="pointer-events-none fixed inset-x-3 bottom-[calc(4.25rem+env(safe-area-inset-bottom))] z-[80] sm:left-auto sm:right-5 sm:w-[min(410px,calc(100vw-2.5rem))] sm:bottom-16"
      onClick={(event) => event.stopPropagation()}
      onKeyDown={(event) => {
        event.stopPropagation();
        if (event.key === "Escape") closeChat();
      }}
    >
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 24, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 18, scale: 0.96 }}
            transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
            className={`pointer-events-auto mb-3 flex h-[min(570px,calc(100dvh-8.5rem))] max-h-[calc(100dvh-8.5rem)] w-full origin-bottom flex-col overflow-hidden rounded-card border-2 shadow-sticker-lg sm:origin-bottom-right ${shellClass[theme]}`}
            role="dialog"
            aria-label={strings.panelAriaLabel}
          >
            {/* Header */}
            <div className="flex items-center justify-between border-b border-current/10 px-4 py-3">
              <div className="flex min-w-0 items-center gap-2.5">
                <motion.div
                  className="shrink-0"
                  animate={{ rotate: [0, -5, 5, 0] }}
                  transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                >
                  <StoryOwl
                    size={36}
                    pose={loading ? "think" : rateLimited ? "sleep" : error ? "oops" : "think"}
                    followCursor
                  />
                </motion.div>
                <div className="min-w-0">
                  <h3 className="truncate text-sm font-bold font-baloo">{strings.panelTitle}</h3>
                  <p className="truncate text-[11px] opacity-60 font-semibold">
                    {dailyRemaining === null
                      ? strings.pageStatus(currentPageNumber, story.pages?.length ?? 0)
                      : dailyRemaining > 0
                      ? strings.questionsLeft(dailyRemaining)
                      : strings.comeBackTomorrow}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                {messages.length > 0 && (
                  <button
                    type="button"
                    onClick={() => {
                      setMessages([]);
                      setFollowUps([]);
                      clearChatHistory(story.id);
                    }}
                    className="rounded-lg p-1.5 opacity-65 transition hover:bg-black/5 hover:opacity-100 dark:hover:bg-white/10"
                    aria-label={strings.clearChat}
                    title={strings.clearChat}
                  >
                    <Trash2 size={16} />
                  </button>
                )}
                <button
                  type="button"
                  onClick={closeChat}
                  className="rounded-lg p-1.5 opacity-65 transition hover:bg-black/5 hover:opacity-100 dark:hover:bg-white/10"
                  aria-label={strings.closeChat}
                >
                  <X size={17} />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div
              ref={messagesRef}
              onScroll={onScroll}
              className="relative flex-1 space-y-3 overflow-y-auto px-3 py-3 scrollbar-thin sm:px-4"
              role="log"
              aria-live="polite"
            >
              {messages.length === 0 && !error && !loading && !rateLimited && (
                <div className={`rounded-2xl border-2 px-3 py-3 text-sm shadow-sticker ${subtleClass[theme]}`}>
                  <div className="mb-2 flex items-center gap-2 font-bold">
                    <MessageCircle size={15} style={{ color: accentColor }} />
                    {strings.emptyTitle}
                  </div>
                  <p className="mb-2 text-[11px] leading-snug opacity-70">{strings.emptyBody}</p>
                  <div className="flex flex-wrap gap-2">
                    {suggestionPrompts.map((prompt) => (
                      <motion.button
                        key={prompt}
                        type="button"
                        whileHover={{ scale: 1.06, y: -1 }}
                        whileTap={{ scale: 0.96 }}
                        onClick={() => askQuestion(prompt.replace(/\*/g, ""))}
                        className={`rounded-full border-2 px-2.5 py-1 text-left text-[11px] font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron ${
                          theme === "dark"
                            ? "border-white/30 bg-white/5 text-white hover:bg-white/10"
                            : "border-stone-300 bg-white/75 text-ink hover:border-saffron/60 hover:bg-white"
                        }`}
                      >
                        {prompt}
                      </motion.button>
                    ))}
                  </div>
                </div>
              )}

              {messages.length === 0 && loading && <ChatSkeleton />}

              {/* Rate-limited state — owl sleeping */}
              {rateLimited && messages.length === 0 && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="flex flex-col items-center gap-2 py-8 text-center"
                >
                  <motion.div
                    animate={{ y: [0, -4, 0] }}
                    transition={{ duration: 2.5, repeat: Infinity, ease: "easeInOut" }}
                  >
                    <StoryOwl size={72} pose="sleep" />
                  </motion.div>
                  <p className="font-baloo font-bold text-ink">{strings.quotaSleepTitle}</p>
                  <p className="text-sm text-ink-soft max-w-[260px]">{strings.quotaSleepBody}</p>
                </motion.div>
              )}

              {messages.map((message, index) => {
                const prev = messages[index - 1];
                const grouped = prev && prev.role === message.role;
                return (
                  <div
                    key={`${message.role}-${index}`}
                    className={`flex ${message.role === "user" ? "justify-end" : "justify-start"} ${grouped ? "mt-1" : "mt-3"}`}
                  >
                    {message.role === "assistant" && !grouped && (
                      <motion.div
                        className="mr-2 mt-1 shrink-0"
                        initial={{ scale: 0.6, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        transition={{ type: "spring", stiffness: 300, damping: 15 }}
                      >
                        <StoryOwl
                          size={26}
                          crown={false}
                          pose={message.uncertain ? "oops" : "think"}
                        />
                      </motion.div>
                    )}
                    <div className="flex max-w-[85%] flex-col gap-1">
                      <motion.div
                        initial={{ opacity: 0, y: 8, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        transition={{ type: "spring", stiffness: 300, damping: 18 }}
                        className={`whitespace-pre-wrap break-words rounded-2xl px-3.5 py-2 text-sm leading-relaxed shadow-sticker ${
                          message.role === "user"
                            ? "rounded-br-md text-white"
                            : `${subtleClass[theme]} rounded-bl-md border-2`
                        }`}
                        style={
                          message.role === "user"
                            ? { background: `linear-gradient(135deg, ${accentColor} 0%, ${accentColor}DD 100%)` }
                            : undefined
                        }
                      >
                        {message.role === "assistant" ? (
                          <span
                            className="reader-chat-prose block max-w-none"
                            dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
                          />
                        ) : (
                          message.content
                        )}
                      </motion.div>
                      {message.role === "assistant" &&
                        (message.storyPages?.length || message.uncertain) && (
                          <p className="px-1 text-[10px] font-semibold leading-snug opacity-60">
                            {message.storyPages?.length
                              ? strings.groundedInStory(message.storyPages)
                              : null}
                            {message.storyPages?.length && message.uncertain ? " · " : null}
                            {message.uncertain ? strings.uncertainNote : null}
                          </p>
                        )}
                      {message.role === "assistant" && (
                        <button
                          type="button"
                          onClick={() => speak(message.content)}
                          className={`flex w-fit items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold transition ${
                            speaking
                              ? "bg-saffron/20 text-saffron"
                              : "opacity-50 hover:opacity-100"
                          }`}
                          aria-label={
                            speaking ? strings.stopListeningAriaLabel : strings.listenAriaLabel
                          }
                        >
                          <Volume2 size={11} />
                          {speaking ? strings.stopListening : strings.listen}
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}

              {loading && (
                <div className="flex justify-start mt-3">
                  <div className="mr-2 mt-1 shrink-0">
                    <motion.div
                      animate={{ y: [0, -3, 0] }}
                      transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
                    >
                      <StoryOwl size={26} crown={false} pose="think" />
                    </motion.div>
                  </div>
                  {streamText ? (
                    // Plain text while tokens land; markdown once the answer is committed.
                    <div
                      className={`max-w-[85%] whitespace-pre-wrap break-words rounded-2xl border-2 px-3.5 py-2 text-sm leading-relaxed shadow-sticker ${subtleClass[theme]} rounded-bl-md`}
                    >
                      {streamText}
                    </div>
                  ) : (
                    <div className={`flex items-center gap-2 rounded-2xl border-2 px-3.5 py-2.5 text-sm shadow-sticker ${subtleClass[theme]} rounded-bl-md`}>
                      <KidTypingDots label={strings.thinkingAriaLabel} />
                    </div>
                  )}
                </div>
              )}

              {error && !rateLimited && (
                <motion.div
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="flex items-start gap-2 rounded-2xl border-2 border-red-200 bg-red-50 px-3 py-2.5 text-sm text-red-700 shadow-sticker-candy"
                >
                  <StoryOwl size={28} pose="oops" />
                  <div>
                    <p className="font-semibold">{strings.errorTitle}</p>
                    <p className="text-xs opacity-80">{error}</p>
                    <button
                      type="button"
                      onClick={() => askQuestion(lastUserQuestion || input)}
                      className="mt-1 text-xs font-bold underline hover:no-underline"
                    >
                      {strings.retry}
                    </button>
                  </div>
                </motion.div>
              )}

              {showScrollDown && (
                <motion.button
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  onClick={scrollToBottom}
                  className="sticky bottom-0 left-1/2 -translate-x-1/2 rounded-full border-2 border-saffron/30 bg-white/90 px-2 py-1 shadow-sticker-sunshine"
                  aria-label={strings.scrollToLatest}
                >
                  <ChevronDown size={14} className="text-saffron" />
                </motion.button>
              )}
            </div>

            {/* Follow-up chips — suggested by the model in the meta frame */}
            {followUps.length > 0 && !loading && messages[messages.length - 1]?.role === "assistant" && (
              <div className="flex flex-wrap gap-1.5 px-3 pb-1.5 sm:px-4">
                {followUps.map((chip) => (
                  <motion.button
                    key={chip}
                    whileHover={{ scale: 1.06, y: -1 }}
                    whileTap={{ scale: 0.96 }}
                    type="button"
                    onClick={() => askQuestion(chip)}
                    className={`rounded-full border-2 px-2.5 py-1 text-[11px] font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-saffron ${
                      theme === "dark"
                        ? "border-white/30 bg-white/5 text-white hover:bg-white/10"
                        : "border-stone-300 bg-white/75 text-ink hover:border-saffron/60 hover:bg-white"
                    }`}
                  >
                    {chip}
                  </motion.button>
                ))}
              </div>
            )}

            {/* Input */}
            <form onSubmit={handleSubmit} className="border-t border-current/10 p-2.5 sm:p-3">
              <div className={`flex items-end gap-2 rounded-2xl border-2 p-2 shadow-sticker ${subtleClass[theme]}`}>
                <textarea
                  value={input}
                  onChange={(event) => setInput(event.target.value)}
                  onKeyDown={(event) => {
                    if (
                      event.key === "Enter" &&
                      !event.shiftKey &&
                      !event.nativeEvent.isComposing
                    ) {
                      event.preventDefault();
                      askQuestion(input);
                    }
                  }}
                  rows={2}
                  maxLength={1200}
                  className="min-h-10 max-h-28 flex-1 resize-none bg-transparent text-sm leading-5 outline-none placeholder:opacity-45 font-baloo"
                  placeholder={strings.inputPlaceholder}
                  aria-label={strings.inputAriaLabel}
                />
                <button
                  type="button"
                  onClick={startListening}
                  className={`grid h-9 w-9 shrink-0 place-items-center rounded-xl transition ${
                    listening
                      ? "bg-candy text-white animate-pulse"
                      : "opacity-70 hover:bg-black/5 hover:opacity-100 dark:hover:bg-white/10"
                  }`}
                  aria-label={listening ? strings.stopVoiceInput : strings.startVoiceInput}
                  title={strings.voiceInputTitle}
                >
                  <Mic size={16} />
                </button>
                <button
                  type="submit"
                  disabled={!canSend}
                  className="grid h-9 w-9 shrink-0 place-items-center rounded-xl text-white shadow-sticker transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-40"
                  style={{ backgroundColor: accentColor }}
                  aria-label={strings.sendAriaLabel}
                >
                  {loading ? <Sparkles size={16} className="animate-spin" /> : <Send size={16} />}
                </button>
              </div>
            </form>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="pointer-events-auto ml-auto flex w-fit flex-col items-center">
        {!open && (
          <motion.div
            className="pointer-events-none z-10 -mb-1"
            animate={{ y: [0, -3, 0], rotate: [0, -3, 3, 0] }}
            transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
          >
            <StoryOwl size={42} pose={rateLimited ? "sleep" : "think"} followCursor />
          </motion.div>
        )}
        <motion.button
          type="button"
          onClick={() => (open ? closeChat() : setOpen(true))}
          whileTap={{ scale: 0.94 }}
          className="flex h-12 min-w-12 items-center justify-center gap-2 rounded-full px-3 text-sm font-bold text-white transition hover:brightness-110"
          style={{ background: `linear-gradient(135deg, ${accentColor} 0%, ${accentColor}DD 100%)` }}
          aria-expanded={open}
          aria-label={open ? strings.closeChat : strings.launcherOpen}
        >
          {open ? <X size={19} /> : <HelpCircle size={20} />}
          <span className="hidden sm:inline">
            {open ? strings.launcherClose : strings.launcherOpen}
          </span>
        </motion.button>
      </div>
    </div>,
    portalTarget,
  );
}
