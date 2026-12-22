"use client";

import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import { useRouter } from "next/navigation";
import { signOut } from "firebase/auth";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useUiStore } from "@/stores/uiStore";
import { empires } from "@/lib/empires";
import { apiUrl } from "@/lib/backend-url";
import { getFirebaseAuth } from "@/lib/firebase";
import { pageTotal } from "@/lib/stories";
import { getUserConsentProfile, saveUserConsentProfile } from "@/lib/user-consent";
import type { UserConsentProfile } from "@/types/user-consent";
import type { Story } from "@/types";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { ProfileView, type BookmarkItem, type ContinueItem } from "@/components/profile/ProfileView";
import { ConsentPanel, type ConsentSaveInput } from "@/components/profile/ConsentPanel";

const subscribeNothing = () => () => {};

/** From the story, else what the reader remembered, else the id: older ids start with their empire's. */
function empireOf(storyId: string, known: Record<string, string>, story?: Story | null): string | undefined {
  return story?.empireId || known[storyId] || empires.find((e) => storyId.startsWith(e.id))?.id;
}

function storyHref(storyId: string, known: Record<string, string>, story?: Story | null) {
  return `/empires/${empireOf(storyId, known, story) ?? empires[0].id}/story/${storyId}/`;
}

function formatMonthYear(value?: string | null): string | null {
  if (!value) return null;
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return null;
  return date.toLocaleDateString(undefined, { month: "long", year: "numeric" });
}

