"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

interface User {
  uid: string;
  email: string | null;
  displayName: string | null;
  photoURL: string | null;
  /** Missing on sessions saved by older versions of the site. */
  emailVerified?: boolean;
}

interface AuthState {
  user: User | null;
  initialized: boolean;
  setUser: (user: User | null) => void;
  setInitialized: () => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      initialized: false,
      setUser: (user) => set({ user }),
      setInitialized: () => set({ initialized: true }),
      logout: () => set({ user: null }),
    }),
    { name: "indian-empires-auth" }
  )
);
