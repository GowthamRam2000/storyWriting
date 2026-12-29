import { API_BASE, apiUrl } from "@/lib/backend-url";
import { getFirebaseAuth } from "@/lib/firebase";
import { onShelf } from "@/lib/story-index";
import type { Story, StoryAudio, StoryText, StoryIndexEntry } from "@/types";

export type ReaderQaTurn = { role: "user" | "assistant"; content: string };

export type ReaderQaRequest = {
  question: string;
  empireId: string;
  storyTitle?: string;
  storyText?: string;
  pageNumber?: number;
  conversation?: ReaderQaTurn[];
  stream?: boolean;
  useThread?: boolean;
  /** Passage the reader highlighted; max 600 chars server-side (422 above). */
  selection?: string;
};

/** Longest `selection` the reader-qa endpoint accepts. */
export const READER_QA_SELECTION_MAX = 600;

export type ReaderQaStarters = { page: number; starters: string[] };

export type ReaderQaGrounding = {
  storyPages: number[];
  uncertain: boolean;
};

/** Blocking (non-streaming) reader-QA response. */
export type ReaderQaResponse = {
  answer: string;
  model: string;
  dailyRemaining: number;
  dailyLimit: number;
  followUps?: string[];
  grounding?: ReaderQaGrounding;
};

/** Payload of the SSE `meta` frame. */
export type ReaderQaMeta = {
  followUps: string[];
  grounding: ReaderQaGrounding;
  dailyRemaining: number;
  dailyLimit: number;
  model: string;
  storyId: string;
  pageNumber?: number;
};

export type ReaderQaStreamError = {
  code: number | string;
  message: string;
};

export type ReaderQaStreamHandlers = {
  onToken?: (token: string) => void;
  onMeta?: (meta: ReaderQaMeta) => void;
  onDone?: () => void;
  onError?: (error: ReaderQaStreamError) => void;
};

export type ReaderQaStream = {
  /** Cancels the in-flight request; no further handlers fire. */
  abort: () => void;
};

async function getAuthToken(forceRefresh = false) {
  if (typeof window === "undefined") return null;
  try {
    const user = getFirebaseAuth().currentUser;
    if (user) {
      const token = await user.getIdToken(forceRefresh);
      localStorage.setItem("id_token", token);
      return token;
    }
  } catch (error) {
    console.error("Failed to refresh Firebase token", error);
  }
  return localStorage.getItem("id_token");
}

const PUBLIC_CACHE_TTL_MS = 5 * 60 * 1000;
const memoryCache = new Map<string, { expiresAt: number; data: unknown }>();
const inflightPublic = new Map<string, Promise<unknown>>();

function readMemoryCache<T>(key: string): T | null {
  const entry = memoryCache.get(key);
  if (!entry) return null;
  if (Date.now() >= entry.expiresAt) {
    memoryCache.delete(key);
    return null;
  }
  return entry.data as T;
}

function writeMemoryCache(key: string, data: unknown, ttlMs = PUBLIC_CACHE_TTL_MS) {
  memoryCache.set(key, { expiresAt: Date.now() + ttlMs, data });
}

function readSessionCache<T>(key: string): T | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.sessionStorage.getItem(key);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as { expiresAt?: number; data?: T };
    if (parsed.expiresAt && Date.now() >= parsed.expiresAt) {
      window.sessionStorage.removeItem(key);
      return null;
    }
    return parsed.data ?? null;
  } catch {
    return null;
  }
}

function writeSessionCache(key: string, data: unknown, ttlMs = PUBLIC_CACHE_TTL_MS) {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(
      key,
      JSON.stringify({ expiresAt: Date.now() + ttlMs, data }),
    );
  } catch {
    /* sessionStorage may be full or blocked */
  }
}

/**
 * How long each try may take. A phone's connection can stall without failing: the request
 * simply never arrives, and without a limit the page waits on it for minutes.
 */
const PUBLIC_TRIES_MS = [5_000, 8_000, 20_000];

