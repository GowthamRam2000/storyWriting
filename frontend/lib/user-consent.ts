import { doc, getDoc, setDoc } from "firebase/firestore";
import { getFirebaseDb } from "@/lib/firebase";
import type { UserConsentProfile } from "@/types/user-consent";

/**
 * Version of the Terms and Privacy Policy a reader agreed to. The server refuses
 * owl questions on anything older (`reader_qa_min_consent_version`).
 */
export const CONSENT_VERSION = "2026-12-24";
export const FICTION_NOTICE_VERSION = "2026-12-24";

/** What stands between a signed-in reader and asking the owl a question. */
export type AccountStep = "minor" | "consent" | "email" | "ready";

export function accountStep(profile: UserConsentProfile | null, emailVerified: boolean): AccountStep {
  // Set on accounts made before December 2026, when under-18s could sign up.
  if (profile?.ageBand && profile.ageBand !== "18_plus") return "minor";
  if (profile?.ageBand !== "18_plus" || (profile.consentVersion ?? "") < CONSENT_VERSION) return "consent";
  return emailVerified ? "ready" : "email";
}

export async function saveAdultConsent(input: { uid: string; displayName: string; email: string }): Promise<void> {
  const now = new Date().toISOString();
  const data: UserConsentProfile = {
    displayName: input.displayName,
    email: input.email,
    ageBand: "18_plus",
    isMinor: false,
    adultAffirmedAt: now,
    consentVersion: CONSENT_VERSION,
    updatedAt: now,
  };
  await setDoc(doc(getFirebaseDb(), "users", input.uid), data, { merge: true });
}

export async function getUserConsentProfile(uid: string): Promise<UserConsentProfile | null> {
  const snap = await getDoc(doc(getFirebaseDb(), "users", uid));
  if (!snap.exists()) return null;
  return snap.data() as UserConsentProfile;
}
