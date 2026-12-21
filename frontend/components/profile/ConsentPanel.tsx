"use client";

import { useState } from "react";
import { CheckCircle2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { CheckboxField, FormAlert, SelectField, TextField } from "@/components/auth/fields";
import { AGE_BAND_LABELS, isMinorAgeBand, maskEmail } from "@/lib/user-consent";
import type { AgeBand, UserConsentProfile } from "@/types/user-consent";

export type ConsentSaveInput = { ageBand: AgeBand; parentName?: string; parentEmail?: string };

function formatDate(iso?: string): string | null {
  if (!iso) return null;
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return null;
  return date.toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" });
}

/**
 * Age and consent record. Shows what is on file, or, for accounts made before
 * consent was recorded, a one-time form to complete it.
 */
export function ConsentPanel({
  loading,
  profile,
  canSave,
  onSave,
}: {
  loading: boolean;
  profile: UserConsentProfile | null;
  /** False when the account has no email, which the consent record requires. */
  canSave: boolean;
  onSave: (input: ConsentSaveInput) => Promise<void>;
}) {
  const [ageBand, setAgeBand] = useState<AgeBand | "">("");
  const [parentName, setParentName] = useState("");
  const [parentEmail, setParentEmail] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  if (loading) {
    return (
      <div className="space-y-2.5" aria-busy="true" aria-label="Loading consent details">
        <div className="h-4 w-48 rounded-full bg-white/10" />
        <div className="h-4 w-64 max-w-full rounded-full bg-white/10" />
      </div>
    );
  }

  const hasConsent = Boolean(profile?.consentVersion && profile?.ageBand);
  const fictionDate = formatDate(profile?.fictionNoticeAcknowledgedAt);

  if (hasConsent && profile) {
    const recorded =
      formatDate(profile.parentConsentAt) || formatDate(profile.adultAffirmedAt) || formatDate(profile.updatedAt);
    const rows: { term: string; detail: React.ReactNode }[] = [
      { term: "Age", detail: profile.ageBand ? AGE_BAND_LABELS[profile.ageBand] : "Not recorded" },
    ];
    if (profile.isMinor) {
      rows.push({
        term: "Guardian consent",
        detail:
          profile.parentConsentAt && profile.parentEmail
            ? `On file (${maskEmail(profile.parentEmail)})`
            : "Not on file",
      });
    }
    rows.push({ term: "Consent version", detail: profile.consentVersion });
    if (recorded) rows.push({ term: "Recorded", detail: recorded });
    if (profile.fictionNoticeVersion) {
      rows.push({
        term: "Fiction notice",
        detail: (
          <span className="inline-flex items-center gap-1.5">
            <CheckCircle2 className="size-4 text-era-classical-ink" aria-hidden />
            Read{fictionDate ? ` on ${fictionDate}` : ""}
          </span>
        ),
      });
    }

    return (
      <dl className="grid gap-x-6 gap-y-3 text-[0.95rem] sm:grid-cols-[auto_1fr]">
        {rows.map((row) => (
          <div key={row.term} className="contents">
            <dt className="font-semibold text-ink">{row.term}</dt>
            <dd className="-mt-2 text-ink-soft sm:mt-0">{row.detail}</dd>
          </div>
        ))}
      </dl>
    );
  }

  const minor = ageBand !== "" && isMinorAgeBand(ageBand);

  const submit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!ageBand || !confirmed || !canSave) {
      setError("Select an age band and confirm the consent statement.");
      return;
    }
    if (isMinorAgeBand(ageBand) && (!parentName.trim() || !parentEmail.trim())) {
      setError("Parent or guardian name and email are required for readers under 18.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      await onSave({
        ageBand,
        parentName: isMinorAgeBand(ageBand) ? parentName.trim() : undefined,
        parentEmail: isMinorAgeBand(ageBand) ? parentEmail.trim() : undefined,
      });
    } catch (err) {
      console.error("Failed to save consent profile:", err);
      setError("We could not save your consent details. Please try again.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-4">
      {profile?.fictionNoticeVersion ? (
        <p className="flex items-center gap-2 text-[0.95rem] font-semibold text-ink">
          <CheckCircle2 className="size-4 text-era-classical-ink" aria-hidden />
          Fiction notice read
        </p>
      ) : null}
      <p className="max-w-[60ch] text-[0.95rem] leading-relaxed text-ink-soft">
        This account was made before we recorded age and consent. Fill this in once; you don&apos;t need to sign up
        again.
      </p>
      <form onSubmit={submit} className="max-w-xl space-y-5">
        <FormAlert id="consent-error" message={error} />
        <SelectField
          id="profile-age-band"
          label="Your age"
          value={ageBand}
          onChange={(e) => setAgeBand(e.target.value as AgeBand | "")}
          required
        >
          <option value="" disabled>
            Select your age
          </option>
          {(Object.keys(AGE_BAND_LABELS) as AgeBand[]).map((band) => (
            <option key={band} value={band}>
              {AGE_BAND_LABELS[band]}
            </option>
          ))}
        </SelectField>

        {minor ? (
          <div className="grid gap-5 sm:grid-cols-2">
            <TextField
              id="profile-parent-name"
              label="Parent or guardian name"
              value={parentName}
              onChange={(e) => setParentName(e.target.value)}
              required
              autoComplete="off"
            />
            <TextField
              id="profile-parent-email"
              label="Parent or guardian email"
              type="email"
              inputMode="email"
              value={parentEmail}
              onChange={(e) => setParentEmail(e.target.value)}
              required
              autoComplete="off"
            />
          </div>
        ) : null}

        <CheckboxField id="profile-consent" checked={confirmed} onChange={setConfirmed}>
          {minor
            ? "I confirm that a parent or guardian approves this account and agrees to the Terms and Privacy Policy."
            : "I confirm that I am 18 or older and agree to the Terms and Privacy Policy."}
        </CheckboxField>

        <Button type="submit" variant="outline" disabled={saving} className="focus-visible:outline-turmeric">
          {saving ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null}
          Save consent details
        </Button>
      </form>
    </div>
  );
}
