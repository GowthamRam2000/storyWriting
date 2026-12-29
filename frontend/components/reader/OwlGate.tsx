"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { StoryOwl } from "@/components/icons/StoryOwl";
import { ConfirmEmail } from "@/components/auth/ConfirmEmail";
import { buttonVariants } from "@/components/ui/button";
import { TypingDots } from "@/components/reader/TypingDots";
import { CHROME } from "@/components/reader/readerTheme";
import type { OwlStrings } from "@/components/reader/owlStrings";
import type { OwlAccess } from "@/components/reader/useOwlAccess";
import { useAuthStore } from "@/stores/authStore";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/** Stands in for the conversation until the reader's account can ask questions. */
export function OwlGate({ access, page, strings }: { access: Exclude<OwlAccess, "ready">; page: number; strings: OwlStrings }) {
  const say = useSay();
  const email = useAuthStore((s) => s.user?.email) ?? "";
  const pathname = usePathname();
  // Back to this very page with the owl still listening.
  const redirect = encodeURIComponent(`${pathname}?page=${page}&ask=1`);

  if (access === "checking") {
    return (
      <div className="grid flex-1 place-items-center">
        <TypingDots label={say("Checking your account")} />
      </div>
    );
  }

  const copy = {
    "signed-out": [strings.gateSignedOutTitle, strings.gateSignedOutBody],
    consent: [strings.gateConsentTitle, strings.gateConsentBody],
    minor: [strings.gateMinorTitle, strings.gateMinorBody],
    email: [strings.gateEmailTitle, null],
  }[access];

  return (
    <div className="min-h-0 flex-1 overflow-y-auto px-5 py-7 scrollbar-thin">
      <span className={cn("grid size-20 place-items-center rounded-full", CHROME.owlDisc)} aria-hidden>
        <StoryOwl size={60} crown={false} pose="think" animate={false} />
      </span>
      <h3 className="mt-5 font-display text-[1.4rem] font-semibold leading-tight text-balance">{copy[0]}</h3>
      {copy[1] ? <p className="mt-2.5 text-[1.0625rem] leading-relaxed text-ink-soft">{copy[1]}</p> : null}
      {access === "email" ? (
        <div className="mt-2.5">
          <ConfirmEmail email={email} />
        </div>
      ) : null}
      {access === "signed-out" ? (
        <div className="mt-6 flex flex-wrap gap-3">
          <Link href={`/auth/login/?redirect=${redirect}`} className={buttonVariants({ variant: "primary" })}>
            {say("Sign in")}
          </Link>
          <Link href={`/auth/register/?redirect=${redirect}`} className={buttonVariants({ variant: "outline" })}>
            {say("Create an account")}
          </Link>
        </div>
      ) : null}
      {access === "consent" || access === "minor" ? (
        <Link href="/profile/#account" className={buttonVariants({ variant: "primary", className: "mt-6" })}>
          {say("Open your profile")}
        </Link>
      ) : null}
    </div>
  );
}
