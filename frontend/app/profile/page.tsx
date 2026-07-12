"use client";

import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/authStore";
import { useReaderStore } from "@/stores/readerStore";
import { useUiStore, type AchievementId } from "@/stores/uiStore";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  BookOpen,
  Bookmark,
  ChevronRight,
  Clock,
  Shield,
  Star,
} from "lucide-react";
import { empires } from "@/lib/empires";
import { apiUrl } from "@/lib/backend-url";
import {
  AGE_BAND_LABELS,
  getUserConsentProfile,
  maskEmail,
} from "@/lib/user-consent";
import type { UserConsentProfile } from "@/types/user-consent";
import type { Story } from "@/types";
import { StatsSkeleton, BookmarkListSkeleton } from "@/components/ui/Skeleton";
import { AchievementBadge } from "@/components/ui/Badge";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { SpeechBubble } from "@/components/ui/SpeechBubble";

function formatConsentDate(iso?: string): string | null {
  if (!iso) return null;
  try {
    return new Date(iso).toLocaleDateString(undefined, {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  } catch {
    return null;
  }
}

const ALL_ACHIEVEMENTS: AchievementId[] = [
  "first-story-opened",
  "first-story-finished",
  "first-question-asked",
  "first-bookmark",
  "read-three-stories",
];

export default function ProfilePage() {
  const { user, initialized } = useAuthStore();
  const { bookmarks } = useReaderStore();
  const achievements = useUiStore((s) => s.achievements);
  const router = useRouter();
  const [consentProfile, setConsentProfile] = useState<UserConsentProfile | null>(null);
  const [consentLoading, setConsentLoading] = useState(true);
  const [storyTitles, setStoryTitles] = useState<Record<string, string>>({});

  useEffect(() => {
    if (!initialized) return;
    if (!user) {
      router.push("/auth/login/");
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

  const bookmarkedStoryIds = Object.keys(bookmarks).filter(
    (id) => bookmarks[id].length > 0
  );

  useEffect(() => {
    if (bookmarkedStoryIds.length === 0) return;
    let cancelled = false;

    const fetchTitles = async () => {
      const results = await Promise.all(
        bookmarkedStoryIds.map(async (storyId) => {
          try {
            const res = await fetch(apiUrl(`/stories/${storyId}`));
            if (!res.ok) return { storyId, title: storyId };
            const data = (await res.json()) as Story;
            return { storyId, title: data.title || storyId };
          } catch {
            return { storyId, title: storyId };
          }
        }),
      );
      if (cancelled) return;
      setStoryTitles((prev) => {
        const next = { ...prev };
        for (const { storyId, title } of results) {
          next[storyId] = title;
        }
        return next;
      });
    };

    fetchTitles();
    return () => {
      cancelled = true;
    };
  }, [bookmarkedStoryIds.join(",")]);

  if (!initialized || !user) {
    return (
      <main className="min-h-screen bg-cream px-4 sm:px-6 py-12 sm:py-16">
        <div className="max-w-3xl mx-auto">
          <div className="rounded-card border-2 border-saffron/15 bg-white p-6 sm:p-8 shadow-sticker mb-6">
            <div className="flex items-center gap-4">
              <div className="h-16 w-16 rounded-full shimmer-kids bg-stone-200" />
              <div className="space-y-2">
                <div className="h-6 w-40 rounded shimmer-kids bg-stone-200" />
                <div className="h-4 w-56 rounded shimmer-kids bg-stone-100" />
              </div>
            </div>
          </div>
          <StatsSkeleton />
          <div className="mt-8 space-y-3">
            <div className="h-7 w-40 rounded shimmer-kids bg-stone-200" />
            <BookmarkListSkeleton />
          </div>
        </div>
      </main>
    );
  }

  const unlockedIds = new Set(achievements.map((a) => a.id));
  const hasConsent = Boolean(consentProfile?.consentVersion && consentProfile?.ageBand);
  const consentDate =
    formatConsentDate(consentProfile?.parentConsentAt) ||
    formatConsentDate(consentProfile?.adultAffirmedAt) ||
    formatConsentDate(consentProfile?.updatedAt);

  return (
    <main className="min-h-screen bg-cream px-4 sm:px-6 py-12 sm:py-16">
      <div className="max-w-3xl mx-auto">
        {/* Profile card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="rounded-card border-2 border-saffron/15 bg-white p-6 sm:p-8 shadow-sticker mb-6"
        >
          <div className="flex items-center gap-4">
            {user.photoURL ? (
              <img
                src={user.photoURL}
                alt=""
                className="h-16 w-16 rounded-full object-cover border-4 border-sunshine/40 shadow-sticker-sunshine"
              />
            ) : (
              <div className="h-16 w-16 rounded-full bg-gradient-to-br from-saffron to-[#E68A2E] text-white flex items-center justify-center font-bold text-2xl shadow-sticker border-4 border-sunshine/40 font-baloo">
                {user.displayName?.[0] || user.email?.[0] || "U"}
              </div>
            )}
            <div>
              <h1 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy">
                {user.displayName || "Reader"}
              </h1>
              <p className="text-sm text-ink-soft">{user.email}</p>
            </div>
          </div>
        </motion.div>

        {/* Account & consent */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.08 }}
          className="rounded-card border-2 border-saffron/15 bg-white p-6 sm:p-8 shadow-sticker mb-6"
        >
          <h2 className="font-baloo text-lg font-extrabold text-ink mb-4 flex items-center gap-2">
            <Shield size={18} className="text-saffron" />
            Account &amp; consent
          </h2>

          {consentLoading ? (
            <div className="space-y-2">
              <div className="h-4 w-48 rounded shimmer-kids bg-stone-100" />
              <div className="h-4 w-64 rounded shimmer-kids bg-stone-100" />
            </div>
          ) : hasConsent ? (
            <dl className="space-y-2 text-sm font-baloo">
              <div className="flex flex-wrap gap-x-2">
                <dt className="font-bold text-ink">Age band:</dt>
                <dd className="text-ink-soft">
                  {consentProfile?.ageBand
                    ? AGE_BAND_LABELS[consentProfile.ageBand]
                    : "—"}
                </dd>
              </div>
              {consentProfile?.isMinor && (
                <div className="flex flex-wrap gap-x-2">
                  <dt className="font-bold text-ink">Parent consent:</dt>
                  <dd className="text-ink-soft">
                    {consentProfile.parentConsentAt && consentProfile.parentEmail
                      ? `On file (${maskEmail(consentProfile.parentEmail)})`
                      : "Not on file"}
                  </dd>
                </div>
              )}
              <div className="flex flex-wrap gap-x-2">
                <dt className="font-bold text-ink">Consent version:</dt>
                <dd className="text-ink-soft">{consentProfile?.consentVersion}</dd>
              </div>
              {consentDate && (
                <div className="flex flex-wrap gap-x-2">
                  <dt className="font-bold text-ink">Recorded:</dt>
                  <dd className="text-ink-soft">{consentDate}</dd>
                </div>
              )}
            </dl>
          ) : (
            <p className="text-sm text-ink-soft font-baloo leading-relaxed">
              Consent information is not on file. Please update consent by contacting support or
              re-registering.
            </p>
          )}
        </motion.div>

        {/* Stats — sticker cards, each icon a different kid color */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.1 }}
          className="grid grid-cols-2 sm:grid-cols-3 gap-4 mb-8"
        >
          {[
            { icon: Bookmark, color: "#FF5C8A", bg: "#FFB3CD", count: bookmarkedStoryIds.length, label: "Bookmarked stories" },
            { icon: BookOpen, color: "#4FC3F7", bg: "#B3E0F8", count: Object.values(bookmarks).flat().length, label: "Saved pages" },
            { icon: Clock, color: "#4FD1A8", bg: "#B7E9D5", count: new Date().getFullYear(), label: "Member since" },
          ].map((stat) => (
            <motion.div
              key={stat.label}
              whileHover={{ y: -4, transition: { type: "spring", stiffness: 300, damping: 15 } }}
              whileTap={{ scale: 0.97 }}
              className="rounded-card border-2 border-stone-200 bg-white p-4 text-center shadow-sticker hover:shadow-sticker-lg transition"
            >
              <div
                className="mx-auto mb-2 grid h-10 w-10 place-items-center rounded-2xl text-white shadow-sticker"
                style={{ backgroundColor: stat.color }}
              >
                <stat.icon size={18} />
              </div>
              <p className="text-2xl font-extrabold text-ink font-baloo">{stat.count}</p>
              <p className="text-xs text-ink-soft font-semibold">{stat.label}</p>
            </motion.div>
          ))}
        </motion.div>

        {/* Achievements collection */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.15 }}
          className="mb-8"
        >
          <h2 className="font-baloo text-xl font-extrabold text-ink mb-4 flex items-center gap-2">
            <Star size={18} className="text-sunshine" />
            Your Achievements
          </h2>
          <div className="rounded-card border-2 border-saffron/15 bg-white p-6 shadow-sticker">
            <div className="grid grid-cols-3 sm:grid-cols-5 gap-6 pb-6">
              {ALL_ACHIEVEMENTS.map((id) => (
                <div key={id} className="flex flex-col items-center pt-2 pb-6">
                  <AchievementBadge achievement={id} size="sm" locked={!unlockedIds.has(id)} />
                </div>
              ))}
            </div>
            <p className="text-center text-xs text-ink-soft font-semibold">
              {unlockedIds.size} of {ALL_ACHIEVEMENTS.length} unlocked
            </p>
          </div>
        </motion.div>

        {/* Bookmarks */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
        >
          <h2 className="font-baloo text-xl font-extrabold text-ink mb-4 flex items-center gap-2">
            <Bookmark size={18} className="text-candy" />
            Your Bookmarks
          </h2>

          {bookmarkedStoryIds.length === 0 ? (
            <div className="rounded-card border-2 border-saffron/15 bg-white p-8 text-center shadow-sticker">
              <motion.div
                animate={{ y: [0, -6, 0] }}
                transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                className="mx-auto mb-3 inline-block"
              >
                <StoryOwl size={72} pose="point" />
              </motion.div>
              <p className="text-ink font-baloo font-bold mb-1">No bookmarks yet</p>
              <p className="text-ink-soft text-sm max-w-sm mx-auto mb-4">
                Bookmark your favorite pages and they&apos;ll live here!
              </p>
              <div className="flex justify-center mb-4">
                <SpeechBubble color="candy" tail="bottom-left">
                  Explore empires to begin!
                </SpeechBubble>
              </div>
              <Link
                href="/empires/"
                className="inline-flex items-center gap-1 mt-2 px-4 py-2 rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] text-white text-sm font-bold shadow-sticker hover:shadow-sticker-lg transition font-baloo"
              >
                Explore empires <ChevronRight size={16} />
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {bookmarkedStoryIds.map((storyId, i) => {
                const empire = empires.find((e) => storyId.startsWith(e.id)) || empires[0];
                const pages = bookmarks[storyId];
                return (
                  <motion.div
                    key={storyId}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.08, type: "spring", stiffness: 240, damping: 20 }}
                    whileHover={{ y: -3, transition: { type: "spring", stiffness: 300, damping: 15 } }}
                    className="rounded-card border-2 border-stone-200 bg-white p-4 sm:p-5 flex items-center justify-between shadow-sticker hover:shadow-sticker-lg transition"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <div
                        className="shrink-0 w-10 h-10 rounded-xl flex items-center justify-center text-white shadow-sticker"
                        style={{ backgroundColor: empire?.color || "#999" }}
                      >
                        <BookOpen size={18} />
                      </div>
                      <div className="min-w-0">
                        <p className="font-baloo text-sm font-bold text-ink truncate">
                          {storyTitles[storyId] ?? storyId}
                        </p>
                        <p className="text-xs text-ink-soft font-semibold">
                          {pages.length} bookmarked {pages.length === 1 ? "page" : "pages"}
                        </p>
                      </div>
                    </div>
                    <Link
                      href={`/empires/${empire?.id}/story/${storyId}/`}
                      className="shrink-0 inline-flex items-center gap-1 text-xs font-bold text-saffron hover:underline font-baloo"
                    >
                      Continue <ChevronRight size={14} />
                    </Link>
                  </motion.div>
                );
              })}
            </div>
          )}
        </motion.div>
      </div>
    </main>
  );
}