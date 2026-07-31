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
          style: {
            background: "#fff",
            color: "#171717",
            border: "1px solid #e7e5e4",
            borderRadius: "1rem",
            boxShadow: "0 4px 16px rgba(15,23,42,0.10), 0 12px 32px rgba(15,23,42,0.08)",
          },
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
