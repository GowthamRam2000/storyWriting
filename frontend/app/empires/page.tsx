"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { BookOpen, ChevronRight, MapPin, Sparkles } from "lucide-react";
import { empireIconMap } from "@/components/icons/EmpireIcons";
import { LiveEmpire, useLiveEmpires } from "@/hooks/useLiveEmpires";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { SpeechBubble } from "@/components/ui/SpeechBubble";

const KIDS_PALETTE = ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0", "#138808", "#FF6B35"];

function EmpireCard({ empire, index }: { empire: LiveEmpire; index: number }) {
  const IconComponent = empire.icon ? empireIconMap[empire.icon] : null;
  const isLive = empire.status === "live";
  const isSoon = empire.status === "soon";
  const dimmed = isSoon;
  const displayColor = dimmed ? "#8A8A8A" : (isLive ? empire.color : empire.color || KIDS_PALETTE[index % KIDS_PALETTE.length]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.5, delay: index * 0.04, ease: [0.34, 1.56, 0.64, 1] }}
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
                {IconComponent ? (
                  <IconComponent size={28} />
                ) : (
                  <BookOpen size={28} />
                )}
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
                <h3 className={`font-baloo text-base sm:text-lg font-bold truncate ${dimmed ? "text-stone-600" : "text-ink"}`}>
                  {empire.name}
                </h3>
                <div className="flex items-center gap-1 text-[11px] sm:text-xs text-ink-soft">
                  <MapPin size={11} />
                  <span className="truncate">{empire.region}</span>
                </div>
              </div>
            </div>
            <p className={`text-sm leading-relaxed flex-1 mb-4 line-clamp-3 ${dimmed ? "text-stone-500" : "text-ink-soft"}`}>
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
                <span>View stories</span>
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

export default function EmpiresPage() {
  const { empires } = useLiveEmpires();
  // Live empires lead the grid on every device; sort() is stable so the
  // curated lib/empires.ts order holds within each group.
  const orderedEmpires = [...empires].sort(
    (a, b) => Number(b.status === "live") - Number(a.status === "live"),
  );

  return (
    <main className="flex-1 bg-cream">
      {/* Header */}
      <div className="relative overflow-hidden px-4 sm:px-6 py-16 md:py-20 bg-gradient-to-b from-[#FFF3E0] via-[#FFE9A3] to-[#FFE0F0]">
        <motion.div
          className="absolute top-10 right-10 sm:right-20 w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-sunshine shadow-sticker-sunshine"
          animate={{ rotate: 360 }}
          transition={{ duration: 30, repeat: Infinity, ease: "linear" }}
        />
        {[
          { top: "25%", left: "10%", d: 0, color: "#FF5C8A" },
          { top: "60%", left: "85%", d: 0.8, color: "#4FC3F7" },
          { top: "40%", left: "70%", d: 1.6, color: "#4FD1A8" },
        ].map((s, i) => (
          <motion.div
            key={i}
            className="absolute"
            style={{ top: s.top, left: s.left }}
            animate={{ y: [0, -12, 0], rotate: [0, 180, 360], opacity: [0.3, 1, 0.3] }}
            transition={{ duration: 4, repeat: Infinity, ease: "easeInOut", delay: s.d }}
          >
            <Sparkles size={24} style={{ color: s.color }} className="animate-sparkle-twinkle" />
          </motion.div>
        ))}
        <div className="max-w-5xl mx-auto text-center relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <motion.div
              className="mx-auto mb-4 w-20 h-20"
              animate={{ y: [0, -6, 0] }}
              transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
            >
              <StoryOwl size={80} pose="point" followCursor />
            </motion.div>
            <span className="inline-block px-4 py-1.5 rounded-full bg-saffron/15 text-saffron-ink text-sm font-bold mb-4 shadow-sticker-sunshine">
              The Library
            </span>
            <h1 className="font-baloo text-4xl md:text-5xl font-extrabold text-indiaNavy mb-4">
              Explore the Empires
            </h1>
            <p className="text-ink-soft text-lg max-w-xl mx-auto mb-4">
              Each empire holds tales of courage, wisdom, and wonder. Choose one to begin your journey.
            </p>
            <div className="flex justify-center">
              <SpeechBubble color="sky" tail="bottom-left">
                Which adventure today?
              </SpeechBubble>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Grid */}
      <div className="px-4 sm:px-6 py-12 md:py-16">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-5"
          >
            {orderedEmpires.map((empire, i) => (
              <EmpireCard key={empire.id} empire={empire} index={i} />
            ))}
          </motion.div>
        </div>
      </div>
    </main>
  );
}