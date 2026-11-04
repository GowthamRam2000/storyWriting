"use client";

import { useEffect } from "react";
import { onIdTokenChanged } from "firebase/auth";
import { usePathname } from "next/navigation";
import { Toaster } from "react-hot-toast";
import { getFirebaseAuth } from "@/lib/firebase";
import { useAuthStore } from "@/stores/authStore";
import { useUiStore } from "@/stores/uiStore";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/providers/PageTransition";
import NavigationProgress from "@/components/ui/NavigationProgress";
import AchievementToaster from "@/components/ui/AchievementToaster";
import FirstLoginFictionNotice from "@/components/legal/FirstLoginFictionNotice";

export default function ClientProviders({
  children,
}: {
  children: React.ReactNode;
}) {
  const { setUser, setInitialized } = useAuthStore();
  const kidsMode = useUiStore((s) => s.kidsMode);
  const pathname = usePathname();
  const isReaderRoute = /^\/empires\/[^/]+\/story\/[^/]+\/?$/.test(pathname);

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

  useEffect(() => {
    if (typeof document === "undefined") return;
    document.body.classList.toggle("kids-mode", kidsMode);
  }, [kidsMode]);

  return (
    <>
      <NavigationProgress />
      <AchievementToaster />
      <FirstLoginFictionNotice />
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4500,
          // Paper toast in the design-system palette (DESIGN.md): ink text,
          // line border, the shadow-float used for anything lifted off the page.
          style: {
            background: "var(--color-paper)",
            color: "var(--color-ink)",
            border: "1px solid var(--color-line)",
            borderRadius: "var(--radius-card)",
            boxShadow: "var(--shadow-float)",
            fontSize: "0.95rem",
            padding: "12px 16px",
          },
          success: { iconTheme: { primary: "#0B7A6F", secondary: "#FFFFFF" } },
          error: { iconTheme: { primary: "#A8322A", secondary: "#FFFFFF" } },
        }}
      />
      {!isReaderRoute && <Navbar />}
      <div
        className={
          isReaderRoute
            ? "h-dvh min-h-0 flex-none overflow-hidden"
            : "flex-1"
        }
      >
        {isReaderRoute ? children : <PageTransition>{children}</PageTransition>}
      </div>
      {!isReaderRoute && <Footer />}
    </>
  );
}
