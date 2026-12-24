"use client";

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import Link from "next/link";
import { Bookmark, BookCheck, BookOpen, ChevronRight, Hourglass, LogOut, Trophy, type LucideIcon } from "lucide-react";
import type { Story } from "@/types";
import type { AchievementId } from "@/stores/uiStore";
import { StoryCard } from "@/components/stories/StoryCard";
import { ALL_ACHIEVEMENTS, AchievementBadge } from "@/components/ui/Badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { LeafLoader } from "@/components/ui/LeafLoader";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { CardAlbum } from "@/components/profile/CardAlbum";
import { World3D } from "@/components/world/World3D";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { usePhone } from "@/hooks/usePhone";
import { empires } from "@/lib/empires";
import { ThemeButton } from "@/components/layout/ThemeButton";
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
const shortEmpire = (name: string) => name.replace(/ (Empire|Dynasty|Kingdom|Sultanate)$/, "");

/**
 * "Your reading": everything on the signed-in profile, from plain props so it
 * renders the same whether the data comes from the stores or from fixtures.
 */
export function ProfileView({
  user,
  readingSince,
  lamps,
  stats,
  continueItems,
  continueLoading = false,
  bookmarks,
  unlocked,
  largerText,
  onLargerTextChange,
  onSignOut,
  account,
}: {
  /** Null when signed out: the shelf is kept on the device, so it still works. */
  user: ProfileUser | null;
  readingSince?: string | null;
  /** Finished stories per empire id. */
  lamps: Record<string, number>;
  stats: ProfileStats;
  continueItems: ContinueItem[];
  continueLoading?: boolean;
  bookmarks: BookmarkItem[];
  unlocked: AchievementId[];
  largerText: boolean;
  onLargerTextChange: (value: boolean) => void;
  onSignOut: () => void;
  account: ReactNode;
}) {
  const name = user?.displayName?.trim() || (user ? "Reader" : "Your reading");
  const wide = useMediaQuery("(min-width: 48rem)");
  const phone = usePhone();
  const markers = useRef(new Map<string, HTMLElement>());
  const lit = useMemo(() => empires.filter((e) => lamps[e.id]), [lamps]);
  const fires = useMemo(
    () => empires.map((e) => ({ id: e.id, color: "#FFB627", power: lamps[e.id] ? Math.min(1, 0.75 + lamps[e.id] * 0.08) : 0 })),
    [lamps],
  );

  // The whole land shows, clear of the header above and of the words where they sit below it.
  const stage = useRef<HTMLElement>(null);
  const words = useRef<HTMLDivElement>(null);
  const [band, setBand] = useState<{ top: number; bottom: number } | null>(null);
  useEffect(() => {
    const el = stage.current;
    const text = words.current;
    if (!el || !text) return;
    const measure = () => {
      const top = parseFloat(getComputedStyle(el).marginTop) < 0 ? 64 : 8;
      setBand({ top, bottom: wide ? el.clientHeight - 16 : Math.round(text.getBoundingClientRect().top - el.getBoundingClientRect().top) });
    };
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    ro.observe(text);
    return () => ro.disconnect();
  }, [wide]);

  return (
    <main className="pb-16 md:pb-24">
      {/* The same night map as the home page, lit only where this reader has finished a story. */}
      <section ref={stage} className="on-dark relative -mt-16 phone:mt-0 h-[min(46rem,92svh)] overflow-hidden bg-indigo-night text-on-dark max-md:h-[36rem] phone:h-[26rem]">
        <World3D
          fires={fires}
          mood="#2A3278"
          markers={markers}
          band={band}
          shift={wide ? { x: 0.2, y: -0.02 } : { x: 0, y: -0.18 }}
          className="absolute inset-0"
        />
        <div className="light:hidden absolute inset-0 bg-[linear-gradient(90deg,rgb(var(--shade)/0.85)_0%,rgb(var(--shade)/0.35)_40%,transparent_62%)] max-md:bg-[linear-gradient(180deg,rgb(var(--shade)/0.6)_0%,transparent_30%,transparent_55%,var(--color-limewash)_100%)]" aria-hidden />
        <div className="light:hidden absolute inset-x-0 bottom-0 h-40 bg-[linear-gradient(180deg,transparent,var(--color-limewash))]" aria-hidden />
        <div className="pointer-events-none absolute inset-0 hidden light:md:block bg-[linear-gradient(90deg,rgb(199_233_243/0.94)_0%,rgb(199_233_243/0.86)_24%,transparent_48%)]" aria-hidden />
        <ul className="absolute inset-0 overflow-hidden" aria-label="Empires where you have finished a story">
          {lit.map((e) => (
            <li
              key={e.id}
              ref={(el) => {
                if (el) markers.current.set(e.id, el);
                else markers.current.delete(e.id);
              }}
              className="invisible absolute left-0 top-0 z-10 size-0 hover:z-20 focus-within:z-20"
            >
              <Link
                href={`/empires/${e.id}/`}
                aria-label={`${e.name}, ${lamps[e.id]} finished`}
                className="group absolute flex h-11 -translate-x-[1.375rem] -translate-y-1/2 items-center rounded-full"
              >
                <span className="flex h-9 items-center gap-1.5 rounded-full border border-turmeric/60 bg-indigo-night light:border-gold-ink/60 light:bg-paper px-2 text-gold-ink transition-colors group-hover:bg-turmeric group-hover:text-on-gold group-focus-visible:bg-turmeric group-focus-visible:text-on-gold">
                  <EmpireEmblem id={e.id} className="size-5" />
                  <span className="hidden whitespace-nowrap text-[0.95rem] font-semibold group-hover:inline group-focus-visible:inline">{shortEmpire(e.name)}</span>
                  <span className="text-[0.95rem] font-semibold tabular-nums">{lamps[e.id]}</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
        <div className="page-shell pointer-events-none relative z-10 flex h-full flex-col justify-end px-4 pb-14 sm:px-6 md:justify-center md:pb-0">
          <div ref={words} className="max-w-[34rem] 3xl:max-w-[44rem] light:max-md:-mx-4 light:max-md:-mb-14 light:max-md:max-w-none light:max-md:border-t light:max-md:border-line light:max-md:bg-limewash light:max-md:px-4 light:max-md:pb-8 light:max-md:pt-5 light:sm:max-md:-mx-6 light:sm:max-md:px-6">
            {user ? <Avatar user={user} /> : null}
            <h1 className="text-display-1 mt-5 break-words text-on-dark">{name}</h1>
            <p className="mt-3 max-w-[30ch] font-display text-[1.25rem] leading-snug text-on-dark/90 sm:text-[1.5rem]">
              {lit.length
                ? `Your lamps burn in ${lit.length} of ${empires.length} empires.`
                : "Finish a story and its lamp lights up here."}
            </p>
            <div className="mt-4 flex flex-wrap gap-x-6 gap-y-1 text-[0.95rem] text-on-dark-soft sm:text-[1.0625rem]">
              {user?.email ? <p className="break-all">{user.email}</p> : null}
              {readingSince ? <p>Reading since {readingSince}</p> : null}
            </div>
          </div>
        </div>
      </section>

      <div className="page-shell px-4 phone:flex phone:flex-col sm:px-6">
        <section aria-labelledby="stats-title" className="phone:pt-10 pt-2 md:pt-4 light:md:pt-10">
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

        {phone ? (
          <div className="-order-1">
            <CardAlbum lamps={lamps} />
          </div>
        ) : null}

        <section aria-labelledby="continue-title" className="phone:-order-2 phone:pt-2 pt-14 md:pt-20">
          <h2 id="continue-title" className="text-display-3 text-ink">
            Continue reading
          </h2>
          <div className="mt-6">
            {continueItems.length === 0 ? (
              <EmptyShelf />
            ) : continueLoading && continueItems.every((item) => !item.story) ? (
              <LeafLoader label="Finding your stories" className="rounded-[var(--radius-card)] border border-tint/10 bg-paper" />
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
                    className="group flex min-h-16 items-center gap-4 rounded-[var(--radius-card)] border border-tint/10 bg-paper px-4 py-3.5 transition-[box-shadow,border-color] hover:border-tint/25 hover:shadow-lift focus-visible:outline-gold-ink"
                  >
                    <span className="grid size-10 shrink-0 place-items-center rounded-full bg-madder-soft text-madder">
                      <Bookmark className="size-[1.1rem]" aria-hidden />
                    </span>
                    <span className="min-w-0">
                      <span className="block truncate font-display text-[1.15rem] font-semibold leading-tight text-ink decoration-turmeric decoration-2 underline-offset-4 group-hover:underline">
                        {b.title}
                      </span>
                      <span className="mt-0.5 block text-[0.9375rem] text-ink-soft">
                        {b.pages.length === 1 ? `Part ${b.pages[0]}` : `Parts ${b.pages.join(", ")}`}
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
            <ul className="mt-6 grid grid-cols-2 gap-x-4 gap-y-8 rounded-[var(--radius-card)] border border-tint/10 bg-[radial-gradient(120%_100%_at_50%_0%,var(--color-indigo-raised),var(--color-indigo)_60%)] px-4 py-8 min-[420px]:grid-cols-3 sm:grid-cols-5 sm:px-6">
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
            <div className="mt-6 divide-y divide-tint/10 rounded-[var(--radius-card)] border border-tint/10 bg-paper">
              <div className="hidden items-center justify-between gap-4 px-5 py-3 phone:flex">
                <p className="text-[1.0625rem] font-semibold text-ink">Light theme</p>
                <ThemeButton />
              </div>
              <LargerTextSwitch checked={largerText} onChange={onLargerTextChange} />
              <div id="account" className="scroll-mt-24 px-5 py-5 sm:px-6">
                <h3 className="font-sans text-[1.0625rem] font-semibold leading-normal tracking-normal text-ink">Account</h3>
                <div className="mt-3">
                  {account ?? (
                    <p className="max-w-[60ch] text-[0.95rem] leading-relaxed text-ink-soft">
                      You&apos;re reading without an account, and you don&apos;t need one. Adults can{" "}
                      <Link
                        href="/auth/login/?redirect=%2Fprofile%2F"
                        className="font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink"
                      >
                        sign in
                      </Link>{" "}
                      to ask the owl questions.
                    </p>
                  )}
                </div>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-4 px-5 py-5 sm:px-6">
                <p className="text-[0.95rem] text-ink-soft">Your bookmarks and the pages you&apos;ve read are saved on this device only.</p>
                {user ? (
                  <Button
                    variant="outline"
                    onClick={onSignOut}
                    className="text-madder-ink hover:border-madder/50 hover:bg-madder-soft focus-visible:outline-gold-ink"
                  >
                    <LogOut aria-hidden />
                    Sign out
                  </Button>
                ) : null}
              </div>
            </div>
          </section>
        </div>

        {/* The footer's links, for phones, which have no footer. */}
        <nav aria-label="About this site" className="hidden pt-12 phone:block">
          <h2 className="text-display-3 text-ink">About this site</h2>
          <ul className="mt-4 divide-y divide-tint/10 rounded-[var(--radius-card)] border border-tint/10 bg-paper">
            {[
              { href: "/about/", label: "How the stories are made" },
              { href: "/disclaimer/", label: "Disclaimer" },
              { href: "/terms/", label: "Terms" },
              { href: "/privacy/", label: "Privacy" },
            ].map(({ href, label }) => (
              <li key={href}>
                <Link href={href} className="flex min-h-14 items-center justify-between px-5 text-[1.0625rem] font-semibold text-ink">
                  {label}
                  <ChevronRight className="size-5 text-ink-soft" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
        </nav>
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
    <div className="relative flex flex-col-reverse justify-end overflow-hidden rounded-[var(--radius-card)] border border-tint/10 light:border-line light:bg-paper light:bg-none bg-[linear-gradient(160deg,var(--color-indigo-raised),var(--color-limewash-deep))] px-5 py-5 sm:px-6 sm:py-6">
      <Icon className="absolute right-4 top-4 size-5 text-gold-ink/80 sm:size-6" aria-hidden />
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
              className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 rounded-[var(--radius-card)] border border-tint/10 bg-paper px-5 py-4 sm:px-6"
            >
              <div className="min-w-0">
                <p className="font-display text-[1.2rem] font-semibold leading-tight text-ink">{item.title}</p>
                {item.total > 0 ? (
                  <p className="mt-0.5 text-[0.9375rem] text-ink-soft">
                    Part {item.page} of {item.total}
                  </p>
                ) : null}
              </div>
              <Link href={item.href} className={buttonVariants({ variant: "outline" })}>
                Continue from part {item.page}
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
    <div className="flex flex-col items-start gap-5 rounded-[var(--radius-card)] border border-tint/10 bg-paper px-6 py-8 sm:flex-row sm:items-center sm:justify-between sm:px-8">
      <div className="flex items-start gap-4">
        <span className="grid size-12 shrink-0 place-items-center rounded-full bg-turmeric-soft text-gold-ink">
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
        className="grid h-11 w-16 shrink-0 place-items-center rounded-full focus-visible:outline-gold-ink"
      >
        <span
          className={cn(
            "relative block h-7 w-12 rounded-full transition-colors",
            checked ? "bg-turmeric" : "bg-tint/10 ring-1 ring-inset ring-tint/35",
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
