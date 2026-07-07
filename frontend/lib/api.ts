import { apiUrl } from "@/lib/backend-url";
import { getFirebaseAuth } from "@/lib/firebase";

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

async function apiFetch(path: string, options?: RequestInit, retried = false) {
  const url = apiUrl(path);
  const token = await getAuthToken(false);
  const headers = new Headers(options?.headers);
  headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(url, { ...options, headers });
  if (res.status === 401 && !retried && typeof window !== "undefined") {
    const freshToken = await getAuthToken(true);
    if (freshToken && freshToken !== token) {
      const retryHeaders = new Headers(options?.headers);
      retryHeaders.set("Content-Type", "application/json");
      retryHeaders.set("Authorization", `Bearer ${freshToken}`);
      return apiFetch(path, { ...options, headers: retryHeaders }, true);
    }
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `API error: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getEmpires: (limit = 200, offset = 0) =>
    apiFetch(`/empires?limit=${limit}&offset=${offset}`),
  getEmpire: (id: string) => apiFetch(`/empires/${id}`),
  getStories: (empireId: string) => apiFetch(`/empires/${empireId}/stories`),
  getStory: (id: string) => apiFetch(`/stories/${id}`),
  askReaderQuestion: (
    storyId: string,
    body: {
      question: string;
      pageNumber?: number;
      conversation?: Array<{ role: "user" | "assistant"; content: string }>;
    },
  ) =>
    apiFetch(`/stories/${storyId}/reader-qa`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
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
