"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "@/lib/api";
import { empires as staticEmpires } from "@/lib/empires";
import { Empire } from "@/types";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";

export type LiveEmpire = Empire & {
  liveStoryCount: number;
  status: "live" | "soon";
};

type EmpireListResponse = {
  items?: Empire[];
};

// Remember the last known snapshot so populated empires render instantly on
// repeat visits instead of waiting on a slow Firestore round-trip.
const CACHE_KEY = "live-empires-v1";

function readCache(): Record<string, Empire> {
  if (typeof window === "undefined") return {};
  try {
    const raw = window.localStorage.getItem(CACHE_KEY);
    return raw ? (JSON.parse(raw) as Record<string, Empire>) : {};
  } catch {
    return {};
  }
}

export function useLiveEmpires() {
  const [remoteEmpires, setRemoteEmpires] = useState<Record<string, Empire>>({});
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);
  const startedRef = useRef(false);

  useEffect(() => {
    if (startedRef.current) return;
    startedRef.current = true;
    let cancelled = false;
    const key = "empires-list";
    start(key);

    async function fetchEmpires() {
      // Paint the cached snapshot first (populated as it was last seen), then
      // reconcile with fresh data. Reading here (after mount, not during
      // render) keeps server and client hydration identical.
      const cached = readCache();
      if (Object.keys(cached).length) {
        setRemoteEmpires(cached);
      }
      try {
        const response = (await api.getEmpires(200, 0)) as EmpireListResponse;
        if (cancelled) return;
        const byId: Record<string, Empire> = {};
        for (const empire of response.items || []) {
          byId[empire.id] = empire;
        }
        setRemoteEmpires(byId);
        try {
          window.localStorage.setItem(CACHE_KEY, JSON.stringify(byId));
        } catch {
          /* storage may be full or disabled — the snapshot is optional */
        }
      } catch (error) {
        console.error("Failed to fetch live empire status", error);
      } finally {
        if (!cancelled) done(key);
      }
    }

    fetchEmpires();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [start, done]);

  const empires = useMemo<LiveEmpire[]>(() => {
    return staticEmpires.map((empire) => {
      const remote = remoteEmpires[empire.id];
      const liveStoryCount = Number(remote?.publishedStoryCount || 0);
      return {
        ...empire,
        storyCount: remote?.storyCount ?? empire.storyCount,
        publishedStoryCount: liveStoryCount,
        liveStoryCount,
        // Populated empires show immediately; everything else reads as "coming
        // soon". No blocking "checking" state — the grid never waits on Firestore.
        status: liveStoryCount > 0 ? "live" : "soon",
      };
    });
  }, [remoteEmpires]);

  return { empires };
}