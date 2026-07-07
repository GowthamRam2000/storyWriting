"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { StoryOwl } from "@/components/icons/StoryOwl";

interface SkeletonProps {
  className?: string;
  tint?: string;
  kids?: boolean;
}

export function Skeleton({ className, tint, kids }: SkeletonProps) {
  return (
    <div
      className={cn(kids ? "shimmer-kids" : "shimmer", "rounded-lg", className)}
      style={
        tint
          ? {
              background: `linear-gradient(100deg, ${tint}22 30%, ${tint}55 50%, ${tint}22 70%)`,
              backgroundSize: "200% 100%",
            }
          : undefined
      }
    />
  );
}

interface EmpireCardSkeletonProps {
  tint?: string;
  index?: number;
}

export function EmpireCardSkeleton({ tint = "#FF9933", index = 0 }: EmpireCardSkeletonProps) {
  return (
    <div
      className="overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-sticker"
      style={{ animation: `float-gentle 3s ease-in-out ${index * 0.12}s infinite` }}
    >
      <div className="relative h-32 sm:h-36 overflow-hidden" style={{ background: `${tint}1A` }}>
        <div className="absolute inset-0 opacity-30" style={{ background: `linear-gradient(135deg, ${tint}33 0%, ${tint}66 100%)` }} />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="h-14 w-14 rounded-2xl shimmer-kids" style={{ background: `${tint}55` }} />
        </div>
        <div className="absolute right-3 top-3 h-6 w-20 rounded-full shimmer-kids bg-white/70" />
      </div>
      <div className="space-y-3 p-5 sm:p-6">
        <Skeleton className="h-5 w-32" tint={tint} kids />
        <Skeleton className="h-3 w-24" tint={tint} kids />
        <Skeleton className="h-14 w-full" tint={tint} kids />
        <div className="flex justify-between pt-2">
          <Skeleton className="h-3 w-24" tint={tint} kids />
          <Skeleton className="h-3 w-16" tint={tint} kids />
        </div>
      </div>
    </div>
  );
}

export function EmpireGridSkeleton({ count = 8, tints }: { count?: number; tints?: string[] }) {
  const palette = tints ?? ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0", "#138808", "#FF6B35"];
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-5">
      {Array.from({ length: count }).map((_, i) => (
        <EmpireCardSkeleton key={i} tint={palette[i % palette.length]} index={i} />
      ))}
    </div>
  );
}

export function StoryCardSkeleton({ index = 0, tint = "#FF9933" }: { index?: number; tint?: string }) {
  return (
    <div
      className="flex gap-5 rounded-2xl border border-stone-200 bg-white p-5 shadow-sticker"
      style={{ animation: `float-gentle 3s ease-in-out ${index * 0.1}s infinite` }}
    >
      <div
        className="hidden shrink-0 rounded-xl md:block md:w-44 h-32 shimmer-kids"
        style={{ background: `${tint}33` }}
      />
      <div className="flex-1 space-y-3">
        <div className="flex justify-between">
          <Skeleton className="h-6 w-48" tint={tint} kids />
          <Skeleton className="h-5 w-12 rounded-lg" tint={tint} kids />
        </div>
        <Skeleton className="h-12 w-full" tint={tint} kids />
        <div className="flex gap-4">
          <Skeleton className="h-4 w-16" tint={tint} kids />
          <Skeleton className="h-4 w-20" tint={tint} kids />
        </div>
      </div>
    </div>
  );
}

export function StoryListSkeleton({ count = 4, tint = "#FF9933" }: { count?: number; tint?: string }) {
  return (
    <div className="space-y-4">
      {Array.from({ length: count }).map((_, i) => (
        <StoryCardSkeleton key={i} index={i} tint={tint} />
      ))}
    </div>
  );
}

interface StoryReaderSkeletonProps {
  tint?: string;
  subtitle?: string;
}

