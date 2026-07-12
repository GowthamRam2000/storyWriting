"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type AchievementId =
  | "first-story-opened"
  | "first-story-finished"
  | "first-question-asked"
  | "first-bookmark"
  | "read-three-stories";

export interface Achievement {
  id: AchievementId;
  unlockedAt: number;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface UiState {
  kidsMode: boolean;
  achievements: Achievement[];
  chatHistory: Record<string, ChatMessage[]>;
  storiesOpened: string[];
  storiesFinished: string[];
  setKidsMode: (value: boolean) => void;
  unlockAchievement: (id: AchievementId) => boolean;
  recordStoryOpened: (storyId: string) => void;
  recordStoryFinished: (storyId: string) => void;
  setChatHistory: (storyId: string, messages: ChatMessage[]) => void;
  clearChatHistory: (storyId: string) => void;
}

export const useUiStore = create<UiState>()(
  persist(
    (set, get) => ({
      kidsMode: false,
      achievements: [],
      chatHistory: {},
      storiesOpened: [],
      storiesFinished: [],
      setKidsMode: (value) => set({ kidsMode: value }),
      unlockAchievement: (id) => {
        const exists = get().achievements.some((a) => a.id === id);
        if (exists) return false;
        set((s) => ({
          achievements: [...s.achievements, { id, unlockedAt: Date.now() }],
        }));
        return true;
      },
      recordStoryOpened: (storyId) => {
        const opened = get().storiesOpened;
        if (opened.includes(storyId)) return;
        const next = [...opened, storyId];
        set({ storiesOpened: next });
        if (next.length >= 1) get().unlockAchievement("first-story-opened");
      },
      recordStoryFinished: (storyId) => {
        const finished = get().storiesFinished;
        if (finished.includes(storyId)) return;
        const next = [...finished, storyId];
        set({ storiesFinished: next });
        if (next.length >= 1) get().unlockAchievement("first-story-finished");
        if (next.length >= 3) get().unlockAchievement("read-three-stories");
      },
      setChatHistory: (storyId, messages) =>
        set((s) => ({ chatHistory: { ...s.chatHistory, [storyId]: messages } })),
      clearChatHistory: (storyId) =>
        set((s) => {
          const next = { ...s.chatHistory };
          delete next[storyId];
          return { chatHistory: next };
        }),
    }),
    { name: "indian-empires-ui" },
  ),
);