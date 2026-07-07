"use client";

import { motion } from "framer-motion";
import { ReactNode } from "react";
import { StoryOwl } from "@/components/icons/StoryOwl";

interface AuthCardProps {
  title: string;
  subtitle: string;
  delay?: number;
  pose?: "wave" | "idle";
  children: ReactNode;
}

export function AuthCard({ title, subtitle, delay = 0.1, pose = "wave", children }: AuthCardProps) {
  return (
    <>
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        className="flex flex-col items-center text-center mb-8"
      >
        <motion.div
          initial={{ scale: 0.7, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ type: "spring", stiffness: 220, damping: 14, delay: 0.05 }}
          className="mb-3"
        >
          <motion.div
            animate={{ y: [0, -5, 0] }}
            transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
          >
            <StoryOwl size={80} pose={pose} followCursor />
          </motion.div>
        </motion.div>
        <h1 className="font-baloo text-3xl font-extrabold text-indiaNavy mb-1">{title}</h1>
        <p className="text-ink-soft">{subtitle}</p>
      </motion.div>
      <motion.div
        initial={{ opacity: 0, y: 30, scale: 0.97 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1], delay }}
        className="rounded-card border-2 border-saffron/20 bg-white p-6 sm:p-8 shadow-sticker-lg"
      >
        {children}
      </motion.div>
    </>
  );
}

export default AuthCard;