"use client";

interface TypingDotsProps {
  className?: string;
  color?: string;
  label?: string;
}

/** Three dots pulsing in turn; globals.css stills them under reduced motion. */
export function TypingDots({ className = "", color = "currentColor", label = "Writing an answer" }: TypingDotsProps) {
  return (
    <span
      className={`inline-flex items-center gap-1 ${className}`}
      aria-label={label}
      role="status"
    >
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="inline-block h-2 w-2 rounded-full"
          style={{
            backgroundColor: color,
            animation: `typing-dot 1.2s ease-in-out ${i * 0.18}s infinite`,
          }}
        />
      ))}
    </span>
  );
}

export default TypingDots;