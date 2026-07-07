"use client";

import React, { useEffect, useRef, useState } from "react";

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

export function StoryOwl({
  className = "",
  size = 48,
  crown = true,
  pose = "idle",
  animate = true,
  hopOnClick = false,
  followCursor = false,
}: StoryOwlProps) {
  const pupilRef = useRef<SVGGElement | null>(null);
  const [hopping, setHopping] = useState(false);
  useOwlGaze(followCursor, pupilRef);

  const onClick = () => {
    if (!hopOnClick) return;
    setHopping(true);
    window.setTimeout(() => setHopping(false), 500);
  };

  // Pose-specific extras
  const showBook = pose === "read";
  const showThought = pose === "think";
  const showZzz = pose === "sleep";
  const showBandage = pose === "oops";
  const wingWave = pose === "wave" && animate;
  const wingsUp = pose === "celebrate";
  const wingPoint = pose === "point";
  const eyesClosed = pose === "sleep";

  // Wing rotation based on pose
  const leftWingTransform = wingsUp
    ? "rotate(-25 16 40)"
    : wingPoint
    ? "rotate(15 16 40)"
    : wingWave
    ? "rotate(0 16 40)"
    : "rotate(0 16 40)";
  const rightWingTransform = wingsUp
    ? "rotate(25 48 40)"
    : wingWave
    ? "rotate(-20 48 40)"
    : "rotate(0 48 40)";

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      className={`${className} ${hopping ? "animate-hop" : ""}`}
      onClick={onClick}
      style={{ cursor: hopOnClick ? "pointer" : undefined }}
      aria-hidden
    >
      {/* Zzz for sleep */}
      {showZzz && (
        <g>
          <text
            x="46"
            y="14"
            fontSize="9"
            fontWeight="700"
            fill="#9C6FE0"
            className="animate-z-float"
          >
            z
          </text>
          <text
            x="52"
            y="20"
            fontSize="11"
            fontWeight="700"
            fill="#9C6FE0"
            className="animate-z-float"
            style={{ animationDelay: "0.7s" }}
          >
            Z
          </text>
        </g>
      )}

      {/* Thought bubble for think */}
      {showThought && (
        <g>
          <circle cx="50" cy="12" r="7" fill="white" stroke="#FFD54F" strokeWidth="1" />
          <circle cx="42" cy="18" r="3" fill="white" stroke="#FFD54F" strokeWidth="0.8" />
          <text x="50" y="15" fontSize="7" fontWeight="700" fill="#9C6FE0" textAnchor="middle">
            ?
          </text>
        </g>
      )}

      {/* Body */}
      <ellipse cx="32" cy="40" rx="18" ry="18" fill="#000080" />
      <ellipse cx="32" cy="40" rx="14" ry="14" fill="#FF9933" opacity="0.18" />
      {/* Belly */}
      <ellipse cx="32" cy="44" rx="9" ry="10" fill="#FDF5E6" opacity="0.9" />

      {/* Wings (pose-driven) */}
      <g style={{ transform: leftWingTransform, transformOrigin: "16px 40px", transformBox: "fill-box" }}>
        <path
          d="M16 38 Q12 44 16 52 Q22 50 22 42 Z"
          fill="#000080"
          opacity="0.9"
          className={wingWave ? "animate-wave-wing" : ""}
        />
      </g>
      <g style={{ transform: rightWingTransform, transformOrigin: "48px 40px", transformBox: "fill-box" }}>
        <path
          d="M48 38 Q52 44 48 52 Q42 50 42 42 Z"
          fill="#000080"
          opacity="0.9"
        />
      </g>

      {/* Book for read pose */}
      {showBook && (
        <g transform="translate(20, 50)">
          <rect x="0" y="0" width="24" height="14" rx="1.5" fill="#FFD54F" stroke="#E6A800" strokeWidth="0.8" />
          <path d="M12 0 L12 14" stroke="#E6A800" strokeWidth="0.8" />
          <path d="M3 4 L9 4 M3 7 L9 7 M3 10 L9 10 M15 4 L21 4 M15 7 L21 7 M15 10 L21 10" stroke="#000080" strokeWidth="0.5" opacity="0.5" />
        </g>
      )}

      {/* Head */}
      <ellipse cx="32" cy="24" rx="18" ry="16" fill="#000080" />
      {/* Ear tufts */}
      <path d="M18 14 L14 8 L22 12 Z" fill="#000080" />
      <path d="M46 14 L50 8 L42 12 Z" fill="#000080" />

      {/* Bandage for oops */}
      {showBandage && (
        <g transform="translate(20, 18) rotate(-15)">
          <rect x="-1" y="0" width="14" height="5" rx="1" fill="#FFB3CD" stroke="#C2185B" strokeWidth="0.5" />
          <path d="M0 1 L12 1 M0 3 L12 3 M0 2.5 L2 2.5 M12 2.5 L10 2.5" stroke="#C2185B" strokeWidth="0.4" opacity="0.5" />
        </g>
      )}

      {/* Eye whites */}
      <circle cx="25" cy="24" r="7" fill="#FDF5E6" />
      <circle cx="39" cy="24" r="7" fill="#FDF5E6" />
      {/* Pupils — blink + cursor-follow */}
      {eyesClosed ? (
        <>
          <path d="M20 24 Q25 27 30 24" stroke="#000080" strokeWidth="1.6" strokeLinecap="round" fill="none" />
          <path d="M34 24 Q39 27 44 24" stroke="#000080" strokeWidth="1.6" strokeLinecap="round" fill="none" />
        </>
      ) : (
        <g ref={pupilRef} className={animate ? "animate-blink" : ""} style={{ transformOrigin: "center" }}>
          <circle cx="26" cy="25" r="3.2" fill="#000080" />
          <circle cx="40" cy="25" r="3.2" fill="#000080" />
          <circle cx="27" cy="24" r="1" fill="#fff" />
          <circle cx="41" cy="24" r="1" fill="#fff" />
        </g>
      )}

      {/* Beak */}
      <path d="M30 30 L34 30 L32 35 Z" fill="#FF9933" />
      {/* Feet */}
      <path d="M26 58 L24 62 M28 58 L28 62 M30 58 L32 62" stroke="#FF9933" strokeWidth="1.6" strokeLinecap="round" />
      <path d="M38 58 L36 62 M40 58 L40 62 M42 58 L44 62" stroke="#FF9933" strokeWidth="1.6" strokeLinecap="round" />

      {/* Crown */}
      {crown && (
        <g>
          <path
            d="M22 8 L26 2 L32 6 L38 2 L42 8 L40 12 L24 12 Z"
            fill="#FFD54F"
            stroke="#E68A2E"
            strokeWidth="0.8"
          />
          <circle cx="26" cy="5" r="1.2" fill="#FF5C8A" />
          <circle cx="32" cy="4" r="1.2" fill="#4FC3F7" />
          <circle cx="38" cy="5" r="1.2" fill="#138808" />
        </g>
      )}

      {/* Confetti bits for celebrate */}
      {pose === "celebrate" && (
        <g>
          <circle cx="8" cy="20" r="1.5" fill="#FF5C8A" />
          <circle cx="56" cy="16" r="1.5" fill="#4FD1A8" />
          <circle cx="10" cy="36" r="1.5" fill="#4FC3F7" />
          <circle cx="54" cy="38" r="1.5" fill="#FFD54F" />
        </g>
      )}
    </svg>
  );
}

export default StoryOwl;