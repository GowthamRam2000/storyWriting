"use client";

import { motion } from "framer-motion";

interface LoadingDuelProps {
  tint?: string;
  caption?: string;
}

const CAPTIONS = [
  "Gathering the stories…",
  "Sharpening the swords…",
  "Waking the storyteller…",
  "Unrolling the scrolls…",
  "Lighting the lamps…",
];

export function LoadingDuel({
  tint = "#FF9933",
  caption,
}: LoadingDuelProps) {
  return (
    <div className="flex flex-col items-center gap-4 md:gap-8 py-6 md:py-12 select-none md:w-full">
      <div
        className="relative w-full max-w-xl md:max-w-4xl h-52 sm:h-64 md:h-[440px] overflow-hidden rounded-card border-2 shadow-sticker-lg transition-all duration-700"
        style={{ borderColor: `${tint}40`, background: "linear-gradient(180deg, #B3E0F8 0%, #FFE9A3 70%, #B7E9D5 100%)" }}
        role="status"
        aria-live="polite"
        aria-label="Loading stories"
      >
        {/* Sun in the corner */}
        <div
          className="absolute top-4 right-4 md:top-10 md:right-10 w-14 h-14 sm:w-16 sm:h-16 md:w-32 md:h-32 rounded-full transition-all duration-700"
          style={{ background: "#FFD54F", boxShadow: "0 0 30px rgba(255,213,79,0.6)" }}
        />

        {/* Clouds (slow drift) */}
        <motion.div
          className="absolute top-8 left-6 md:top-20 md:left-16 w-16 h-5 md:w-32 md:h-10 rounded-full bg-white/80"
          animate={{ x: [0, 40, 0] }}
          transition={{ duration: 8, repeat: Infinity, ease: "easeInOut" }}
        />
        <motion.div
          className="absolute top-14 left-28 md:top-32 md:left-64 w-12 h-4 md:w-24 md:h-8 rounded-full bg-white/70"
          animate={{ x: [0, 30, 0] }}
          transition={{ duration: 9, repeat: Infinity, ease: "easeInOut", delay: 1 }}
        />

        {/* Ground track */}
        <div className="absolute bottom-4 md:bottom-10 left-3 right-3 md:left-8 md:right-8 h-2 md:h-3 rounded-full transition-all duration-700" style={{ background: `${tint}30` }} />
        <div className="absolute bottom-4 md:bottom-10 left-3 right-3 md:left-8 md:right-8 flex justify-between transition-all duration-700">
          {Array.from({ length: 32 }).map((_, i) => (
            <span key={i} className="w-1.5 h-2 md:w-3 md:h-3 rounded-full" style={{ background: `${tint}55` }} />
          ))}
        </div>

        {/* The dueling pair — oscillates left to right and back, looping */}
        <motion.div
          className="absolute bottom-4 md:bottom-10 md:origin-bottom-left md:scale-[1.6]"
          initial={{ left: "5%", x: "0%" }}
          animate={{ left: ["5%", "95%", "5%"], x: ["0%", "-100%", "0%"] }}
          transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
        >
          <DuelPair tint={tint} />
        </motion.div>
      </div>

      <RotatingCaption caption={caption} />
    </div>
  );
}

function RotatingCaption({ caption }: { caption?: string }) {
  if (caption) {
    return <p className="font-baloo text-sm md:text-lg font-bold text-ink-soft">{caption}</p>;
  }
  // Cycle through friendly phrases
  return <CyclingCaption />;
}

function CyclingCaption() {
  return (
    <motion.p
      key="caption-root"
      className="font-baloo text-sm md:text-lg font-bold text-ink-soft"
      animate={{ opacity: [0.5, 1, 0.5] }}
      transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
    >
      {CAPTIONS[0]}
    </motion.p>
  );
}

function DuelPair({ tint }: { tint: string }) {
  return (
    <div className="relative flex items-end" style={{ width: 96, height: 72 }}>
      {/* Owl on the left, facing right */}
      <OwlFighter />
      {/* Clash spark in the middle */}
      <ClashSpark tint={tint} />
      {/* Panda on the right, facing left */}
      <PandaFighter />
    </div>
  );
}

