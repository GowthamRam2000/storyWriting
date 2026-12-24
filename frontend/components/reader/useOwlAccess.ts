"use client";

import { useEffect, useState } from "react";
import { accountStep, getUserConsentProfile, type AccountStep } from "@/lib/user-consent";
import { useAuthStore } from "@/stores/authStore";
import type { UserConsentProfile } from "@/types/user-consent";

export type OwlAccess = AccountStep | "signed-out" | "checking";

type Checked = { uid: string; profile: UserConsentProfile | null; failed: boolean };

/** Whether this reader may ask questions. Looked up when the panel opens. */
export function useOwlAccess(open: boolean): OwlAccess {
  const user = useAuthStore((s) => s.user);
  const initialized = useAuthStore((s) => s.initialized);
  const [checked, setChecked] = useState<Checked | null>(null);
  const uid = user?.uid;

  useEffect(() => {
    if (!open || !uid || !initialized) return;
    let cancelled = false;
    getUserConsentProfile(uid)
      .then((profile) => !cancelled && setChecked({ uid, profile, failed: false }))
      .catch((err) => {
        console.error("Failed to check account for questions:", err);
        if (!cancelled) setChecked({ uid, profile: null, failed: true });
      });
    return () => {
      cancelled = true;
    };
  }, [open, uid, initialized]);

  if (!initialized) return "checking";
  if (!user) return "signed-out";
  if (checked?.uid !== user.uid) return "checking";
  // The server makes the real decision, so a failed lookup lets the question
  // through to it instead of telling the reader something that may be untrue.
  if (checked.failed) return "ready";
  return accountStep(checked.profile, Boolean(user.emailVerified));
}
