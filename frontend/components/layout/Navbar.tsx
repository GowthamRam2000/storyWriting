"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { getFirebaseAuth } from "@/lib/firebase";
import { signOut } from "firebase/auth";
import { LogOut, User, Menu, X, Award } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { AchievementBadge } from "@/components/ui/Badge";
import { BrandMark } from "@/components/brand/BrandMark";
import { buttonVariants } from "@/components/ui/button";
import { LanguageButton } from "@/components/layout/LanguageButton";
import { ThemeButton } from "@/components/layout/ThemeButton";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

const NAV_LINKS = [
  { href: "/empires/", label: "Library", match: (p: string) => p.startsWith("/empires") },
  { href: "/profile/", label: "Your reading", match: (p: string) => p.startsWith("/profile") },
  { href: "/about/", label: "About", match: (p: string) => p.startsWith("/about") },
];

export default function Navbar() {
  const say = useSay();
  const { user, initialized, logout } = useAuthStore();
  const achievements = useUiStore((s) => s.achievements);
  const pathname = usePathname() || "/";
  const [menuOpen, setMenuOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [showAchievements, setShowAchievements] = useState(false);
  const profileRef = useRef<HTMLDivElement>(null);
  const [lastPath, setLastPath] = useState(pathname);

  // Close menus on navigation (reset during render, not in an effect) and on
  // outside click / Escape.
  if (pathname !== lastPath) {
    setLastPath(pathname);
    setMenuOpen(false);
    setProfileOpen(false);
    setShowAchievements(false);
  }

  useEffect(() => {
    if (!profileOpen) return;
    const onDown = (e: MouseEvent) => {
      if (profileRef.current && !profileRef.current.contains(e.target as Node)) setProfileOpen(false);
    };
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setProfileOpen(false);
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [profileOpen]);

  const handleLogout = async () => {
    try {
      const auth = getFirebaseAuth();
      await signOut(auth);
      logout();
      localStorage.removeItem("id_token");
      window.location.href = "/";
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <header
      className={cn(
        "phone:hidden on-dark sticky top-0 z-50 w-full text-on-dark light:border-b light:border-line light:bg-paper light:bg-none light:backdrop-blur-none",
        // Over the map the bar disappears; everywhere else it is glass.
        pathname === "/" && !menuOpen ? "bg-gradient-to-b from-indigo-night/80 to-transparent" : "border-b border-tint/[0.06] bg-indigo-night/70 backdrop-blur-xl",
      )}
    >
      <nav className="page-shell flex h-16 items-center justify-between gap-4 px-4 sm:px-6" aria-label={say("Main")}>
        <Link href="/" className="group flex items-center gap-2.5 rounded-lg sm:gap-3" aria-label={say("Tales of Indian Empires, home")}>
          <BrandMark className="size-9 shrink-0 transition-transform duration-300 ease-bounce group-hover:-rotate-6 group-hover:scale-110" />
          <span className="whitespace-nowrap font-display text-[1.15rem] font-bold leading-none sm:text-[1.35rem] md:max-lg:text-[1.1rem] md:max-xl:in-[:lang(ta)]:hidden tracking-[-0.01em]">
            {say("Tales of Indian Empires")}
          </span>
        </Link>

        <div className="hidden items-center gap-1 md:flex">
          {NAV_LINKS.map((link) => {
            const active = link.match(pathname);
            return (
              <Link
                key={link.href}
                href={link.href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "group relative whitespace-nowrap rounded-lg px-3.5 py-2.5 text-[0.95rem] max-lg:px-2 font-semibold transition-colors",
                  active ? "text-on-dark" : "text-on-dark-soft hover:text-on-dark",
                )}
              >
                {say(link.label)}
                <span
                  className={cn(
                    "absolute inset-x-3.5 max-lg:inset-x-2 -bottom-[11px] h-[3px] rounded-full bg-turmeric transition-transform duration-300 ease-page",
                    !active && "scale-x-0 group-hover:scale-x-100",
                  )}
                />
              </Link>
            );
          })}

          {achievements.length > 0 && (
            <button
              onClick={() => setShowAchievements((v) => !v)}
              className="ml-2 flex h-11 items-center gap-1.5 rounded-full border border-tint/20 px-3 text-sm font-semibold text-on-dark transition hover:bg-tint/10"
              aria-label={say("Achievements: {0} unlocked", achievements.length)}
              aria-expanded={showAchievements}
            >
              <Award className="size-4 text-gold-ink" />
              {achievements.length}
            </button>
          )}

          <LanguageButton />
          <ThemeButton />

          <div className="ml-3 flex items-center">
            {initialized && user ? (
              <div className="relative" ref={profileRef}>
                <button
                  onClick={() => setProfileOpen((v) => !v)}
                  className="flex items-center rounded-full p-0.5 transition hover:bg-tint/10"
                  aria-label={say("Open profile menu")}
                  aria-expanded={profileOpen}
                  aria-haspopup="menu"
                >
                  <ProfileAvatar displayName={user.displayName} email={user.email} photoURL={user.photoURL} />
                </button>

                <AnimatePresence>
                  {profileOpen && (
                    <motion.div
                      role="menu"
                      initial={{ opacity: 0, y: -6 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -6 }}
                      transition={{ duration: 0.14 }}
                      className="absolute right-0 top-full mt-3 w-64 overflow-hidden rounded-[var(--radius-card)] border border-tint/15 bg-paper/95 py-1.5 text-ink shadow-float backdrop-blur-xl"
                    >
                      <div className="border-b border-tint/10 px-4 pb-3 pt-2">
                        <p className="truncate font-semibold">{user.displayName || say("Reader")}</p>
                        <p className="truncate text-[0.9375rem] text-ink-soft">{user.email}</p>
                      </div>
                      <Link
                        role="menuitem"
                        href="/profile/#account"
                        className="flex min-h-11 items-center gap-2.5 px-4 py-2.5 text-[0.95rem] hover:bg-tint/[0.06] focus-visible:bg-tint/[0.06]"
                      >
                        <User className="size-4 text-ink-soft" />
                        {say("Your account")}
                      </Link>
                      <button
                        role="menuitem"
                        onClick={() => {
                          setProfileOpen(false);
                          handleLogout();
                        }}
                        className="flex min-h-11 w-full items-center gap-2.5 px-4 py-2.5 text-left text-[0.95rem] text-madder-ink hover:bg-madder-soft focus-visible:bg-madder-soft"
                      >
                        <LogOut className="size-4" />
                        {say("Sign out")}
                      </button>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            ) : (
              <Link href="/auth/login/" className={buttonVariants({ variant: "outline-dark", size: "sm" })}>
                {say("Sign in")}
              </Link>
            )}
          </div>
        </div>

        <LanguageButton className="ml-auto md:hidden" />
        <ThemeButton className="md:hidden" />
        <button
          onClick={() => setMenuOpen((v) => !v)}
          className="-mr-2 grid size-11 place-items-center rounded-lg transition hover:bg-tint/10 md:hidden"
          aria-label={menuOpen ? say("Close menu") : say("Open menu")}
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X className="size-6" /> : <Menu className="size-6" />}
        </button>
      </nav>

      <AnimatePresence>
        {menuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-t border-tint/10 bg-indigo-night md:hidden"
          >
            <div className="space-y-1 px-4 pb-5 pt-3">
              {NAV_LINKS.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  aria-current={link.match(pathname) ? "page" : undefined}
                  className="block rounded-xl px-3 py-3 text-lg font-semibold text-on-dark hover:bg-tint/10 aria-[current=page]:bg-tint/10"
                >
                  {say(link.label)}
                </Link>
              ))}
              {initialized && user ? (
                <>
                  <button
                    onClick={() => {
                      setMenuOpen(false);
                      handleLogout();
                    }}
                    className="block w-full rounded-xl px-3 py-3 text-left text-lg font-semibold text-madder-ink hover:bg-madder-soft"
                  >
                    {say("Sign out")}
                  </button>
                </>
              ) : (
                <Link
                  href="/auth/login/"
                  className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "mt-3 w-full")}
                >
                  {say("Sign in")}
                </Link>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {showAchievements && achievements.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            className="absolute right-4 top-full mt-2 w-[min(24rem,calc(100vw-2rem))] rounded-[var(--radius-card)] border border-tint/15 bg-paper/95 p-5 text-ink shadow-float backdrop-blur-xl md:right-24"
          >
            <h3 className="mb-4 font-display text-[1.2rem] font-semibold leading-tight">{say("Your achievements")}</h3>
            <div className="grid grid-cols-3 gap-x-3 gap-y-5 pb-5">
              {achievements.map((a) => (
                <AchievementBadge key={a.id} achievement={a.id} size="sm" />
              ))}
            </div>
            <button
              onClick={() => setShowAchievements(false)}
              className={cn(buttonVariants({ variant: "outline", size: "sm" }), "w-full")}
            >
              {say("Close")}
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}

function ProfileAvatar({
  displayName,
  email,
  photoURL,
}: {
  displayName: string | null;
  email: string | null;
  photoURL: string | null;
}) {
  const [imageFailed, setImageFailed] = useState(false);
  const fallbackInitial = (displayName?.trim()[0] || email?.trim()[0] || "U").toUpperCase();

  if (photoURL && !imageFailed) {
    return (
      // eslint-disable-next-line @next/next/no-img-element -- remote avatar URL; no optimisation needed at 36px
      <img
        src={photoURL}
        alt=""
        referrerPolicy="no-referrer"
        onError={() => setImageFailed(true)}
        className="size-9 rounded-full border-2 border-turmeric/70 bg-indigo-raised object-cover"
      />
    );
  }

  return (
    <span className="flex size-9 items-center justify-center rounded-full bg-turmeric text-sm font-bold text-on-gold">
      {fallbackInitial}
    </span>
  );
}