function OwlFighter() {
  return (
    <div className="relative" style={{ width: 44, height: 64 }}>
      <svg viewBox="0 0 48 64" className="w-full h-full">
        {/* Body */}
        <ellipse cx="24" cy="40" rx="16" ry="18" fill="#000080" />
        <ellipse cx="24" cy="44" rx="9" ry="11" fill="#FDF5E6" opacity="0.9" />
        {/* Head */}
        <ellipse cx="24" cy="22" rx="14" ry="13" fill="#000080" />
        <path d="M12 13 L9 7 L15 11 Z" fill="#000080" />
        <path d="M36 13 L39 7 L33 11 Z" fill="#000080" />
        {/* Eyes looking right (at panda) */}
        <circle cx="20" cy="22" r="5" fill="#FDF5E6" />
        <circle cx="28" cy="22" r="5" fill="#FDF5E6" />
        <circle cx="22" cy="22" r="2.4" fill="#000080" />
        <circle cx="30" cy="22" r="2.4" fill="#000080" />
        <circle cx="22.6" cy="21" r="0.8" fill="#fff" />
        <circle cx="30.6" cy="21" r="0.8" fill="#fff" />
        {/* Beak */}
        <path d="M22 28 L26 28 L24 32 Z" fill="#FF9933" />
        {/* Feet */}
        <path d="M20 58 L18 62 M22 58 L22 62 M24 58 L26 62" stroke="#FF9933" strokeWidth="1.4" strokeLinecap="round" />
        {/* Crown */}
        <path d="M16 9 L19 4 L24 7 L29 4 L32 9 L30 12 L18 12 Z" fill="#FFD54F" stroke="#E68A2E" strokeWidth="0.6" />
      </svg>
      {/* Sword in the right wing — clashes (rotates) */}
      <motion.div
        className="absolute"
        style={{ top: 30, left: 30, transformOrigin: "left center" }}
        animate={{ rotate: [-30, 25, -30] }}
        transition={{ duration: 0.6, repeat: Infinity, ease: "easeInOut" }}
      >
        <svg width="20" height="4" viewBox="0 0 20 4">
          {/* Handle */}
          <rect x="0" y="1" width="4" height="2" fill="#8B4513" />
          {/* Guard */}
          <rect x="4" y="0" width="1.5" height="4" fill="#FFD54F" />
          {/* Blade */}
          <rect x="5.5" y="1.2" width="13" height="1.6" fill="#B0BEC5" />
          <rect x="17" y="1.4" width="1.5" height="1.2" fill="#E0E0E0" />
        </svg>
      </motion.div>
    </div>
  );
}

function PandaFighter() {
  return (
    <div className="relative" style={{ width: 44, height: 64 }}>
      <svg viewBox="0 0 48 64" className="w-full h-full">
        {/* Body */}
        <ellipse cx="24" cy="40" rx="16" ry="18" fill="#FFFFFF" stroke="#E5E5E5" strokeWidth="0.6" />
        {/* Head */}
        <ellipse cx="24" cy="22" rx="14" ry="13" fill="#FFFFFF" stroke="#E5E5E5" strokeWidth="0.6" />
        {/* Ears */}
        <circle cx="11" cy="11" r="4.5" fill="#1A1A1A" />
        <circle cx="37" cy="11" r="4.5" fill="#1A1A1A" />
        {/* Eye patches */}
        <ellipse cx="18" cy="22" rx="3.5" ry="4" fill="#1A1A1A" transform="rotate(-15 18 22)" />
        <ellipse cx="30" cy="22" rx="3.5" ry="4" fill="#1A1A1A" transform="rotate(15 30 22)" />
        {/* Eyes looking left (at owl) */}
        <circle cx="19" cy="22" r="1.6" fill="#1A1A1A" />
        <circle cx="29" cy="22" r="1.6" fill="#1A1A1A" />
        <circle cx="19.4" cy="21.4" r="0.5" fill="#fff" />
        <circle cx="29.4" cy="21.4" r="0.5" fill="#fff" />
        {/* Nose */}
        <ellipse cx="24" cy="27" rx="1.5" ry="1" fill="#1A1A1A" />
        {/* Mouth */}
        <path d="M22 29 Q24 30.5 26 29" stroke="#1A1A1A" strokeWidth="0.8" fill="none" strokeLinecap="round" />
        {/* Arms (black) */}
        <ellipse cx="9" cy="38" rx="4" ry="6" fill="#1A1A1A" transform="rotate(20 9 38)" />
        <ellipse cx="39" cy="38" rx="4" ry="6" fill="#1A1A1A" transform="rotate(-20 39 38)" />
        {/* Feet */}
        <ellipse cx="18" cy="58" rx="4" ry="2.5" fill="#1A1A1A" />
        <ellipse cx="30" cy="58" rx="4" ry="2.5" fill="#1A1A1A" />
      </svg>
      {/* Sword in the left arm — clashes (rotates) */}
      <motion.div
        className="absolute"
        style={{ top: 30, left: -6, transformOrigin: "right center" }}
        animate={{ rotate: [30, -25, 30] }}
        transition={{ duration: 0.6, repeat: Infinity, ease: "easeInOut" }}
      >
        <svg width="20" height="4" viewBox="0 0 20 4">
          {/* Blade (points left, toward owl) */}
          <rect x="1" y="1.4" width="1.5" height="1.2" fill="#E0E0E0" />
          <rect x="2.5" y="1.2" width="13" height="1.6" fill="#B0BEC5" />
          {/* Guard */}
          <rect x="15.5" y="0" width="1.5" height="4" fill="#FFD54F" />
          {/* Handle */}
          <rect x="17" y="1" width="3" height="2" fill="#8B4513" />
        </svg>
      </motion.div>
    </div>
  );
}

function ClashSpark({ tint }: { tint: string }) {
  return (
    <motion.div
      className="absolute"
      style={{ top: 22, left: 42, width: 14, height: 14 }}
      animate={{ scale: [0, 1.2, 0], opacity: [0, 1, 0], rotate: [0, 90, 180] }}
      transition={{ duration: 0.6, repeat: Infinity, ease: "easeOut" }}
    >
      <svg viewBox="0 0 14 14" className="w-full h-full">
        <path
          d="M7 0 L8.5 5.5 L14 7 L8.5 8.5 L7 14 L5.5 8.5 L0 7 L5.5 5.5 Z"
          fill={tint}
          stroke="#FFFFFF"
          strokeWidth="0.8"
        />
      </svg>
    </motion.div>
  );
}

export default LoadingDuel;