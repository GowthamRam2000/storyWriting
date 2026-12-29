"use client";

import { useLanguageStore } from "@/stores/languageStore";
import { cn } from "@/lib/utils";

/** The other language, named in itself, so whoever needs it can read it. */
export function LanguageButton({ className }: { className?: string }) {
  const tamil = useLanguageStore((s) => s.language === "ta");
  const choose = useLanguageStore((s) => s.choose);
  return (
    <button
      type="button"
      lang={tamil ? "en" : "ta"}
      aria-label={tamil ? "Read in English" : "தமிழில் படிக்க"}
      onClick={() => void choose(tamil ? "en" : "ta")}
      className={cn(
        "inline-flex h-11 shrink-0 items-center rounded-full px-3 text-[1.0625rem] font-semibold leading-none text-on-dark-soft transition-colors hover:bg-tint/10 hover:text-on-dark",
        className,
      )}
    >
      {tamil ? "English" : "தமிழ்"}
    </button>
  );
}
