"use client";

interface TypingDotsProps {
  className?: string;
  color?: string;
}

export function TypingDots({ className = "", color = "currentColor" }: TypingDotsProps) {
  return (
    <span
      className={`inline-flex items-center gap-1 ${className}`}
      aria-label="Assistant is typing"
      role="status"
    >
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="inline-block h-1.5 w-1.5 rounded-full"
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