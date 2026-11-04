import { BookOpen, Bookmark, Crown, HelpCircle, Lock, Star, type LucideIcon } from "lucide-react";
import type { AchievementId } from "@/stores/uiStore";
import { cn } from "@/lib/utils";

interface BadgeProps {
  achievement: AchievementId;
  size?: "sm" | "md";
  locked?: boolean;
  /** Hide the caption when the label is shown elsewhere (the toast). */
  showLabel?: boolean;
  className?: string;
}

// Fills are spelled out so Tailwind can see them. Era jewels only: white icons
// on these fills all clear 4.6:1 (DESIGN.md contrast rules).
export const ACHIEVEMENTS: Record<AchievementId, { label: string; icon: LucideIcon; fill: string }> = {
  "first-story-opened": { label: "First story opened", icon: BookOpen, fill: "bg-era-classical" },
  "first-story-finished": { label: "First story finished", icon: Star, fill: "bg-era-ancient" },
  "first-question-asked": { label: "First question asked", icon: HelpCircle, fill: "bg-era-modern" },
  "first-bookmark": { label: "First bookmark", icon: Bookmark, fill: "bg-era-medieval" },
  "read-three-stories": { label: "Three stories read", icon: Crown, fill: "bg-indigo" },
};

export const ALL_ACHIEVEMENTS = Object.keys(ACHIEVEMENTS) as AchievementId[];

/**
 * An achievement as a medallion: a jewel-coloured disc with a white icon and an
 * inner ring, the label beneath in sentence case. Locked ones are a quiet
 * limewash disc with a lock.
 */
export function AchievementBadge({ achievement, size = "md", locked = false, showLabel = true, className }: BadgeProps) {
  const { label, icon: Icon, fill } = ACHIEVEMENTS[achievement];
  const disc = size === "sm" ? "size-14" : "size-20";
  const icon = size === "sm" ? "size-6" : "size-8";

  return (
    <div className={cn("flex flex-col items-center gap-2 text-center", className)}>
      <span
        className={cn(
          "relative grid shrink-0 place-items-center rounded-full",
          disc,
          locked ? "bg-limewash-deep text-ink-faint" : cn(fill, "text-white"),
        )}
        aria-hidden
      >
        <span
          className={cn(
            "absolute inset-[5px] rounded-full border-2",
            locked ? "border-dashed border-line" : "border-white/55",
          )}
        />
        {locked ? <Lock className={size === "sm" ? "size-5" : "size-6"} /> : <Icon className={icon} strokeWidth={2} />}
      </span>
      {showLabel ? (
        <span className={cn("text-sm font-semibold leading-snug", locked ? "text-ink-soft" : "text-ink")}>
          {label}
          {locked ? <span className="sr-only"> (locked)</span> : null}
        </span>
      ) : (
        <span className="sr-only">{locked ? `${label} (locked)` : label}</span>
      )}
    </div>
  );
}

export default AchievementBadge;
