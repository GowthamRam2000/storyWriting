"use client";

import { useId } from "react";
import { Search, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/**
 * Labelled search field shared by the library and empire pages. The clear
 * button only appears once there is something to clear.
 */
export function LibrarySearch({
  value,
  onChange,
  label,
  placeholder,
  className,
}: {
  value: string;
  onChange: (value: string) => void;
  label: string;
  placeholder: string;
  className?: string;
}) {
  const say = useSay();
  const id = useId();
  return (
    <div className={cn("relative", className)}>
      <label htmlFor={id} className="sr-only">
        {label}
      </label>
      <Search
        className="pointer-events-none absolute left-4 top-1/2 z-10 size-5 -translate-y-1/2 text-ink-soft"
        aria-hidden
      />
      <input
        id={id}
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="h-12 w-full rounded-full border border-tint/50 bg-paper/70 pl-12 pr-14 text-[1.0625rem] text-ink backdrop-blur-sm placeholder:text-ink-soft transition-[border-color,box-shadow] hover:border-tint/75 focus:border-turmeric focus:shadow-[0_0_0_3px_rgba(255,182,39,0.25)] focus:outline-none [&::-webkit-search-cancel-button]:appearance-none"
      />
      {value ? (
        <button
          type="button"
          onClick={() => onChange("")}
          aria-label={say("Clear search")}
          className="absolute right-0.5 top-1/2 flex size-11 -translate-y-1/2 items-center justify-center rounded-full text-ink-soft transition-colors hover:bg-tint/10 hover:text-ink"
        >
          <X className="size-4.5" aria-hidden />
        </button>
      ) : null}
    </div>
  );
}
