"use client";

import Link from "next/link";
import { useState } from "react";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import { getFirebaseAuth } from "@/lib/firebase";
import { signOut } from "firebase/auth";
import { LogOut, User, Menu, X, Crown } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { AchievementBadge } from "@/components/ui/Badge";

export default function Navbar() {
  const { user, initialized, logout } = useAuthStore();
  const achievements = useUiStore((s) => s.achievements);
  const [menuOpen, setMenuOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [showAchievements, setShowAchievements] = useState(false);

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

  const navLinks = [
    { href: "/", label: "Home" },
    { href: "/empires/", label: "Empires" },
    { href: "/about/", label: "About" },
  ];

  return (
    <header className="sticky top-0 z-50 w-full border-b-2 border-saffron/15 bg-cream/90 backdrop-blur-xl">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 sm:px-6 py-3">
        <Link href="/" className="flex items-center gap-2.5 group">
          <motion.div
            className="flex items-center justify-center w-10 h-10 rounded-2xl bg-gradient-to-br from-saffron to-[#E68A2E] text-white shadow-sticker"
            whileHover={{ rotate: [0, -10, 10, 0], scale: 1.12, y: -2 }}
            whileTap={{ scale: 0.9 }}
            transition={{ duration: 0.4 }}
          >
            <Crown size={18} />
          </motion.div>
          <span className="font-baloo text-lg sm:text-xl font-extrabold text-indiaNavy tracking-tight">
            Indian Empires
          </span>
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-6">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="relative text-sm font-bold text-ink-soft hover:text-saffron transition-colors group"
            >
              {link.label}
              <span className="absolute -bottom-1 left-0 h-0.5 w-0 bg-saffron transition-all duration-300 group-hover:w-full" />
            </Link>
          ))}

          {/* Achievements button */}
          {achievements.length > 0 && (
            <button
              onClick={() => setShowAchievements((v) => !v)}
              className="flex items-center gap-1.5 rounded-full bg-sunshine-soft border-2 border-sunshine/40 px-2.5 py-1.5 text-xs font-bold text-sunshine-ink shadow-sticker-sunshine hover:bg-sunshine/30 transition"
              aria-label={`Achievements: ${achievements.length} unlocked`}
              title="Your achievements"
            >
              <Crown size={13} />
              {achievements.length}
            </button>
          )}

          {initialized && user ? (
            <div className="relative">
              <button
                onClick={() => setProfileOpen(!profileOpen)}
                className="flex items-center gap-2 p-1 rounded-full hover:bg-saffron/10 transition"
                aria-label="Open profile menu"
                aria-expanded={profileOpen}
              >
                <ProfileAvatar
                  displayName={user.displayName}
                  email={user.email}
                  photoURL={user.photoURL}
                />
              </button>

              <AnimatePresence>
                {profileOpen && (
                  <motion.div
                    initial={{ opacity: 0, y: -8, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: -8, scale: 0.95 }}
                    transition={{ duration: 0.15 }}
                    className="absolute right-0 top-full mt-2 w-48 rounded-2xl border-2 border-saffron/15 bg-white shadow-sticker-lg py-1 overflow-hidden"
                  >
                    <div className="px-4 py-2 border-b border-stone-100">
                      <p className="text-sm font-bold text-ink truncate">
                        {user.displayName || "Reader"}
                      </p>
                      <p className="text-xs text-ink-soft truncate">{user.email}</p>
                    </div>
                    <Link
                      href="/profile/"
                      onClick={() => setProfileOpen(false)}
                      className="flex items-center gap-2 px-4 py-2.5 text-sm text-ink-soft hover:bg-saffron/10 transition"
                    >
                      <User size={15} />
                      Profile
                    </Link>
                    <button
                      onClick={() => {
                        setProfileOpen(false);
                        handleLogout();
                      }}
                      className="w-full flex items-center gap-2 px-4 py-2.5 text-sm text-candy-ink hover:bg-candy/10 transition"
                    >
                      <LogOut size={15} />
                      Sign out
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ) : (
            <Link
              href="/auth/login/"
              className="rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] px-4 py-2 text-sm font-bold text-white shadow-sticker hover:shadow-sticker-lg transition-shadow"
            >
              Sign in
            </Link>
          )}
        </div>

        {/* Mobile hamburger */}
        <button
          onClick={() => setMenuOpen(!menuOpen)}
          className="md:hidden p-2 rounded-xl hover:bg-saffron/10 transition"
          aria-label="Toggle menu"
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </nav>

      {/* Mobile menu */}
      <AnimatePresence>
        {menuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="md:hidden border-t-2 border-saffron/15 bg-cream/95 backdrop-blur-md overflow-hidden"
          >
            <div className="px-4 py-3 space-y-1">
              {navLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setMenuOpen(false)}
                  className="block px-3 py-2.5 rounded-xl text-sm font-bold text-ink-soft hover:bg-saffron/10 transition"
                >
                  {link.label}
                </Link>
              ))}

              {initialized && user ? (
                <>
                  <Link
                    href="/profile/"
                    onClick={() => setMenuOpen(false)}
                    className="block px-3 py-2.5 rounded-xl text-sm font-bold text-ink-soft hover:bg-saffron/10 transition"
                  >
                    Profile
                  </Link>
                  <button
                    onClick={() => {
                      setMenuOpen(false);
                      handleLogout();
                    }}
                    className="w-full text-left px-3 py-2.5 rounded-xl text-sm font-bold text-candy-ink hover:bg-candy/10 transition"
                  >
                    Sign out
                  </button>
                </>
              ) : (
                <Link
                  href="/auth/login/"
                  onClick={() => setMenuOpen(false)}
                  className="block px-3 py-2.5 rounded-xl text-sm font-bold bg-gradient-to-r from-saffron to-[#E68A2E] text-white text-center shadow-sticker"
                >
                  Sign in
                </Link>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Achievements dropdown */}
      <AnimatePresence>
        {showAchievements && achievements.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="absolute right-4 top-full mt-1 w-72 rounded-card border-2 border-sunshine/40 bg-white p-4 shadow-sticker-lg md:right-20"
          >
            <h3 className="font-baloo text-sm font-bold text-indiaNavy mb-3">Your achievements</h3>
            <div className="grid grid-cols-3 gap-4 pb-6">
              {achievements.map((a) => (
                <AchievementBadge key={a.id} achievement={a.id} size="sm" />
              ))}
            </div>
            <button
              onClick={() => setShowAchievements(false)}
              className="w-full rounded-xl bg-stone-100 py-2 text-xs font-bold text-ink-soft hover:bg-stone-200 transition"
            >
              Close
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
      <img
        src={photoURL}
        alt={displayName || email || "Profile"}
        referrerPolicy="no-referrer"
        onError={() => setImageFailed(true)}
        className="h-9 w-9 rounded-full object-cover border-2 border-saffron/40 shadow-sticker-sunshine bg-stone-50"
      />
    );
  }

  return (
    <span className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-saffron to-[#E68A2E] text-white font-bold text-xs shadow-sticker border-2 border-sunshine/40">
      {fallbackInitial}
    </span>
  );
}