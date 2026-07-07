"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X } from "lucide-react";
import { ReactNode } from "react";

interface SpeechBubbleProps {
  children: ReactNode;
  tail?: "left" | "right" | "bottom-left" | "bottom-right";
  color?: "candy" | "sky" | "sunshine" | "mint" | "grape" | "cream";
  dismissible?: boolean;
  onDismiss?: () => void;
  className?: string;
}

const colorMap: Record<string, { bg: string; border: string; text: string; tail: string }> = {
  candy: { bg: "bg-candy-soft", border: "border-candy/30", text: "text-candy-ink", tail: "#FFB3CD" },
  sky: { bg: "bg-sky-soft", border: "border-sky/30", text: "text-sky-ink", tail: "#B3E0F8" },
  sunshine: { bg: "bg-sunshine-soft", border: "border-sunshine/40", text: "text-sunshine-ink", tail: "#FFE9A3" },
  mint: { bg: "bg-mint-soft", border: "border-mint/30", text: "text-mint-ink", tail: "#B7E9D5" },
  grape: { bg: "bg-grape-soft", border: "border-grape/30", text: "text-grape-ink", tail: "#CDB7EE" },
  cream: { bg: "bg-cream-warm", border: "border-saffron/20", text: "text-ink", tail: "#FFF1D6" },
};

export function SpeechBubble({
  children,
  tail = "bottom-left",
  color = "cream",
  dismissible = false,
  onDismiss,
  className = "",
}: SpeechBubbleProps) {
  const c = colorMap[color];

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, scale: 0.85, y: 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.85, y: 8 }}
        transition={{ type: "spring", stiffness: 320, damping: 18 }}
        className={`relative inline-flex max-w-xs items-center gap-2 rounded-2xl border-2 px-4 py-2.5 text-sm font-semibold shadow-sticker ${c.bg} ${c.border} ${c.text} ${className}`}
        role="note"
      >
        {children}
        {dismissible && (
          <button
            onClick={onDismiss}
            className="ml-1 rounded-full p-0.5 opacity-60 transition hover:bg-black/10 hover:opacity-100"
            aria-label="Dismiss"
          >
            <X size={14} />
          </button>
        )}
        {/* Tail */}
        {tail === "bottom-left" && (
          <div
            className="absolute -bottom-2 left-6 h-4 w-4 rotate-45 border-b-2 border-l-2"
            style={{ backgroundColor: c.tail, borderColor: c.tail }}
          />
        )}
        {tail === "bottom-right" && (
          <div
            className="absolute -bottom-2 right-6 h-4 w-4 rotate-45 border-b-2 border-l-2"
            style={{ backgroundColor: c.tail, borderColor: c.tail }}
          />
        )}
        {tail === "left" && (
          <div
            className="absolute -left-2 top-1/2 h-4 w-4 -translate-y-1/2 rotate-45 border-b-2 border-l-2"
            style={{ backgroundColor: c.tail, borderColor: c.tail }}
          />
        )}
        {tail === "right" && (
          <div
            className="absolute -right-2 top-1/2 h-4 w-4 -translate-y-1/2 rotate-45 border-t-2 border-r-2"
            style={{ backgroundColor: c.tail, borderColor: c.tail }}
          />
        )}
      </motion.div>
    </AnimatePresence>
  );
}

export default SpeechBubble;