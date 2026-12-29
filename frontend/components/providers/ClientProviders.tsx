"use client";

import { useEffect } from "react";
import { onIdTokenChanged } from "firebase/auth";
import { usePathname } from "next/navigation";
import { Toaster } from "react-hot-toast";
import { getFirebaseAuth } from "@/lib/firebase";
import { useAuthStore } from "@/stores/authStore";
import { followDevice } from "@/stores/themeStore";
import { followLanguage } from "@/stores/languageStore";
import { useUiStore } from "@/stores/uiStore";
import { isReaderPath } from "@/lib/utils";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { PhoneDock } from "@/components/layout/PhoneDock";
import PageTransition from "@/components/providers/PageTransition";
import TravelVeil from "@/components/fx/TravelVeil";
import GamepadKeys from "@/components/providers/GamepadKeys";
import NavigationProgress from "@/components/ui/NavigationProgress";
import AchievementToaster from "@/components/ui/AchievementToaster";
import FirstStoryFictionNotice from "@/components/legal/FirstStoryFictionNotice";

export default function ClientProviders({
  children,
}: {
  children: React.ReactNode;
}) {
  const { setUser, setInitialized } = useAuthStore();
  const kidsMode = useUiStore((s) => s.kidsMode);
  const pathname = usePathname();
  const isReaderRoute = isReaderPath(pathname);

  useEffect(() => {
    const auth = getFirebaseAuth();
    const unsub = onIdTokenChanged(auth, async (firebaseUser) => {
      if (firebaseUser) {
        try {
          const token = await firebaseUser.getIdToken();
          localStorage.setItem("id_token", token);
          setUser({
            uid: firebaseUser.uid,
            email: firebaseUser.email,
            displayName: firebaseUser.displayName,
            photoURL: firebaseUser.photoURL,
            emailVerified: firebaseUser.emailVerified,
          });
        } catch (error) {
          console.error("Failed to refresh Firebase token", error);
          localStorage.removeItem("id_token");
          setUser(null);
        }
      } else {
        localStorage.removeItem("id_token");
        setUser(null);
      }
      setInitialized();
    });
    return () => unsub();
  }, [setUser, setInitialized]);

  useEffect(() => followDevice(), []);
  useEffect(() => followLanguage(), []);

  useEffect(() => {
    if (typeof document === "undefined") return;
    document.body.classList.toggle("kids-mode", kidsMode);
  }, [kidsMode]);

  return (
    <>
      <NavigationProgress />
      <TravelVeil />
      <GamepadKeys />
      <AchievementToaster />
      {isReaderRoute ? <FirstStoryFictionNotice /> : null}
      <Toaster
        // While reading, toasts stay off the first lines and above the page controls.
        position={isReaderRoute ? "bottom-left" : "top-right"}
        containerStyle={isReaderRoute ? { bottom: 92 } : undefined}
        toastOptions={{
          duration: 4500,
          // One even raised surface (DESIGN.md) with a hairline edge.
          style: {
            background: "var(--color-paper)",
            color: "var(--color-ink)",
            border: "1px solid color-mix(in oklab, var(--color-tint) 15%, transparent)",
            borderRadius: "var(--radius-card)",
            boxShadow: "var(--shadow-float)",
            fontSize: "0.95rem",
            padding: "12px 16px",
          },
          success: { iconTheme: { primary: "var(--color-era-classical-ink)", secondary: "var(--color-paper)" } },
          error: { iconTheme: { primary: "var(--color-madder-ink)", secondary: "var(--color-paper)" } },
        }}
      />
      {!isReaderRoute && <Navbar />}
      <div
        className={
          isReaderRoute
            ? "reader-shell h-dvh min-h-0 flex-none overflow-hidden"
            : "flex-1"
        }
      >
        {isReaderRoute ? children : <PageTransition>{children}</PageTransition>}
      </div>
      {!isReaderRoute && <Footer />}
      {/* Reading and signing in have the whole screen; both have their own way back. */}
      {isReaderRoute || pathname?.startsWith("/auth/") ? null : <PhoneDock />}
    </>
  );
}
