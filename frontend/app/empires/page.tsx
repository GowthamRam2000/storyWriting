"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Search, Sparkles, X } from "lucide-react";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { EmpireCard } from "@/components/empires/EmpireCard";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { SpeechBubble } from "@/components/ui/SpeechBubble";

export default function EmpiresPage() {
  const { empires } = useLiveEmpires();
  const [query, setQuery] = useState("");

  const { live, soon } = useMemo(() => {
    const q = query.trim().toLowerCase();
    const matches = q
      ? empires.filter((e) =>
          [e.name, e.region, e.description, e.timePeriod]
            .filter(Boolean)
            .some((field) => String(field).toLowerCase().includes(q)),
        )
      : empires;
    return {
      live: matches.filter((e) => e.status === "live"),
      soon: matches.filter((e) => e.status === "soon"),
    };
  }, [empires, query]);

  const noMatches = query.trim() !== "" && live.length === 0 && soon.length === 0;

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
      <div className="py-12 md:py-16">
        <div className="page-shell px-4 sm:px-6">
          <div className="relative mb-8 max-w-md mx-auto">
            <Search
              size={18}
              className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink-soft"
            />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search empires, regions, eras…"
              aria-label="Search empires"
              className="w-full rounded-2xl border-2 border-stone-200 bg-white py-3 pl-11 pr-10 text-sm text-ink shadow-sticker outline-none transition focus:border-saffron/60"
            />
            {query && (
              <button
                onClick={() => setQuery("")}
                aria-label="Clear search"
                className="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-1 text-ink-soft transition hover:bg-stone-100"
              >
                <X size={16} />
              </button>
            )}
          </div>

          {noMatches ? (
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              className="py-16 text-center"
            >
              <StoryOwl size={72} pose="oops" />
              <h2 className="font-baloo mt-4 text-xl font-bold text-ink">
                No empires match “{query}”
              </h2>
              <button
                onClick={() => setQuery("")}
                className="mt-4 rounded-2xl bg-saffron px-5 py-2.5 text-sm font-bold text-white shadow-sticker transition hover:shadow-sticker-lg"
              >
                Show all empires
              </button>
            </motion.div>
          ) : (
            <div className="space-y-10 sm:space-y-12">
              {live.length > 0 && (
                <section>
                  <div className="mb-4 sm:mb-5 flex items-center gap-2">
                    <Sparkles size={16} className="text-mint-ink" />
                    <h2 className="font-baloo text-lg sm:text-xl font-extrabold text-ink">Ready to read</h2>
                    <span className="rounded-full bg-mint-soft px-2.5 py-0.5 text-[11px] font-bold text-mint-ink">
                      {live.length} live
                    </span>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 3xl:grid-cols-5 4xl:grid-cols-6 gap-4 sm:gap-5">
                    {live.map((empire, i) => (
                      <EmpireCard key={empire.id} empire={empire} index={i} />
                    ))}
                  </div>
                </section>
              )}

              {soon.length > 0 && (
                <section>
                  <div className="mb-4 sm:mb-5 flex items-center gap-2">
                    <h2 className="font-baloo text-lg sm:text-xl font-extrabold text-stone-600">Coming soon</h2>
                    <span className="rounded-full border border-stone-300 bg-stone-100 px-2.5 py-0.5 text-[11px] font-semibold text-stone-600">
                      {soon.length}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 3xl:grid-cols-5 4xl:grid-cols-6 gap-4 sm:gap-5">
                    {soon.map((empire, i) => (
                      <EmpireCard key={empire.id} empire={empire} index={i} />
                    ))}
                  </div>
                </section>
              )}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
