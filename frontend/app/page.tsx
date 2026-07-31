"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  BookOpen,
  ChevronRight,
  Sparkles,
} from "lucide-react";
import { useAuthStore } from "@/stores/authStore";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { EmpireCard } from "@/components/empires/EmpireCard";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { SpeechBubble } from "@/components/ui/SpeechBubble";

const TITLE_WORDS = [
  { text: "Indian", color: "#FF9933" },
  { text: "Empires", color: "#FF5C8A" },
  { text: "Story", color: "#4FC3F7" },
  { text: "Book", color: "#4FD1A8" },
];

const STEPS = [
  { step: "01", title: "Choose an Empire", desc: "Pick from India's greatest dynasties, each with its own character and legacy.", pose: "wave" as const, color: "#FF9933" },
  { step: "02", title: "Read the Story", desc: "Dive into AI-generated historical fiction with beautiful illustrations.", pose: "read" as const, color: "#4FC3F7" },
  { step: "03", title: "Imagine & Explore", desc: "Every tale is fiction woven into a historical setting — let your imagination roam!", pose: "celebrate" as const, color: "#4FD1A8" },
];

export default function HomePage() {
  const { user } = useAuthStore();
  const { empires } = useLiveEmpires();
  const liveEmpires = empires.filter((e) => e.status === "live");
  // Home teases a handful; /empires/ is the canonical, searchable library.
  const featuredEmpires = liveEmpires.slice(0, 4);

  return (
    <main className="flex-1">
      {/* Hero — layered storybook scene */}
      <section className="relative overflow-hidden px-4 sm:px-6 py-16 sm:py-20 md:py-28">
        {/* Sky gradient */}
        <div className="absolute inset-0 bg-gradient-to-b from-[#FFF3E0] via-[#FFE9A3] to-[#FFE0F0]" />
        {/* Sun */}
        <motion.div
          className="absolute top-10 right-10 sm:right-20 w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-sunshine shadow-sticker-sunshine"
          animate={{ rotate: 360 }}
          transition={{ duration: 30, repeat: Infinity, ease: "linear" }}
        />
        {/* Rays */}
        <div
          className="absolute top-10 right-10 sm:right-20 w-24 h-24 sm:w-32 sm:h-32 opacity-30"
          style={{
            background: "repeating-conic-gradient(from 0deg, #FFD54F 0deg 15deg, transparent 15deg 30deg)",
            borderRadius: "50%",
            maskImage: "radial-gradient(circle, transparent 40%, black 50%)",
            WebkitMaskImage: "radial-gradient(circle, transparent 40%, black 50%)",
          }}
        />
        {/* Rolling hills */}
        <div className="absolute bottom-0 left-0 right-0 h-32 sm:h-40">
          <svg viewBox="0 0 1440 200" preserveAspectRatio="none" className="w-full h-full">
            <path d="M0,120 Q360,60 720,110 T1440,90 L1440,200 L0,200 Z" fill="#B7E9D5" opacity="0.7" />
            <path d="M0,140 Q480,100 960,140 T1440,130 L1440,200 L0,200 Z" fill="#4FD1A8" opacity="0.55" />
          </svg>
        </div>
        {/* Fort silhouette in the distance — left side of the sky, away from sun + CTAs */}
        <svg
          viewBox="0 0 200 80"
          className="absolute top-20 sm:top-24 left-3 sm:left-16 w-24 sm:w-48 opacity-25 pointer-events-none"
          aria-hidden
        >
          <rect x="40" y="40" width="120" height="40" fill="#B7410E" />
          <rect x="30" y="30" width="20" height="50" fill="#B7410E" />
          <rect x="150" y="30" width="20" height="50" fill="#B7410E" />
          <rect x="85" y="20" width="30" height="60" fill="#B7410E" />
          <path d="M85 20 L100 8 L115 20 Z" fill="#8B0000" />
        </svg>
        {/* Floating sparkles */}
        {[
          { top: "18%", left: "12%", d: 0, color: "#FF5C8A" },
          { top: "30%", left: "82%", d: 0.6, color: "#4FC3F7" },
          { top: "55%", left: "18%", d: 1.2, color: "#FFD54F" },
          { top: "22%", left: "55%", d: 1.8, color: "#9C6FE0" },
          { top: "60%", left: "72%", d: 2.4, color: "#4FD1A8" },
        ].map((s, i) => (
          <motion.div
            key={i}
            className="absolute"
            style={{ top: s.top, left: s.left }}
            animate={{ y: [0, -12, 0], rotate: [0, 180, 360], opacity: [0.3, 1, 0.3] }}
            transition={{ duration: 4, repeat: Infinity, ease: "easeInOut", delay: s.d }}
          >
            <Sparkles size={22} style={{ color: s.color }} className="animate-sparkle-twinkle" />
          </motion.div>
        ))}

        <div className="max-w-6xl mx-auto text-center relative z-10">
          {/* Owl + speech bubble */}
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ type: "spring", stiffness: 220, damping: 16, delay: 0.1 }}
            className="flex flex-col items-center gap-2 mb-6"
          >
            <motion.div
              animate={{ y: [0, -6, 0] }}
              transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
            >
              <StoryOwl size={72} pose="wave" followCursor hopOnClick />
            </motion.div>
            <SpeechBubble color="cream" tail="bottom-left">
              Hi friend! Pick an empire to explore!
            </SpeechBubble>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <span className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-saffron/15 text-saffron-ink text-xs sm:text-sm font-bold mb-6 shadow-sticker-sunshine">
              <Sparkles size={14} />
              AI-Powered Historical Fiction for Young Readers
            </span>
          </motion.div>

          {/* Multi-color title with staggered float */}
          <h1 className="font-baloo text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-extrabold mb-4 sm:mb-6 leading-[1.1]">
            {TITLE_WORDS.map((word, i) => (
              <motion.span
                key={word.text}
                initial={{ opacity: 0, y: 30, rotate: -5 }}
                animate={{ opacity: 1, y: 0, rotate: 0 }}
                transition={{ delay: 0.15 + i * 0.1, type: "spring", stiffness: 240, damping: 14 }}
                className="inline-block"
              >
                <motion.span
                  className="inline-block"
                  animate={{ y: [0, i % 2 === 0 ? -4 : -8, 0] }}
                  transition={{ duration: 2.5, repeat: Infinity, ease: "easeInOut", delay: i * 0.2 }}
                  style={{ color: word.color }}
                >
                  {word.text}
                </motion.span>
                {i < TITLE_WORDS.length - 1 && i === 1 && <br className="hidden sm:block" />}
                {i < TITLE_WORDS.length - 1 && i !== 1 && " "}
              </motion.span>
            ))}
          </h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.4 }}
            className="text-base sm:text-lg md:text-xl text-ink-soft max-w-2xl mx-auto mb-8 sm:mb-10 leading-relaxed px-4"
          >
            Discover the grandeur of India&apos;s greatest dynasties through immersive,
            beautifully illustrated stories that breathe history.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.5 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-3 sm:gap-4 px-4"
          >
            <motion.div
              whileHover={{ scale: 1.05, y: -3, rotate: -1 }}
              whileTap={{ scale: 0.95 }}
              transition={{ type: "spring", stiffness: 400, damping: 14 }}
              className="w-full sm:w-auto"
            >
              <Link
                href="/empires/"
                className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] px-6 sm:px-8 py-3 sm:py-3.5 text-white font-bold shadow-sticker hover:shadow-sticker-lg transition-all w-full sm:w-auto justify-center"
              >
                <BookOpen size={20} />
                Open the Library
              </Link>
            </motion.div>
            {!user && (
              <motion.div
                whileHover={{ scale: 1.05, y: -3, rotate: 1 }}
                whileTap={{ scale: 0.95 }}
                transition={{ type: "spring", stiffness: 400, damping: 14 }}
                className="w-full sm:w-auto"
              >
                <Link
                  href="/auth/register/"
                  className="inline-flex items-center gap-2 rounded-2xl border-2 border-candy bg-white px-6 sm:px-8 py-3 sm:py-3.5 text-candy-ink font-bold shadow-sticker-candy hover:bg-candy hover:text-white transition-all w-full sm:w-auto justify-center"
                >
                  Start Reading
                  <ChevronRight size={18} />
                </Link>
              </motion.div>
            )}
          </motion.div>
        </div>
      </section>

      {/* Featured Empires */}
      <section className="px-4 sm:px-6 py-12 sm:py-16 md:py-24 bg-cream">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
            className="text-center mb-10 sm:mb-14"
          >
            <h2 className="font-baloo text-2xl sm:text-3xl md:text-4xl font-extrabold text-ink mb-3">
              Explore the Empires
            </h2>
            <p className="text-ink-soft max-w-xl mx-auto text-sm sm:text-base">
              Each empire holds tales of courage, wisdom, and wonder. Choose one to begin your journey.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5"
          >
            {featuredEmpires.map((empire, i) => (
              <EmpireCard key={empire.id} empire={empire} index={i} />
            ))}
          </motion.div>

          <div className="mt-10 flex justify-center">
            <Link
              href="/empires/"
              className="inline-flex items-center gap-2 rounded-2xl border-2 border-saffron/30 bg-white px-6 py-3 text-sm font-bold text-saffron-ink shadow-sticker transition hover:border-saffron/60 hover:shadow-sticker-lg"
            >
              <BookOpen size={18} />
              {empires.length > 0
                ? `Browse all ${empires.length} empires`
                : "Browse the full library"}
              <ChevronRight size={16} />
            </Link>
          </div>
        </div>
      </section>

      {/* How to start your adventure */}
      <section className="px-4 sm:px-6 py-12 sm:py-16 md:py-24 bg-white">
        <div className="max-w-5xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-10 sm:mb-14"
          >
            <h2 className="font-baloo text-2xl sm:text-3xl font-extrabold text-ink mb-3">
              How to start your adventure
            </h2>
            <p className="text-ink-soft text-sm sm:text-base">
              AI-crafted fictional stories inspired by India&apos;s grand past
            </p>
          </motion.div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 sm:gap-8 relative">
            {/* Dotted connecting path */}
            <svg
              className="absolute top-12 left-1/4 right-1/4 hidden sm:block pointer-events-none"
              height="2"
              viewBox="0 0 300 2"
              preserveAspectRatio="none"
              aria-hidden
            >
              <motion.line
                x1="0" y1="1" x2="300" y2="1"
                stroke="#FFD54F"
                strokeWidth="2"
                strokeDasharray="6 6"
                initial={{ pathLength: 0 }}
                whileInView={{ pathLength: 1 }}
                viewport={{ once: true }}
                transition={{ duration: 1.2, ease: "easeOut" }}
              />
            </svg>

            {STEPS.map((item, i) => (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 30, scale: 0.95 }}
                whileInView={{ opacity: 1, y: 0, scale: 1 }}
                viewport={{ once: true, margin: "-80px" }}
                transition={{ delay: i * 0.15, type: "spring", stiffness: 220, damping: 18 }}
                whileHover={{ y: -6, transition: { type: "spring", stiffness: 300, damping: 15 } }}
                className="text-center relative"
              >
                <motion.div
                  className="mx-auto mb-4 w-20 h-20 sm:w-24 sm:h-24 rounded-3xl flex items-center justify-center shadow-sticker"
                  style={{ backgroundColor: `${item.color}15`, border: `2px solid ${item.color}40` }}
                  whileHover={{ rotate: [0, -8, 8, 0], transition: { duration: 0.5 } }}
                >
                  <StoryOwl size={56} pose={item.pose} />
                </motion.div>
                <span
                  className="inline-block mb-2 px-3 py-1 rounded-full text-xs font-bold text-white"
                  style={{ backgroundColor: item.color }}
                >
                  Step {item.step}
                </span>
                <h3 className="font-baloo text-lg sm:text-xl font-bold text-ink mb-2">{item.title}</h3>
                <p className="text-ink-soft text-sm leading-relaxed">{item.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* About / Disclaimer */}
      <section className="px-4 sm:px-6 py-12 sm:py-16 md:py-24 bg-gradient-to-b from-[#FFF3E0] to-[#FFE0F0]">
        <div className="max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
            className="text-center mb-8 sm:mb-10"
          >
            <h2 className="font-baloo text-2xl sm:text-3xl font-extrabold text-indiaNavy mb-3">
              A Tribute to India&apos;s Legacy
            </h2>
            <p className="text-ink-soft text-sm sm:text-base max-w-2xl mx-auto">
              Celebrating the empires that shaped a nation
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="rounded-card border-2 border-saffron/20 bg-white/90 backdrop-blur-sm p-6 sm:p-8 md:p-10 shadow-sticker"
          >
            <div className="flex flex-col gap-5 text-sm sm:text-base text-ink-soft leading-relaxed">
              <p>
                This project is a heartfelt <strong className="text-ink">tribute to the great empires of India</strong>{" "}
                — from the Mauryas and Guptas to the Cholas, Vijayanagara, Mughals, Marathas, and beyond.
                These dynasties built a civilization of extraordinary depth, and their stories deserve to be remembered.
              </p>
              <p>
                Crafted for <strong className="text-ink">young readers</strong>, this platform uses
                artificial intelligence to weave historical settings into engaging fictional narratives.
                It is designed to spark curiosity about India&apos;s past and encourage children to explore real history.
              </p>
              <div className="rounded-xl bg-sunshine-soft border-2 border-sunshine/40 p-4 sm:p-5 shadow-sticker-sunshine">
                <p className="text-sunshine-ink font-bold mb-1">
                  <Link href="/disclaimer/" className="hover:underline">Please Note</Link>
                </p>
                <p className="text-sunshine-ink text-sm leading-relaxed">
                  The stories here are <strong>works of fiction</strong> inspired by historical periods, not factual accounts.
                  Characters, dialogues, and specific events are imagined by AI to make history come alive.
                  They are <strong>not meant to be taken as historical fact</strong>.
                  We encourage every reader to dive into authentic history books and resources for accurate knowledge.
                </p>
              </div>
              <p>
                Let these tales be a doorway — not the destination — to understanding the magnificent heritage of India.{" "}
                <Link href="/about/" className="font-bold text-saffron hover:underline">
                  Read more about this project →
                </Link>
              </p>
            </div>
          </motion.div>
        </div>
      </section>
    </main>
  );
}