export type AgeBand = "under_13" | "13_17" | "18_plus";

export interface UserConsentProfile {
  displayName?: string;
  email?: string;
  ageBand?: AgeBand;
  isMinor?: boolean;
  parentName?: string;
  parentEmail?: string;
  parentConsentAt?: string;
  adultAffirmedAt?: string;
  consentVersion?: string;
  fictionNoticeVersion?: string;
  fictionNoticeAcknowledgedAt?: string;
  updatedAt?: string;
}
