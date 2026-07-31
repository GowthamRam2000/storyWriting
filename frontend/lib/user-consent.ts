import { doc, getDoc, setDoc } from "firebase/firestore";
import { getFirebaseDb } from "@/lib/firebase";
import type { AgeBand, UserConsentProfile } from "@/types/user-consent";

export const CONSENT_VERSION = "2026-07";
export const FICTION_NOTICE_VERSION = "2026-07";

export const AGE_BAND_LABELS: Record<AgeBand, string> = {
  under_13: "Under 13",
  "13_17": "13–17",
  "18_plus": "18 or older",
};

export function isMinorAgeBand(ageBand: AgeBand): boolean {
  return ageBand === "under_13" || ageBand === "13_17";
}

export function maskEmail(email: string): string {
  const at = email.indexOf("@");
  if (at <= 0) return email;
  return `${email[0]}***${email.slice(at)}`;
}

export interface SaveUserConsentInput {
  uid: string;
  displayName: string;
  email: string;
  ageBand: AgeBand;
  parentName?: string;
  parentEmail?: string;
}

export async function saveUserConsentProfile(
  input: SaveUserConsentInput,
): Promise<void> {
  const now = new Date().toISOString();
  const isMinor = isMinorAgeBand(input.ageBand);

  const data: UserConsentProfile = {
    displayName: input.displayName,
    email: input.email,
    ageBand: input.ageBand,
    isMinor,
    consentVersion: CONSENT_VERSION,
    updatedAt: now,
  };

  if (isMinor) {
    data.parentName = input.parentName;
    data.parentEmail = input.parentEmail;
    data.parentConsentAt = now;
  } else {
    data.adultAffirmedAt = now;
  }

  const db = getFirebaseDb();
  await setDoc(doc(db, "users", input.uid), data, { merge: true });
}

export async function getUserConsentProfile(
  uid: string,
): Promise<UserConsentProfile | null> {
  const db = getFirebaseDb();
  const snap = await getDoc(doc(db, "users", uid));
  if (!snap.exists()) return null;
  return snap.data() as UserConsentProfile;
}

export async function hasAcknowledgedCurrentFictionNotice(uid: string): Promise<boolean> {
  const profile = await getUserConsentProfile(uid);
  return profile?.fictionNoticeVersion === FICTION_NOTICE_VERSION;
}

export async function acknowledgeCurrentFictionNotice(uid: string): Promise<void> {
  const now = new Date().toISOString();
  const db = getFirebaseDb();
  await setDoc(
    doc(db, "users", uid),
    {
      fictionNoticeVersion: FICTION_NOTICE_VERSION,
      fictionNoticeAcknowledgedAt: now,
      updatedAt: now,
    },
    { merge: true },
  );
}
