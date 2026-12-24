"use client";

import React, { useEffect, useRef } from "react";

export type OwlPose =
  | "idle"
  | "wave"
  | "read"
  | "think"
  | "celebrate"
  | "sleep"
  | "oops"
  | "point";

interface StoryOwlProps {
  className?: string;
  size?: number;
  crown?: boolean;
  pose?: OwlPose;
  animate?: boolean;
  hopOnClick?: boolean;
  followCursor?: boolean;
}

// Hook: owl pupils follow the cursor on desktop (rAF-throttled, disabled on touch + reduced-motion).
function useOwlGaze(
  followCursor: boolean,
  pupilRef: React.RefObject<SVGGElement | null>,
) {
  useEffect(() => {
    if (!followCursor) return;
    if (typeof window === "undefined") return;
    const coarse = window.matchMedia("(pointer: coarse)").matches;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (coarse || reduced) return;

    let raf = 0;
    let targetX = 0;
    let targetY = 0;
    let curX = 0;
    let curY = 0;

    const onMove = (e: MouseEvent) => {
      targetX = Math.max(-1, Math.min(1, (e.clientX / window.innerWidth) * 2 - 1));
      targetY = Math.max(-1, Math.min(1, (e.clientY / window.innerHeight) * 2 - 1));
      if (!raf) raf = requestAnimationFrame(tick);
    };
    const tick = () => {
      curX += (targetX - curX) * 0.12;
      curY += (targetY - curY) * 0.12;
      if (pupilRef.current) {
        pupilRef.current.style.transform = `translate(${curX * 1.6}px, ${curY * 1.6}px)`;
      }
      if (Math.abs(targetX - curX) > 0.01 || Math.abs(targetY - curY) > 0.01) {
        raf = requestAnimationFrame(tick);
      } else {
        raf = 0;
      }
    };
    window.addEventListener("mousemove", onMove);
    return () => {
      window.removeEventListener("mousemove", onMove);
      if (raf) cancelAnimationFrame(raf);
    };
  }, [followCursor, pupilRef]);
}

// Palette: indigo dye body, palm-leaf face, turmeric beak and feet. The owl is
// the reader's Q&A guide only, so it stays still apart from an optional gaze.
const OWL = {
  body: "#1C2557",
  wing: "#283370",
  face: "#F8F1DE",
  belly: "#F3EBD6",
  pupil: "#121838",
  beak: "#F0A81C",
  line: "#D9C79A",
  muted: "#7A81A6",
};

export function StoryOwl({
  className = "",
  size = 48,
  crown = true,
  pose = "idle",
  animate = true,
  // Accepted for older call sites; the hop animation is retired.
  hopOnClick = false,
  followCursor = false,
}: StoryOwlProps) {
  const pupilRef = useRef<SVGGElement | null>(null);
  useOwlGaze(followCursor && animate, pupilRef);
  void hopOnClick;

  const showBook = pose === "read";
  const showThought = pose === "think";
  const showZzz = pose === "sleep";
  const eyesClosed = pose === "sleep";
  const wingsUp = pose === "celebrate";
  const wingRaised = pose === "wave" || pose === "point";
  const worried = pose === "oops";

  const leftWing = wingsUp ? "rotate(-25 16 40)" : pose === "point" ? "rotate(15 16 40)" : undefined;
  const rightWing = wingsUp ? "rotate(25 48 40)" : wingRaised ? "rotate(-20 48 40)" : undefined;

  return (
    <svg width={size} height={size} viewBox="0 0 64 64" fill="none" className={className} aria-hidden>
      {showZzz && (
        <g fill={OWL.muted} fontWeight="700">
          <text x="46" y="14" fontSize="9">z</text>
          <text x="52" y="20" fontSize="11">z</text>
        </g>
      )}

      {showThought && (
        <g>
          <circle cx="51" cy="11" r="7" fill={OWL.face} stroke={OWL.line} strokeWidth="1" />
          <circle cx="43" cy="18" r="2.6" fill={OWL.face} stroke={OWL.line} strokeWidth="0.8" />
          <text x="51" y="14" fontSize="8" fontWeight="700" fill={OWL.body} textAnchor="middle">?</text>
        </g>
      )}

      <ellipse cx="32" cy="40" rx="18" ry="18" fill={OWL.body} />
      <ellipse cx="32" cy="44" rx="9.5" ry="10.5" fill={OWL.belly} />
      <path d="M27 41 q2.5 2 5 0 q2.5 2 5 0 M27 46 q2.5 2 5 0 q2.5 2 5 0" stroke={OWL.line} strokeWidth="1" fill="none" strokeLinecap="round" />

      <path d="M16 38 Q12 44 16 52 Q22 50 22 42 Z" fill={OWL.wing} transform={leftWing} />
      <path d="M48 38 Q52 44 48 52 Q42 50 42 42 Z" fill={OWL.wing} transform={rightWing} />

      {showBook && (
        <g transform="translate(20, 50)">
          <rect x="0" y="0" width="24" height="12" rx="1.5" fill={OWL.face} stroke={OWL.line} strokeWidth="0.8" />
          <path d="M12 0 L12 12" stroke={OWL.line} strokeWidth="0.8" />
        </g>
      )}

      <ellipse cx="32" cy="24" rx="18" ry="16" fill={OWL.body} />
      <path d="M18 14 L14 8 L22 12 Z" fill={OWL.body} />
      <path d="M46 14 L50 8 L42 12 Z" fill={OWL.body} />

      <circle cx="25" cy="24" r="7" fill={OWL.face} />
      <circle cx="39" cy="24" r="7" fill={OWL.face} />
      {eyesClosed ? (
        <>
          <path d="M20 24 Q25 27 30 24" stroke={OWL.pupil} strokeWidth="1.6" strokeLinecap="round" fill="none" />
          <path d="M34 24 Q39 27 44 24" stroke={OWL.pupil} strokeWidth="1.6" strokeLinecap="round" fill="none" />
        </>
      ) : (
        <g ref={pupilRef}>
          <circle cx="26" cy="25" r="3.2" fill={OWL.pupil} />
          <circle cx="40" cy="25" r="3.2" fill={OWL.pupil} />
          <circle cx="27" cy="24" r="1" fill={OWL.face} />
          <circle cx="41" cy="24" r="1" fill={OWL.face} />
        </g>
      )}
      {worried && (
        <path d="M19 15.5 L29 17.5 M45 15.5 L35 17.5" stroke={OWL.face} strokeWidth="1.4" strokeLinecap="round" />
      )}

      <path d="M30 30 L34 30 L32 35 Z" fill={OWL.beak} />
      <path d="M26 58 L24 62 M28 58 L28 62 M30 58 L32 62 M38 58 L36 62 M40 58 L40 62 M42 58 L44 62" stroke={OWL.beak} strokeWidth="1.6" strokeLinecap="round" />

      {crown && (
        <path d="M23 9 L26 3.5 L32 7 L38 3.5 L41 9 L39.5 12 L24.5 12 Z" fill={OWL.beak} stroke={OWL.body} strokeWidth="0.6" />
      )}
    </svg>
  );
}

export default StoryOwl;
