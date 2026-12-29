"use client";

import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import { signOut } from "firebase/auth";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useUiStore } from "@/stores/uiStore";
import { empires } from "@/lib/empires";
import { apiUrl } from "@/lib/backend-url";
import { getFirebaseAuth } from "@/lib/firebase";
import { pageTotal } from "@/lib/stories";
import { api } from "@/lib/api";
import { getUserConsentProfile, saveAdultConsent } from "@/lib/user-consent";
import type { UserConsentProfile } from "@/types/user-consent";
import type { Story } from "@/types";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { ProfileView, type BookmarkItem, type ContinueItem } from "@/components/profile/ProfileView";
import { AccountPanel } from "@/components/profile/AccountPanel";
import { useSay, useTitled } from "@/stores/languageStore";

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

export function ProfileScreen() {
  const say = useSay();
  const titled = useTitled();
  const { user, initialized, logout } = useAuthStore();
  const bookmarks = useReaderStore((s) => s.bookmarks);
  const progress = useReaderStore((s) => s.progress);
  const storyEmpires = useReaderStore((s) => s.storyEmpires);
  const readerFinished = useReaderStore((s) => s.finishedStories);
  const uiFinished = useUiStore((s) => s.storiesFinished);
  const achievements = useUiStore((s) => s.achievements);
  const kidsMode = useUiStore((s) => s.kidsMode);
  const setKidsMode = useUiStore((s) => s.setKidsMode);
  // Everything here comes from localStorage or Firebase; render it only on the
  // client so the server markup (the loader) and first paint agree.
  const mounted = useSyncExternalStore(subscribeNothing, () => true, () => false);
  const [consentProfile, setConsentProfile] = useState<UserConsentProfile | null>(null);
  const [consentLoading, setConsentLoading] = useState(true);
  const [consentFailed, setConsentFailed] = useState(false);
  const [stories, setStories] = useState<Record<string, Story | null>>({});

  useEffect(() => {
    if (!user) return;
    let cancelled = false;

    const loadConsent = async () => {
      setConsentLoading(true);
      setConsentFailed(false);
      try {
        const profile = await getUserConsentProfile(user.uid);
        if (!cancelled) setConsentProfile(profile);
      } catch (err) {
        console.error("Failed to load consent profile:", err);
        if (!cancelled) setConsentFailed(true);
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

  if (!mounted || !initialized) {
    return (
      <main className="flex min-h-[60vh] items-center justify-center px-4">
        <LeafLoader label={say("Loading your reading")} />
      </main>
    );
  }

  // A story whose empire has left the library has no page to open.
  const onShelf = (id: string) => {
    const empireId = empireOf(id, storyEmpires, stories[id]);
    return !empireId || empires.some((e) => e.id === empireId);
  };

  const continueItems: ContinueItem[] = inProgressIds.filter(onShelf).map((id) => {
    const story = stories[id] ? titled(stories[id]) : null;
    const p = progress[id];
    return {
      id,
      story,
      href: storyHref(id, storyEmpires, story),
      title: story?.title || say("A story in progress"),
      page: Math.max(1, p.page),
      total: p.total || (story ? pageTotal(story) : 0),
    };
  });

  // The reader stores bookmarks as 0-based page indexes; show 1-based page
  // numbers and open the story straight at the first bookmarked page.
  const bookmarkItems: BookmarkItem[] = bookmarkedIds.filter(onShelf).map((id) => {
    const pages = [...bookmarks[id]].sort((a, b) => a - b).map((p) => p + 1);
    return {
      id,
      href: `${storyHref(id, storyEmpires, stories[id])}?page=${pages[0]}`,
      title: (stories[id] && titled(stories[id]).title) || say("A bookmarked story"),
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

  const agree = async () => {
    if (!user) return;
    await saveAdultConsent({ uid: user.uid, displayName: user.displayName || say("Reader"), email: user.email ?? "" });
    setConsentProfile(await getUserConsentProfile(user.uid));
  };

  const deleteAccount = async () => {
    await api.deleteAccount();
    // The conversations with the owl are part of the account; the pages read are not.
    useUiStore.setState({ chatHistory: {} });
    await handleLogout();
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
      account={
        user ? (
          <AccountPanel
            loading={consentLoading}
            failed={consentFailed}
            profile={consentProfile}
            email={user.email}
            emailVerified={Boolean(user.emailVerified)}
            onAgree={agree}
            onDelete={deleteAccount}
          />
        ) : null
      }
    />
  );
}
