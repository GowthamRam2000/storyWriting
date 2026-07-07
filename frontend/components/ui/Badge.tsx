"use client";

import { motion } from "framer-motion";
import { Crown, Star, HelpCircle, Bookmark, BookOpen, Lock } from "lucide-react";
import type { AchievementId } from "@/stores/uiStore";

interface BadgeProps {
  achievement: AchievementId;
  size?: "sm" | "md";
  locked?: boolean;
}

const config: Record<
  AchievementId,
  { label: string; icon: typeof Crown; from: string; to: string }
> = {
  "first-story-opened": {
    label: "First Story",
    icon: BookOpen,
    from: "#FF9933",
    to: "#E68A2E",
  },
  "first-story-finished": {
    label: "Story Finished",
    icon: Star,
    from: "#138808",
    to: "#0E6A06",
  },
  "first-question-asked": {
    label: "Curious Mind",
    icon: HelpCircle,
    from: "#4FC3F7",
    to: "#29B6F6",
  },
  "first-bookmark": {
    label: "First Bookmark",
    icon: Bookmark,
    from: "#FF5C8A",
    to: "#E91E63",
  },
  "read-three-stories": {
    label: "Three Stories",
    icon: Crown,
    from: "#9C6FE0",
    to: "#7E57C2",
  },
};

export function AchievementBadge({ achievement, size = "md", locked = false }: BadgeProps) {
  const { label, icon: Icon, from, to } = config[achievement];
  const dim = size === "sm" ? "h-12 w-12" : "h-16 w-16";
  const iconSize = size === "sm" ? 18 : 24;

  if (locked) {
    return (
      <div className={`relative grid place-items-center rounded-full bg-stone-200 text-stone-400 shadow-soft ${dim}`}>
        <Lock size={iconSize - 4} />
        <span className="absolute -bottom-5 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-full bg-stone-100 px-2 py-0.5 text-[10px] font-bold text-stone-500">
          ???
        </span>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ scale: 0, rotate: -12, opacity: 0 }}
      animate={{ scale: 1, rotate: 0, opacity: 1 }}
      transition={{ type: "spring", stiffness: 320, damping: 14, delay: 0.05 }}
      className={`relative grid place-items-center rounded-full text-white shadow-sticker ${dim}`}
      style={{
        background: `linear-gradient(135deg, ${from} 0%, ${to} 100%)`,
      }}
    >
      <div className="absolute inset-0 rounded-full ring-2 ring-white/40" />
      <Icon size={iconSize} className="relative drop-shadow-sm" />
      <span className="absolute -bottom-5 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-full bg-white px-2 py-0.5 text-[10px] font-bold text-ink shadow-sticker">
        {label}
      </span>
    </motion.div>
  );
}

export default AchievementBadge;