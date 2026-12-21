"use client";

import { useState, type ReactNode } from "react";
import Link from "next/link";
import Image from "next/image";
import { Bookmark, BookCheck, BookOpen, Hourglass, LogOut, Trophy, type LucideIcon } from "lucide-react";
import type { Story } from "@/types";
import type { AchievementId } from "@/stores/uiStore";
import { StoryCard } from "@/components/stories/StoryCard";
import { ALL_ACHIEVEMENTS, AchievementBadge } from "@/components/ui/Badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { cn } from "@/lib/utils";

export type ProfileUser = {
  displayName: string | null;
  email: string | null;
  photoURL: string | null;
};

export type ProfileStats = {
  finished: number;
  pagesRead: number;
  inProgress: number;
  achievements: number;
};

/** A story the reader has started. `story` is null until (or unless) it loads. */
export type ContinueItem = {
  id: string;
  href: string;
  title: string;
  page: number;
  total: number;
  story: Story | null;
};

export type BookmarkItem = { id: string; href: string; title: string; pages: number[] };

const LIBRARY = "/empires/";
const HERO_ART = "/images/empires/maratha-empire.jpg";

/**
 * "Your reading": everything on the signed-in profile, from plain props so it
 * renders the same whether the data comes from the stores or from fixtures.
 */
