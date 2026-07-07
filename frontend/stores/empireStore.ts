"use client";

import { create } from "zustand";

interface EmpireState {
  selectedEmpireId: string | null;
  searchQuery: string;
  selectedRegion: string | null;
  setSelectedEmpire: (id: string | null) => void;
  setSearchQuery: (q: string) => void;
  setSelectedRegion: (r: string | null) => void;
}

export const useEmpireStore = create<EmpireState>()((set) => ({
  selectedEmpireId: null,
  searchQuery: "",
  selectedRegion: null,
  setSelectedEmpire: (id) => set({ selectedEmpireId: id }),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  setSelectedRegion: (r) => set({ selectedRegion: r }),
}));