async function getWithRetry(url: string): Promise<{ res: Response; body: unknown }> {
  for (let i = 0; ; i++) {
    const last = i === PUBLIC_TRIES_MS.length - 1;
    const stop = new AbortController();
    const timer = setTimeout(() => stop.abort(), PUBLIC_TRIES_MS[i]);
    try {
      // The body is read inside the limit too: it can stall as well as the headers.
      const res = await fetch(url, { signal: stop.signal });
      const body: unknown = res.ok ? await res.json() : await res.json().catch(() => ({}));
      if (last || ![502, 503, 504].includes(res.status)) return { res, body };
    } catch (error) {
      if (last) throw error;
    } finally {
      clearTimeout(timer);
    }
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
}

/**
 * Simple CORS GET without Content-Type or Authorization headers, eliminating
 * preflight OPTIONS round-trips and deduplicating concurrent in-flight calls.
 */
async function publicGet<T>(path: string, { cache = true, persistKey }: { cache?: boolean; persistKey?: string } = {}): Promise<T> {
  if (cache) {
    const hit = readMemoryCache<T>(path);
    if (hit !== null) return hit;
  }
  const existing = inflightPublic.get(path);
  if (existing) return existing as Promise<T>;

  const req = (async () => {
    const { res, body } = await getWithRetry(apiUrl(path));
    if (!res.ok) throw new Error((body as { detail?: string }).detail || `API error: ${res.status}`);
    const data = body as T;
    if (cache) writeMemoryCache(path, data);
    if (persistKey) writeSessionCache(persistKey, data);
    return data;
  })().finally(() => {
    inflightPublic.delete(path);
  });

  inflightPublic.set(path, req);
  return req;
}

export type EmpireDetailPayload = {
  empire?: { overview?: string; capital?: string[] | string };
  stories?: Story[];
};

export function getCachedEmpireDetail(empireId: string): EmpireDetailPayload | null {
  const path = `/empires/${empireId}?summary=true`;
  return (
    readMemoryCache<EmpireDetailPayload>(path) ??
    readSessionCache<EmpireDetailPayload>(`empire-detail-v2:${empireId}`)
  );
}

export function getCachedStory(storyId: string): Story | null {
  return readMemoryCache<Story>(`/stories/${storyId}`);
}

export function prefetchStory(storyId: string): void {
  if (!storyId || readMemoryCache<Story>(`/stories/${storyId}`)) return;
  void publicGet<Story>(`/stories/${storyId}`).catch(() => {
    /* speculative prefetch */
  });
}

export function prefetchEmpireDetail(empireId: string): void {
  const path = `/empires/${empireId}?summary=true`;
  if (!empireId || readMemoryCache<EmpireDetailPayload>(path)) return;
  void publicGet<EmpireDetailPayload>(path, {
    persistKey: `empire-detail-v2:${empireId}`,
  }).catch(() => {
    /* speculative prefetch */
  });
}

async function apiFetch(path: string, options?: RequestInit, retried = false) {
  const url = apiUrl(path);
  const token = await getAuthToken(false);
  const headers = new Headers(options?.headers);
  if (options?.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(url, { ...options, headers });
  if (res.status === 401 && !retried && typeof window !== "undefined") {
    const freshToken = await getAuthToken(true);
    if (freshToken && freshToken !== token) {
      const retryHeaders = new Headers(options?.headers);
      if (options?.body && !retryHeaders.has("Content-Type")) {
        retryHeaders.set("Content-Type", "application/json");
      }
      retryHeaders.set("Authorization", `Bearer ${freshToken}`);
      return apiFetch(path, { ...options, headers: retryHeaders }, true);
    }
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `API error: ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

type SseFrame = { event: string; data: string };

function parseSseFrame(raw: string): SseFrame | null {
  let event = "message";
  const dataLines: string[] = [];
  for (const line of raw.split(/\r?\n/)) {
    if (!line || line.startsWith(":")) continue;
    const separator = line.indexOf(":");
    const field = separator === -1 ? line : line.slice(0, separator);
    const value =
      separator === -1
        ? ""
        : line.slice(separator + 1).replace(/^ /, "");
    if (field === "event") event = value;
    else if (field === "data") dataLines.push(value);
  }
  if (!dataLines.length) return null;
  return { event, data: dataLines.join("\n") };
}

// EventSource cannot POST, so the SSE stream is read off a fetch body.
async function readReaderQaStream(
  storyId: string,
  body: ReaderQaRequest,
  handlers: ReaderQaStreamHandlers,
  signal: AbortSignal,
  retried = false,
): Promise<void> {
  const token = await getAuthToken(false);
  const headers = new Headers();
  headers.set("Content-Type", "application/json");
  headers.set("Accept", "text/event-stream");
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${API_BASE}/stories/${storyId}/reader-qa`, {
    method: "POST",
    headers,
    body: JSON.stringify({ ...body, stream: true }),
    signal,
  });

  if (res.status === 401 && !retried && typeof window !== "undefined") {
    const freshToken = await getAuthToken(true);
    if (freshToken && freshToken !== token) {
      return readReaderQaStream(storyId, body, handlers, signal, true);
    }
  }

  if (!res.ok || !res.body) {
    const detail = await res
      .json()
      .then((payload: { detail?: string }) => payload.detail)
      .catch(() => undefined);
    handlers.onError?.({
      code: res.status,
      message: detail || `API error: ${res.status}`,
    });
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let done = false;

  const handleFrame = (frame: SseFrame) => {
    if (frame.event === "done") {
      done = true;
      handlers.onDone?.();
      return;
    }
    let payload: unknown;
    try {
      payload = JSON.parse(frame.data);
    } catch {
      // A frame we cannot parse is dropped rather than killing the stream.
      return;
    }
    const record = (payload ?? {}) as Record<string, unknown>;
    if (frame.event === "token") {
      if (typeof record.t === "string") handlers.onToken?.(record.t);
      return;
    }
    if (frame.event === "meta") {
      handlers.onMeta?.(record as unknown as ReaderQaMeta);
      return;
    }
    if (frame.event === "error") {
      const code = record.code;
      const message = record.message;
      handlers.onError?.({
        code:
          typeof code === "number" || typeof code === "string"
            ? code
            : "stream_error",
        message: typeof message === "string" ? message : "Q&A stream failed.",
      });
    }
  };

  const frameSeparator = /\r?\n\r?\n/;
  const drain = (flush: boolean) => {
    // Frames are separated by a blank line; a trailing partial frame stays in
    // the buffer until a later chunk completes it.
    for (;;) {
      const match = frameSeparator.exec(buffer);
      if (!match) break;
      const raw = buffer.slice(0, match.index);
      buffer = buffer.slice(match.index + match[0].length);
      const frame = parseSseFrame(raw);
      if (frame) handleFrame(frame);
    }
    if (flush && buffer.trim()) {
      const frame = parseSseFrame(buffer);
      buffer = "";
      if (frame) handleFrame(frame);
    }
  };

  for (;;) {
    const { done: streamDone, value } = await reader.read();
    if (streamDone) break;
    buffer += decoder.decode(value, { stream: true });
    drain(false);
  }
  buffer += decoder.decode();
  drain(true);

  if (!done) handlers.onDone?.();
}

export function askReaderQuestionStream(
  storyId: string,
  body: ReaderQaRequest,
  handlers: ReaderQaStreamHandlers,
): ReaderQaStream {
  const controller = new AbortController();
  void readReaderQaStream(storyId, body, handlers, controller.signal).catch(
    (error: unknown) => {
      if (controller.signal.aborted) return;
      handlers.onError?.({
        code: "network_error",
        message:
          error instanceof Error ? error.message : "Q&A stream failed.",
      });
    },
  );
  return { abort: () => controller.abort() };
}

export const api = {
  getEmpires: (limit = 200, offset = 0) =>
    publicGet(`/empires?limit=${limit}&offset=${offset}`),
  getEmpire: (id: string, summary = false) =>
    publicGet<EmpireDetailPayload>(`/empires/${id}${summary ? "?summary=true" : ""}`, {
      persistKey: summary ? `empire-detail-v2:${id}` : undefined,
    }),
  getStories: (empireId: string, { limit = 50, summary = false }: { limit?: number; summary?: boolean } = {}) =>
    publicGet<{ items?: Story[]; stories?: Story[] }>(
      `/empires/${empireId}/stories?limit=${limit}${summary ? "&summary=true" : ""}`,
    ),
  getStoryIndex: () => publicGet<{ items?: StoryIndexEntry[] }>("/story-index").then((data) => ({ items: onShelf(data.items) })),
  getStory: (id: string) => publicGet<Story>(`/stories/${id}`),
  /** A story's words in another language, page for page. Rejects when it has none yet. */
  getStoryText: (id: string, language: "ta") => publicGet<StoryText>(`/stories/${id}/text/${language}`),
  getStoryTitles: (language: "ta") =>
    publicGet<{ titles?: Record<string, Pick<StoryText, "title" | "subtitle">> }>(`/story-titles/${language}`).then((data) => data.titles ?? {}),
  getStoryAudio: (id: string) => publicGet<{ tracks?: StoryAudio }>(`/stories/${id}/audio`).then((data) => data.tracks ?? {}),
  askReaderQuestion: (storyId: string, body: ReaderQaRequest) =>
    apiFetch(`/stories/${storyId}/reader-qa`, {
      method: "POST",
      body: JSON.stringify(body),
    }) as Promise<ReaderQaResponse>,
  askReaderQuestionStream,
  /** Page-aware opening questions. Always 200; `starters` may be empty. No quota cost. */
  getReaderQaStarters: (storyId: string, page: number) =>
    apiFetch(`/stories/${storyId}/reader-qa/starters?page=${encodeURIComponent(page)}`) as Promise<ReaderQaStarters>,
  /** Deletes the conversation the server keeps for this story. */
  clearReaderThread: (storyId: string) => apiFetch(`/stories/${storyId}/reader-qa/thread`, { method: "DELETE" }),
  /** Deletes the signed-in account and everything stored with it. */
  deleteAccount: () => apiFetch("/me", { method: "DELETE" }),
  getProgress: (storyId: string) => apiFetch(`/me/progress/${storyId}`),
  saveProgress: (storyId: string, page: number, completed: boolean) =>
    apiFetch(`/me/progress/${storyId}`, {
      method: "PATCH",
      body: JSON.stringify({ lastPageRead: page, isCompleted: completed }),
    }),
  verifyToken: (token: string) =>
    apiFetch("/auth/verify", {
      method: "POST",
      body: JSON.stringify({ idToken: token }),
    }),
};