export default function ProfilePage() {
  const { user, initialized, logout } = useAuthStore();
  const bookmarks = useReaderStore((s) => s.bookmarks);
  const progress = useReaderStore((s) => s.progress);
  const storyEmpires = useReaderStore((s) => s.storyEmpires);
  const readerFinished = useReaderStore((s) => s.finishedStories);
  const uiFinished = useUiStore((s) => s.storiesFinished);
  const achievements = useUiStore((s) => s.achievements);
  const kidsMode = useUiStore((s) => s.kidsMode);
  const setKidsMode = useUiStore((s) => s.setKidsMode);
  const router = useRouter();
  // Everything here comes from localStorage or Firebase; render it only on the
  // client so the server markup (the loader) and first paint agree.
  const mounted = useSyncExternalStore(subscribeNothing, () => true, () => false);
  const [consentProfile, setConsentProfile] = useState<UserConsentProfile | null>(null);
  const [consentLoading, setConsentLoading] = useState(true);
  const [stories, setStories] = useState<Record<string, Story | null>>({});

  useEffect(() => {
    if (!initialized) return;
    if (!user) {
      router.push(`/auth/login/?redirect=${encodeURIComponent("/profile/")}`);
    }
  }, [user, initialized, router]);

  useEffect(() => {
    if (!user) return;
    let cancelled = false;

    const loadConsent = async () => {
      setConsentLoading(true);
      try {
        const profile = await getUserConsentProfile(user.uid);
        if (!cancelled) setConsentProfile(profile);
      } catch (err) {
        console.error("Failed to load consent profile:", err);
        if (!cancelled) setConsentProfile(null);
      } finally {
        if (!cancelled) setConsentLoading(false);
      }
    };

    loadConsent();
    return () => {
      cancelled = true;
    };
  }, [user]);

  const finishedIds = useMemo(() => {
    const ids = new Set([...readerFinished, ...uiFinished]);
    for (const [id, p] of Object.entries(progress)) {
      if (p.total > 0 && p.page >= p.total) ids.add(id);
    }
    return ids;
  }, [readerFinished, uiFinished, progress]);

  const inProgressIds = useMemo(
    () => Object.keys(progress).filter((id) => !finishedIds.has(id) && progress[id].page > 0),
    [progress, finishedIds],
  );

  const bookmarkedIds = useMemo(
    () => Object.keys(bookmarks).filter((id) => bookmarks[id].length > 0),
    [bookmarks],
  );

  // Finished before empires were remembered: fetched once each to place its lamp.
  const unplacedIds = useMemo(
    () => [...finishedIds].filter((id) => !empireOf(id, storyEmpires)),
    [finishedIds, storyEmpires],
  );

  // One fetch per story id we need to show (in progress, bookmarked or unplaced).
  const wantedKey = useMemo(
    () => Array.from(new Set([...inProgressIds, ...bookmarkedIds, ...unplacedIds])).sort().join(","),
    [inProgressIds, bookmarkedIds, unplacedIds],
  );

  useEffect(() => {
    if (!wantedKey) return;
    let cancelled = false;
    const ids = wantedKey.split(",");

    const fetchStories = async () => {
      const results = await Promise.all(
        ids.map(async (storyId) => {
          try {
            const res = await fetch(apiUrl(`/stories/${storyId}`));
            if (!res.ok) return [storyId, null] as const;
            return [storyId, (await res.json()) as Story] as const;
          } catch {
            return [storyId, null] as const;
          }
        }),
      );
      if (cancelled) return;
      setStories((prev) => ({ ...prev, ...Object.fromEntries(results) }));
    };

    fetchStories();
    return () => {
      cancelled = true;
    };
  }, [wantedKey]);

  if (!mounted || !initialized || !user) {
    return (
      <main className="flex min-h-[60vh] items-center justify-center px-4">
        <LeafLoader label={initialized && !user ? "Taking you to sign in" : "Loading your reading"} />
      </main>
    );
  }

  const continueItems: ContinueItem[] = inProgressIds.map((id) => {
    const story = stories[id] ?? null;
    const p = progress[id];
    return {
      id,
      story,
      href: storyHref(id, storyEmpires, story),
      title: story?.title || "A story in progress",
      page: Math.max(1, p.page),
      total: p.total || (story ? pageTotal(story) : 0),
    };
  });

  // The reader stores bookmarks as 0-based page indexes; show 1-based page
  // numbers and open the story straight at the first bookmarked page.
  const bookmarkItems: BookmarkItem[] = bookmarkedIds.map((id) => {
    const pages = [...bookmarks[id]].sort((a, b) => a - b).map((p) => p + 1);
    return {
      id,
      href: `${storyHref(id, storyEmpires, stories[id])}?page=${pages[0]}`,
      title: stories[id]?.title || "A bookmarked story",
      pages,
    };
  });

  const lamps: Record<string, number> = {};
  for (const id of finishedIds) {
    const empireId = empireOf(id, storyEmpires, stories[id]);
    if (empireId) lamps[empireId] = (lamps[empireId] ?? 0) + 1;
  }

  const pagesRead = Object.values(progress).reduce((sum, p) => sum + Math.max(0, p.page), 0);
  const readingSince = formatMonthYear(getFirebaseAuth().currentUser?.metadata.creationTime);

  const handleLogout = async () => {
    try {
      const auth = getFirebaseAuth();
      await signOut(auth);
      logout();
      localStorage.removeItem("id_token");
      window.location.href = "/";
    } catch (e) {
      console.error(e);
    }
  };

  const saveConsent = async (input: ConsentSaveInput) => {
    if (!user.email) throw new Error("Account has no email address.");
    await saveUserConsentProfile({
      uid: user.uid,
      displayName: user.displayName || "Reader",
      email: user.email,
      ...input,
    });
    setConsentProfile(await getUserConsentProfile(user.uid));
  };

  return (
    <ProfileView
      user={user}
      readingSince={readingSince}
      lamps={lamps}
      stats={{
        finished: finishedIds.size,
        pagesRead,
        inProgress: inProgressIds.length,
        achievements: achievements.length,
      }}
      continueItems={continueItems}
      continueLoading={inProgressIds.some((id) => !(id in stories))}
      bookmarks={bookmarkItems}
      unlocked={achievements.map((a) => a.id)}
      largerText={kidsMode}
      onLargerTextChange={setKidsMode}
      onSignOut={handleLogout}
      consent={
        <ConsentPanel
          loading={consentLoading}
          profile={consentProfile}
          canSave={Boolean(user.email)}
          onSave={saveConsent}
        />
      }
    />
  );
}
