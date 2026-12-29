"use client";

import { BookOpen, Bookmark, Crown, HelpCircle, Lock, Star, type LucideIcon } from "lucide-react";
import type { AchievementId } from "@/stores/uiStore";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

interface BadgeProps {
  achievement: AchievementId;
  size?: "sm" | "md";
  locked?: boolean;
  /** Hide the caption when the label is shown elsewhere (the toast). */
  showLabel?: boolean;
  className?: string;
}

// Fills carry their own icon and ring colours so Tailwind can see them: white
// on the era jewels (all clear 4.6:1), on-gold ink on the gold crown, since
// white on gold is banned (DESIGN.md contrast rules).
const ERA_ICON = "text-white [--ring:rgba(255,255,255,0.55)]";
export const ACHIEVEMENTS: Record<AchievementId, { label: string; icon: LucideIcon; fill: string }> = {
  "first-story-opened": { label: "First story opened", icon: BookOpen, fill: `bg-era-classical ${ERA_ICON}` },
  "first-story-finished": { label: "First story finished", icon: Star, fill: `bg-era-ancient ${ERA_ICON}` },
  "first-question-asked": { label: "First question asked", icon: HelpCircle, fill: `bg-era-modern ${ERA_ICON}` },
  "first-bookmark": { label: "First bookmark", icon: Bookmark, fill: `bg-era-medieval ${ERA_ICON}` },
  "read-three-stories": {
    label: "Three stories read",
    icon: Crown,
    fill: "bg-turmeric text-on-gold [--ring:rgba(26,20,8,0.35)]",
  },
};

export const ALL_ACHIEVEMENTS = Object.keys(ACHIEVEMENTS) as AchievementId[];

/**
 * An achievement as a medallion: a jewel-coloured disc with an inner ring and a
 * soft drop shadow, the label beneath in sentence case. Locked ones
 * are a quiet translucent disc with a dashed ring and a lock.
 */
export function AchievementBadge({ achievement, size = "md", locked = false, showLabel = true, className }: BadgeProps) {
  const say = useSay();
  const { label, icon: Icon, fill } = ACHIEVEMENTS[achievement];
  const disc = size === "sm" ? "size-14" : "size-20";
  const icon = size === "sm" ? "size-6" : "size-8";

  return (
    <div className={cn("flex flex-col items-center gap-2 text-center", className)}>
      <span
        className={cn(
          "relative grid shrink-0 place-items-center rounded-full",
          disc,
          locked
            ? "bg-tint/[0.04] text-ink-faint ring-1 ring-inset ring-tint/15"
            : cn(fill, "shadow-[0_12px_28px_-12px_rgba(0,0,0,0.8),inset_0_-3px_0_rgba(0,0,0,0.22),inset_0_2px_0_rgba(255,255,255,0.18)]"),
        )}
        aria-hidden
      >
        <span
          className={cn(
            "absolute inset-[5px] rounded-full border-2",
            locked ? "border-dashed border-tint/20" : "border-[var(--ring)]",
          )}
        />
        {locked ? <Lock className={size === "sm" ? "size-5" : "size-6"} /> : <Icon className={icon} strokeWidth={2} />}
      </span>
      {showLabel ? (
        <span className={cn("text-[0.9375rem] font-semibold leading-snug", locked ? "text-ink-soft" : "text-ink")}>
          {say(label)}
          {locked ? <span className="sr-only">{" "}{say("(locked)")}</span> : null}
        </span>
      ) : (
        <span className="sr-only">{locked ? `${say(label)} ${say("(locked)")}` : say(label)}</span>
      )}
    </div>
  );
}

export default AchievementBadge;