export function ProfileView({
  user,
  readingSince,
  stats,
  continueItems,
  continueLoading = false,
  bookmarks,
  unlocked,
  largerText,
  onLargerTextChange,
  onSignOut,
  consent,
}: {
  user: ProfileUser;
  readingSince?: string | null;
  stats: ProfileStats;
  continueItems: ContinueItem[];
  continueLoading?: boolean;
  bookmarks: BookmarkItem[];
  unlocked: AchievementId[];
  largerText: boolean;
  onLargerTextChange: (value: boolean) => void;
  onSignOut: () => void;
  consent: ReactNode;
}) {
  const name = user.displayName?.trim() || "Reader";

  return (
    <main className="pb-16 md:pb-24">
      {/* Player card: runs under the translucent navbar like the other stages. */}
      <section className="on-dark film-grain -mt-16 overflow-hidden bg-indigo-night text-on-dark">
        <div className="absolute inset-0" aria-hidden>
          <Image
            src={HERO_ART}
            alt=""
            fill
            priority
            sizes="100vw"
            className="object-cover object-[center_40%] opacity-55 motion-safe:animate-[ken-burns_30s_ease-out_forwards]"
          />
          <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(6,6,8,0.94)_0%,rgba(6,6,8,0.8)_45%,rgba(6,6,8,0.4)_100%)] max-md:bg-[linear-gradient(180deg,rgba(6,6,8,0.75),rgba(6,6,8,0.9))]" />
          <div className="absolute inset-x-0 bottom-0 h-1/2 bg-[linear-gradient(180deg,transparent,#0C0B0E)]" />
          <div className="absolute -bottom-[40%] -left-[10%] size-[55%] rounded-full bg-turmeric opacity-[0.12] blur-[120px]" />
        </div>
        <div className="page-shell relative z-10 px-4 pb-12 pt-28 sm:px-6 md:pb-16 md:pt-32">
          <div className="flex flex-col gap-5 motion-safe:animate-[title-rise_700ms_var(--ease-page)_both] sm:flex-row sm:items-end sm:gap-8">
            <Avatar user={user} />
            <div className="min-w-0">
              <p className="hud-label text-turmeric">Your reading</p>
              <h1 className="text-display-2 mt-3 break-words text-on-dark">{name}</h1>
              <div className="mt-3 flex flex-wrap gap-x-6 gap-y-1 text-[0.95rem] text-on-dark-soft sm:text-[1.0625rem]">
                {user.email ? <p className="break-all">{user.email}</p> : null}
                {readingSince ? <p>Reading since {readingSince}</p> : null}
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="page-shell px-4 sm:px-6">
        <section aria-labelledby="stats-title" className="pt-2 md:pt-4">
          <h2 id="stats-title" className="sr-only">
            Your reading in numbers
          </h2>
          <dl className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
            <Stat icon={BookCheck} value={stats.finished} label={stats.finished === 1 ? "Story finished" : "Stories finished"} />
            <Stat icon={BookOpen} value={stats.pagesRead} label={stats.pagesRead === 1 ? "Page read" : "Pages read"} />
            <Stat icon={Hourglass} value={stats.inProgress} label={stats.inProgress === 1 ? "Story in progress" : "Stories in progress"} />
            <Stat
              icon={Trophy}
              value={stats.achievements}
              suffix={`of ${ALL_ACHIEVEMENTS.length}`}
              label={stats.achievements === 1 ? "Achievement earned" : "Achievements earned"}
            />
          </dl>
        </section>

        <section aria-labelledby="continue-title" className="pt-14 md:pt-20">
          <h2 id="continue-title" className="text-display-3 text-ink">
            Continue reading
          </h2>
          <div className="mt-6">
            {continueItems.length === 0 ? (
              <EmptyShelf />
            ) : continueLoading && continueItems.every((item) => !item.story) ? (
              <LeafLoader label="Finding your stories" className="rounded-[var(--radius-card)] border border-white/10 bg-paper" />
            ) : (
              <ContinueShelf items={continueItems} />
            )}
          </div>
        </section>

        {bookmarks.length > 0 ? (
          <section aria-labelledby="bookmarks-title" className="pt-14 md:pt-20">
            <h2 id="bookmarks-title" className="text-display-3 text-ink">
              Bookmarks
            </h2>
            <ul className="mt-6 grid gap-3 md:grid-cols-2 2xl:grid-cols-3 4xl:grid-cols-4">
              {bookmarks.map((b) => (
                <li key={b.id}>
                  <Link
                    href={b.href}
                    className="group flex min-h-16 items-center gap-4 rounded-[var(--radius-card)] border border-white/10 bg-paper px-4 py-3.5 transition-[box-shadow,border-color] hover:border-white/25 hover:shadow-lift focus-visible:outline-turmeric"
                  >
                    <span className="grid size-10 shrink-0 place-items-center rounded-full bg-madder-soft text-madder">
                      <Bookmark className="size-[1.1rem]" aria-hidden />
                    </span>
                    <span className="min-w-0">
                      <span className="block truncate font-display text-[1.15rem] font-semibold leading-tight text-ink decoration-turmeric decoration-2 underline-offset-4 group-hover:underline">
                        {b.title}
                      </span>
                      <span className="mt-0.5 block text-[0.9375rem] text-ink-soft">
                        {b.pages.length === 1 ? `Page ${b.pages[0]}` : `Pages ${b.pages.join(", ")}`}
                      </span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ) : null}

        <div className="grid gap-x-10 gap-y-14 pt-14 md:pt-20 xl:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)]">
          <section aria-labelledby="achievements-title">
            <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
              <h2 id="achievements-title" className="text-display-3 text-ink">
                Achievements
              </h2>
              <p className="text-[0.95rem] text-ink-soft">
                {unlocked.length} of {ALL_ACHIEVEMENTS.length} earned
              </p>
            </div>
            <ul className="mt-6 grid grid-cols-2 gap-x-4 gap-y-8 rounded-[var(--radius-card)] border border-white/10 bg-[radial-gradient(120%_100%_at_50%_0%,#24232B,#1A191F_60%)] px-4 py-8 min-[420px]:grid-cols-3 sm:grid-cols-5 sm:px-6">
              {ALL_ACHIEVEMENTS.map((id) => (
                <li key={id}>
                  <AchievementBadge achievement={id} locked={!unlocked.includes(id)} />
                </li>
              ))}
            </ul>
            {unlocked.length === 0 ? (
              <p className="mt-4 max-w-[60ch] text-[0.95rem] leading-relaxed text-ink-soft">
                Open your first story to earn the first one. Finishing stories, asking questions and saving bookmarks
                earn the rest.
              </p>
            ) : null}
          </section>

          <section aria-labelledby="settings-title">
            <h2 id="settings-title" className="text-display-3 text-ink">
              Settings
            </h2>
            <div className="mt-6 divide-y divide-white/10 rounded-[var(--radius-card)] border border-white/10 bg-paper">
              <LargerTextSwitch checked={largerText} onChange={onLargerTextChange} />
              <div className="px-5 py-5 sm:px-6">
                <h3 className="font-sans text-[1.0625rem] font-semibold leading-normal tracking-normal text-ink">Age and consent</h3>
                <div className="mt-3">{consent}</div>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-4 px-5 py-5 sm:px-6">
                <p className="text-[0.95rem] text-ink-soft">Your progress stays saved on this device.</p>
                <Button
                  variant="outline"
                  onClick={onSignOut}
                  className="text-madder-ink hover:border-madder/50 hover:bg-madder-soft focus-visible:outline-turmeric"
                >
                  <LogOut aria-hidden />
                  Sign out
                </Button>
              </div>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}

function Avatar({ user }: { user: ProfileUser }) {
  const [failed, setFailed] = useState(false);
  const initial = (user.displayName?.trim()[0] || user.email?.trim()[0] || "R").toUpperCase();
  if (user.photoURL && !failed) {
    return (
      // eslint-disable-next-line @next/next/no-img-element -- remote avatar URL; no optimisation needed at 96px
      <img
        src={user.photoURL}
        alt=""
        referrerPolicy="no-referrer"
        onError={() => setFailed(true)}
        className="size-20 shrink-0 rounded-full bg-indigo-raised object-cover shadow-select sm:size-28"
      />
    );
  }
  return (
    <span
      className="grid size-20 shrink-0 place-items-center rounded-full bg-turmeric font-title text-[2.5rem] text-on-gold shadow-select sm:size-28 sm:text-[3.25rem]"
      aria-hidden
    >
      {initial}
    </span>
  );
}

function Stat({ value, label, suffix, icon: Icon }: { value: number; label: string; suffix?: string; icon: LucideIcon }) {
  return (
    <div className="relative flex flex-col-reverse justify-end overflow-hidden rounded-[var(--radius-card)] border border-white/10 bg-[linear-gradient(160deg,#24232B,#16151A)] px-5 py-5 sm:px-6 sm:py-6">
      <Icon className="absolute right-4 top-4 size-5 text-turmeric/80 sm:size-6" aria-hidden />
      <dt className="mt-1.5 pr-6 text-[0.95rem] leading-snug text-ink-soft">{label}</dt>
      <dd className="font-title text-[2.5rem] leading-none text-ink tabular-nums sm:text-[3.25rem] 2xl:text-[3.75rem]">
        {value.toLocaleString()}
        {suffix ? <span className="ml-2 font-sans text-[1.0625rem] font-medium tracking-normal text-ink-soft">{suffix}</span> : null}
      </dd>
    </div>
  );
}

function ContinueShelf({ items }: { items: ContinueItem[] }) {
  const withStory = items.filter((item) => item.story);
  const without = items.filter((item) => !item.story);
  return (
    <div className="space-y-4">
      {withStory.length > 0 ? (
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3 3xl:grid-cols-4">
          {withStory.map((item) => (
            <StoryCard key={item.id} story={item.story!} href={item.href} status="reading" page={item.page} total={item.total} sizes="(min-width: 1800px) 25vw, (min-width: 1280px) 33vw, (min-width: 640px) 50vw, 100vw" />
          ))}
        </div>
      ) : null}
      {without.length > 0 ? (
        <ul className="grid gap-3 md:grid-cols-2 2xl:grid-cols-3 4xl:grid-cols-4">
          {without.map((item) => (
            <li
              key={item.id}
              className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 rounded-[var(--radius-card)] border border-white/10 bg-paper px-5 py-4 sm:px-6"
            >
              <div className="min-w-0">
                <p className="font-display text-[1.2rem] font-semibold leading-tight text-ink">{item.title}</p>
                {item.total > 0 ? (
                  <p className="mt-0.5 text-[0.9375rem] text-ink-soft">
                    Page {item.page} of {item.total}
                  </p>
                ) : null}
              </div>
              <Link href={item.href} className={buttonVariants({ variant: "outline" })}>
                Continue from page {item.page}
              </Link>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

function EmptyShelf() {
  return (
    <div className="flex flex-col items-start gap-5 rounded-[var(--radius-card)] border border-white/10 bg-paper px-6 py-8 sm:flex-row sm:items-center sm:justify-between sm:px-8">
      <div className="flex items-start gap-4">
        <span className="grid size-12 shrink-0 place-items-center rounded-full bg-turmeric-soft text-turmeric">
          <BookOpen className="size-5" aria-hidden />
        </span>
        <div>
          <p className="font-display text-[1.3rem] font-semibold leading-tight text-ink">No stories started yet</p>
          <p className="mt-1 max-w-[52ch] text-[0.95rem] leading-relaxed text-ink-soft">
            Pick an empire in the library and start a story. Your place is saved here as you read.
          </p>
        </div>
      </div>
      <Link href={LIBRARY} className={cn(buttonVariants({ variant: "primary" }), "shrink-0")}>
        Browse the library
      </Link>
    </div>
  );
}

function LargerTextSwitch({ checked, onChange }: { checked: boolean; onChange: (value: boolean) => void }) {
  return (
    <div className="flex items-center justify-between gap-6 px-5 py-5 sm:px-6">
      <div>
        <h3 id="larger-text-label" className="font-sans text-[1.0625rem] font-semibold leading-normal tracking-normal text-ink">
          Larger text
        </h3>
        <p id="larger-text-hint" className="mt-0.5 text-[0.95rem] leading-snug text-ink-soft">
          Makes text across the site a little bigger on this device.
        </p>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        aria-labelledby="larger-text-label"
        aria-describedby="larger-text-hint"
        onClick={() => onChange(!checked)}
        className="grid h-11 w-16 shrink-0 place-items-center rounded-full focus-visible:outline-turmeric"
      >
        <span
          className={cn(
            "relative block h-7 w-12 rounded-full transition-colors",
            checked ? "bg-turmeric" : "bg-white/10 ring-1 ring-inset ring-white/35",
          )}
        >
          <span
            className={cn(
              "absolute top-1 left-1 size-5 rounded-full shadow-sm transition-transform",
              checked ? "translate-x-5 bg-on-gold" : "bg-ink-soft",
            )}
          />
        </span>
      </button>
    </div>
  );
}
