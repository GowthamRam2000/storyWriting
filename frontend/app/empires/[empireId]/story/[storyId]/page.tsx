"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import BookReader from "@/components/reader/BookReader";
import { Story } from "@/types";
import { empires } from "@/lib/empires";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { useRouter } from "next/navigation";
import { apiUrl } from "@/lib/backend-url";
import { StoryReaderSkeleton } from "@/components/ui/Skeleton";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { useNavigationProgress } from "@/components/ui/NavigationProgress";

const LOADING_PHRASES = [
  "Opening the book…",
  "Gathering the pages…",
  "Lighting the lamps…",
  "Polishing the illustrations…",
  "Setting the scene…",
];

export default function StoryReaderPage() {
  const params = useParams<{ empireId: string; storyId: string }>();
  const { empireId, storyId } = params;
  const empire = empires.find((e) => e.id === empireId);
  const router = useRouter();
  const { user, initialized } = useAuthStore();
  const recordStoryOpened = useUiStore((s) => s.recordStoryOpened);
  const start = useNavigationProgress((s) => s.start);
  const done = useNavigationProgress((s) => s.done);

  const [story, setStory] = useState<Story | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [phraseIndex, setPhraseIndex] = useState(0);

  useEffect(() => {
    if (initialized && !user) {
      router.push(`/auth/login?redirect=/empires/${empireId}/story/${storyId}/`);
    }
  }, [initialized, user, router, empireId, storyId]);

  useEffect(() => {
    if (!storyId || !user) return;
    let cancelled = false;
    const key = `story-${storyId}`;
    start(key);

    const fetchStory = async () => {
      try {
        setLoading(true);
        const res = await fetch(apiUrl(`/stories/${storyId}`));
        if (cancelled) return;
        if (!res.ok) throw new Error("Failed to fetch story");
        const data = (await res.json()) as Story;
        if (cancelled) return;
        setStory(data);
        recordStoryOpened(storyId);
      } catch (err) {
        if (cancelled) return;
        setError("Could not load the story. Try again later.");
        console.error(err);
      } finally {
        if (cancelled) return;
        setLoading(false);
        done(key);
      }
    };
    fetchStory();
    return () => {
      cancelled = true;
      done(key);
    };
  }, [storyId, user, recordStoryOpened, start, done]);

  useEffect(() => {
    if (!loading) return;
    const id = window.setInterval(() => {
      setPhraseIndex((i) => (i + 1) % LOADING_PHRASES.length);
    }, 1800);
    return () => window.clearInterval(id);
  }, [loading]);

  if (!initialized || loading) {
    return (
      <main className="flex h-full min-h-0 flex-col">
        <StoryReaderSkeleton
          tint={empire?.color || "#FF9933"}
          subtitle={LOADING_PHRASES[phraseIndex]}
        />
      </main>
    );
  }

  if (!user) {
    return (
      <main className="flex h-full min-h-0 flex-col items-center justify-center bg-cream">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center">
          <motion.div
            className="mx-auto mb-4"
            animate={{ y: [0, -6, 0] }}
            transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
          >
            <StoryOwl size={72} pose="wave" />
          </motion.div>
          <p className="text-ink-soft font-baloo text-lg font-bold">Taking you to sign in…</p>
        </motion.div>
      </main>
    );
  }

  if (error || !story) {
    return (
      <main className="flex h-full min-h-0 items-center justify-center bg-cream px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center max-w-md"
        >
          <motion.div
            className="mx-auto mb-4"
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ type: "spring", stiffness: 200, damping: 14 }}
          >
            <StoryOwl size={80} pose="oops" />
          </motion.div>
          <h2 className="font-baloo text-xl font-bold text-ink mb-2">This story wandered off</h2>
          <p className="text-gray-500 mb-6">{error || "We couldn't find this story. Try another one."}</p>
          <Link
            href={`/empires/${empireId}/`}
            className="inline-flex items-center gap-2 rounded-xl bg-saffron px-5 py-2.5 text-white font-semibold shadow-soft hover:bg-[#E68A2E] transition"
          >
            <ArrowLeft size={16} />
            Back to {empire?.name || "empire"}
          </Link>
        </motion.div>
      </main>
    );
  }

  return (
    <main className="flex h-full min-h-0 flex-col overflow-hidden">
      {/* Reader — the BookReader has its own mobile-aware toolbar with close + title + theme/fonts */}
      <div className="min-h-0 flex-1 overflow-hidden">
        <BookReader
          story={story}
          onClose={() => {
            window.location.href = `/empires/${empireId}/`;
          }}
        />
      </div>
    </main>
  );
}