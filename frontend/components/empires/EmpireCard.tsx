"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { BookOpen, ChevronRight, MapPin, Sparkles } from "lucide-react";
import { empireIconMap } from "@/components/icons/EmpireIcons";
import type { LiveEmpire } from "@/hooks/useLiveEmpires";

const KIDS_PALETTE = ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0", "#138808", "#FF6B35"];

export function EmpireCard({
  empire,
  index,
  ctaLabel = "View stories",
}: {
  empire: LiveEmpire;
  index: number;
  ctaLabel?: string;
}) {
  const IconComponent = empire.icon ? empireIconMap[empire.icon] : null;
  const isLive = empire.status === "live";
  const dimmed = empire.status === "soon";
  const displayColor = dimmed
    ? "#8A8A8A"
    : empire.color || KIDS_PALETTE[index % KIDS_PALETTE.length];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      // Capped so a long grid still finishes appearing promptly.
      transition={{ duration: 0.5, delay: Math.min(index, 8) * 0.04, ease: [0.34, 1.56, 0.64, 1] }}
      whileHover={{ y: -8, rotate: -1 }}
      whileTap={{ scale: 0.97 }}
    >
      <Link
        href={`/empires/${empire.id}/`}
        className="group relative block h-full"
        aria-label={`${empire.name} ${isLive ? "is live" : "is coming soon"}`}
      >
        <div
          className={`relative h-full overflow-hidden rounded-card border transition-all duration-500 ${
            dimmed
              ? "border-stone-200 bg-stone-100 shadow-none saturate-0 hover:border-stone-300"
              : "border-stone-200 bg-white shadow-sticker hover:shadow-sticker-lg"
          }`}
        >
          <div className="relative h-32 sm:h-36 overflow-hidden">
            {empire.imageUrl ? (
              <img
                src={empire.imageUrl}
                alt={empire.name}
                className={`w-full h-full object-cover transition-transform duration-700 ${
                  dimmed ? "opacity-25 grayscale contrast-75" : "group-hover:scale-110"
                }`}
                loading="lazy"
                onError={(e) => {
                  (e.target as HTMLImageElement).style.display = "none";
                }}
              />
            ) : null}
            <div
              className="absolute inset-0 opacity-90"
              style={{
                background: dimmed
                  ? "linear-gradient(135deg, rgba(120,113,108,0.18) 0%, rgba(87,83,78,0.28) 100%)"
                  : `linear-gradient(135deg, ${displayColor}22 0%, ${displayColor}55 100%)`,
              }}
            />
            <div
              className="absolute inset-0 opacity-[0.10]"
              style={{
                backgroundImage: `radial-gradient(circle at 2px 2px, ${displayColor} 1px, transparent 0)`,
                backgroundSize: "20px 20px",
              }}
            />
            <div className="absolute inset-0 flex items-center justify-center">
              <motion.div
                className="flex items-center justify-center w-14 h-14 sm:w-16 sm:h-16 rounded-2xl text-white shadow-sticker animate-wiggle"
                style={{ backgroundColor: displayColor + "DD" }}
                whileHover={{ scale: 1.15, y: -2 }}
                transition={{ type: "spring", stiffness: 300, damping: 12 }}
              >
                {IconComponent ? <IconComponent size={28} /> : <BookOpen size={28} />}
              </motion.div>
            </div>
            <div className="absolute right-3 top-3">
              {isLive ? (
                <span className="inline-flex items-center gap-1 rounded-full border border-mint-soft bg-mint-soft/95 px-2.5 py-1 text-[11px] font-bold text-mint-ink shadow-sm">
                  <Sparkles size={10} className="animate-sparkle-twinkle" />
                  Live
                </span>
              ) : (
                <span className="rounded-full border border-stone-300 bg-stone-100/95 px-2.5 py-1 text-[11px] font-semibold text-stone-600 shadow-sm">
                  Coming soon
                </span>
              )}
            </div>
          </div>

          <div className="p-5 sm:p-6 flex flex-col">
            <div className="flex items-center gap-3 mb-2">
              <div className="min-w-0">
                <h3
                  className={`font-baloo text-base sm:text-lg font-bold truncate ${
                    dimmed ? "text-stone-600" : "text-ink"
                  }`}
                >
                  {empire.name}
                </h3>
                <div className="flex items-center gap-1 text-[11px] sm:text-xs text-ink-soft">
                  <MapPin size={11} />
                  <span className="truncate">{empire.region}</span>
                </div>
              </div>
            </div>
            <p
              className={`text-sm leading-relaxed flex-1 mb-4 line-clamp-3 ${
                dimmed ? "text-stone-500" : "text-ink-soft"
              }`}
            >
              {empire.description}
            </p>
            <div className="flex items-center justify-between pt-3 border-t border-stone-100">
              <span className="text-[11px] sm:text-xs font-semibold text-ink-soft tracking-wide uppercase">
                {empire.timePeriod}
              </span>
              <div
                className="flex items-center gap-1 text-xs sm:text-sm font-bold transition-opacity opacity-0 group-hover:opacity-100"
                style={{ color: displayColor }}
              >
                <span>{ctaLabel}</span>
                <ChevronRight size={14} className="group-hover:translate-x-1 transition-transform" />
              </div>
            </div>
          </div>

          <motion.div
            className="absolute left-0 top-0 bottom-0 w-1.5 origin-top rounded-l-2xl"
            style={{ backgroundColor: displayColor }}
            initial={{ scaleY: 0 }}
            whileHover={{ scaleY: 1 }}
            animate={{ scaleY: 0 }}
            transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
          />
        </div>
      </Link>
    </motion.div>
  );
}
