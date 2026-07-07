"use client";

import { useEffect, useRef } from "react";

interface ConfettiOptions {
  count?: number;
  durationMs?: number;
  colors?: string[];
}

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  color: string;
  rotation: number;
  vr: number;
  shape: "rect" | "circle";
}

const DEFAULT_COLORS = ["#FF9933", "#FF5C8A", "#4FC3F7", "#4FD1A8", "#FFD54F", "#9C6FE0"];

export function fireConfetti(opts: ConfettiOptions = {}) {
  if (typeof window === "undefined") return;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const baseCount = opts.count ?? 90;
  const { count = reduced ? Math.min(30, baseCount) : baseCount, durationMs = 1800, colors = DEFAULT_COLORS } = opts;
  if (reduced && count === 0) return;

  const canvas = document.createElement("canvas");
  canvas.style.position = "fixed";
  canvas.style.inset = "0";
  canvas.style.pointerEvents = "none";
  canvas.style.zIndex = "9999";
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  document.body.appendChild(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    canvas.remove();
    return;
  }

  const startX = window.innerWidth / 2;
  const startY = window.innerHeight / 3;
  const particles: Particle[] = Array.from({ length: count }, (_, i) => {
    const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.4;
    const speed = 4 + Math.random() * 6;
    return {
      x: startX,
      y: startY,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed - 3,
      size: 4 + Math.random() * 6,
      color: colors[Math.floor(Math.random() * colors.length)],
      rotation: Math.random() * Math.PI * 2,
      vr: (Math.random() - 0.5) * 0.3,
      shape: Math.random() > 0.5 ? "rect" : "circle",
    };
  });

  const start = performance.now();
  let raf = 0;

  function frame(now: number) {
    if (!ctx) return;
    const elapsed = now - start;
    const progress = elapsed / durationMs;
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (const p of particles) {
      p.vy += 0.18;
      p.vx *= 0.99;
      p.x += p.vx;
      p.y += p.vy;
      p.rotation += p.vr;
      const fade = Math.max(0, 1 - progress);
      ctx.save();
      ctx.globalAlpha = fade;
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rotation);
      ctx.fillStyle = p.color;
      if (p.shape === "rect") {
        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
      } else {
        ctx.beginPath();
        ctx.arc(0, 0, p.size / 2, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    if (elapsed < durationMs) {
      raf = requestAnimationFrame(frame);
    } else {
      canvas.remove();
    }
  }

  raf = requestAnimationFrame(frame);
  // Safety cleanup
  setTimeout(() => {
    cancelAnimationFrame(raf);
    canvas.remove();
  }, durationMs + 200);
}

export function ConfettiCannon({ trigger }: { trigger: number }) {
  const lastTrigger = useRef(0);
  useEffect(() => {
    if (trigger > 0 && trigger !== lastTrigger.current) {
      lastTrigger.current = trigger;
      fireConfetti();
    }
  }, [trigger]);
  return null;
}

export default ConfettiCannon;