export function StoryReaderSkeleton({
  tint = "#FF9933",
  subtitle = "Opening the book…",
}: StoryReaderSkeletonProps) {
  return (
    <div className="flex h-full min-h-0 flex-col items-center justify-center bg-cream p-3 sm:p-6">
      <div className="relative w-full max-w-3xl">
        <div className="overflow-hidden rounded-xl border border-saffron/20 bg-[#FFF8F0] shadow-sticker-lg">
          <div className="flex items-center justify-between px-5 pt-4 pb-1">
            <Skeleton className="h-3 w-24" tint={tint} kids />
            <Skeleton className="h-3 w-12" tint={tint} kids />
          </div>
          <div className="px-5 py-6">
            <div
              className="mb-6 h-[280px] w-full rounded-xl shimmer-kids sm:h-[420px]"
              style={{ background: `linear-gradient(135deg, ${tint}22 30%, ${tint}44 50%, ${tint}22 70%)` }}
            />
            <div className="space-y-3">
              <Skeleton className="h-5 w-3/4" tint={tint} kids />
              <Skeleton className="h-3 w-full" tint={tint} kids />
              <Skeleton className="h-3 w-full" tint={tint} kids />
              <Skeleton className="h-3 w-5/6" tint={tint} kids />
              <Skeleton className="h-3 w-full" tint={tint} kids />
              <Skeleton className="h-3 w-2/3" tint={tint} kids />
            </div>
          </div>
          <div className="flex items-center justify-center gap-2 px-5 pb-4 pt-1">
            <div className="h-px flex-1 bg-stone-200" />
            <Skeleton className="h-3 w-6" tint={tint} kids />
            <div className="h-px flex-1 bg-stone-200" />
          </div>
        </div>
        <div className="mt-6 flex flex-col items-center">
          <motion.div
            animate={{ y: [0, -4, 0] }}
            transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
            className="mb-2"
          >
            <StoryOwl size={56} pose="read" />
          </motion.div>
          <p className="font-baloo text-sm text-ink-soft">{subtitle}</p>
        </div>
      </div>
    </div>
  );
}

export function StatsSkeleton() {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
      {Array.from({ length: 3 }).map((_, i) => (
        <div key={i} className="rounded-xl border border-stone-200 bg-white p-4 text-center shadow-sticker">
          <div className="mx-auto mb-2 h-5 w-5 rounded-full shimmer-kids bg-stone-200" />
          <div className="mx-auto mb-1 h-6 w-12 rounded shimmer-kids bg-stone-200" />
          <div className="mx-auto h-3 w-20 rounded shimmer-kids bg-stone-100" />
        </div>
      ))}
    </div>
  );
}

export function BookmarkListSkeleton() {
  return (
    <div className="space-y-3">
      {Array.from({ length: 2 }).map((_, i) => (
        <div key={i} className="flex items-center justify-between rounded-xl border border-stone-200 bg-white p-5 shadow-sticker">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-lg shimmer-kids bg-stone-200" />
            <div className="space-y-2">
              <Skeleton className="h-4 w-40" kids />
              <Skeleton className="h-3 w-24" kids />
            </div>
          </div>
          <Skeleton className="h-4 w-16" kids />
        </div>
      ))}
    </div>
  );
}

export function ChatBubbleSkeleton({ role = "assistant" }: { role?: "user" | "assistant" }) {
  return (
    <div className={`flex ${role === "user" ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] space-y-2 rounded-2xl border px-3 py-2 ${
          role === "user" ? "rounded-br-md bg-candy/20" : "rounded-bl-md bg-cream-warm"
        }`}
      >
        <Skeleton className="h-3 w-48" kids />
        <Skeleton className="h-3 w-40" kids />
      </div>
    </div>
  );
}

export function ChatSkeleton() {
  return (
    <div className="space-y-3 px-3 py-3 sm:px-4">
      <ChatBubbleSkeleton role="assistant" />
      <ChatBubbleSkeleton role="user" />
    </div>
  );
}