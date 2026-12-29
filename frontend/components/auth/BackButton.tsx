"use client";

import { useRouter } from "next/navigation";
import { ChevronLeft } from "lucide-react";
import { useSay } from "@/stores/languageStore";

/** Phones have no top bar here, so the painting carries the way out. */
export function BackButton() {
  const say = useSay();
  const router = useRouter();
  return (
    <button
      type="button"
      aria-label={say("Back")}
      onClick={() => (window.history.length > 1 ? router.back() : router.push("/"))}
      className="absolute left-3 top-3 z-20 hidden size-11 place-items-center rounded-full bg-indigo-night/85 text-on-dark shadow-lift transition-[scale] active:scale-95 phone:grid light:bg-paper"
    >
      <ChevronLeft className="size-6" aria-hidden />
    </button>
  );
}
