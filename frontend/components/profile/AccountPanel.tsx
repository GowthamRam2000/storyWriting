"use client";

import { useState } from "react";
import Link from "next/link";
import { Loader2 } from "lucide-react";
import { AgeStep } from "@/components/auth/AgeStep";
import { ConfirmEmail } from "@/components/auth/ConfirmEmail";
import { CheckboxField, FormAlert } from "@/components/auth/fields";
import { Button } from "@/components/ui/button";
import { accountStep } from "@/lib/user-consent";
import type { UserConsentProfile } from "@/types/user-consent";
import { useSay } from "@/stores/languageStore";

const linkClass = "font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink";

function formatDate(iso?: string): string | null {
  if (!iso) return null;
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return null;
  return date.toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" });
}

/**
 * The account's standing: what was agreed to and when, or the one thing still
 * needed before the owl will answer. Deleting the account is always offered.
 */
export function AccountPanel({
  loading,
  failed,
  profile,
  email,
  emailVerified,
  onAgree,
  onDelete,
}: {
  loading: boolean;
  /** The record could not be read, which is not the same as there being none. */
  failed: boolean;
  profile: UserConsentProfile | null;
  email: string | null;
  emailVerified: boolean;
  onAgree: () => Promise<void>;
  onDelete: () => Promise<void>;
}) {
  const say = useSay();
  if (loading) {
    return (
      <div className="space-y-2.5" aria-busy="true" aria-label={say("Loading account details")}>
        <div className="h-4 w-48 rounded-full bg-tint/10" />
        <div className="h-4 w-64 max-w-full rounded-full bg-tint/10" />
      </div>
    );
  }

  const step = accountStep(profile, emailVerified);
  const agreedOn = formatDate(profile?.adultAffirmedAt);

  return (
    <div className="max-w-xl space-y-6 text-[0.95rem] leading-relaxed text-ink-soft">
      {failed ? (
        <p role="alert">{say("We couldn't load your account details. Check your connection and reload the page.")}</p>
      ) : step === "consent" ? (
        <AgreeForm onAgree={onAgree} />
      ) : step === "minor" ? (
        <p>
          {say("Accounts are now for readers aged 18 and over, so this one can't ask the owl questions. Every story is still open to you without it. Please delete the account below. If the age on it is wrong, use the email address at the foot of this page.")}
        </p>
      ) : (
        <>
          <p>
            {say("You confirmed you are 18 or older and agreed to the")}{" "}
            <Link href="/terms/" className={linkClass}>
              {say("Terms")}
            </Link>{" "}{say("and")}{" "}
            <Link href="/privacy/" className={linkClass}>
              {say("Privacy Policy")}
            </Link>
            {agreedOn ? ` on ${agreedOn}` : ""}.
          </p>
          {step === "email" && email ? <ConfirmEmail email={email} /> : null}
        </>
      )}
      <DeleteAccount onDelete={onDelete} />
    </div>
  );
}

/** For accounts from before the December 2026 terms. */
function AgreeForm({ onAgree }: { onAgree: () => Promise<void> }) {
  const say = useSay();
  const [adult, setAdult] = useState(false);
  const [agreed, setAgreed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  if (!adult) {
    return (
      <div className="space-y-5">
        <p>{say("Our terms and privacy policy have changed. Answer this once to keep asking the owl questions.")}</p>
        <AgeStep onAdult={() => setAdult(true)} />
      </div>
    );
  }

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!agreed) {
      setError(say("Tick the box to agree."));
      return;
    }
    setSaving(true);
    setError("");
    try {
      await onAgree();
    } catch (err) {
      console.error("Failed to save consent record:", err);
      setError(say("We couldn't save that. Check your connection and try again."));
      setSaving(false);
    }
  };

  return (
    <form onSubmit={submit} className="space-y-5">
      <FormAlert id="agree-error" message={error} />
      <CheckboxField id="profile-terms" checked={agreed} onChange={setAgreed}>
        {say("I am 18 or older, I agree to the")}{" "}
        <Link href="/terms/" target="_blank" className={linkClass}>
          {say("Terms")}
        </Link>
        {say(", and I consent to my data being used as the")}{" "}
        <Link href="/privacy/" target="_blank" className={linkClass}>
          {say("Privacy Policy")}
        </Link>{" "}{say("describes. That includes storage in the United States and sending my questions to Sarvam AI.")}
      </CheckboxField>
      <Button type="submit" disabled={saving}>
        {saving ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null}
        {say("Agree")}
      </Button>
    </form>
  );
}

function DeleteAccount({ onDelete }: { onDelete: () => Promise<void> }) {
  const say = useSay();
  const [asking, setAsking] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");

  const remove = async () => {
    setDeleting(true);
    setError("");
    try {
      await onDelete();
    } catch (err) {
      console.error("Failed to delete account:", err);
      setError(say("The account wasn't fully deleted. Try again in a moment."));
      setDeleting(false);
    }
  };

  const danger = "text-madder-ink hover:border-madder/50 hover:bg-madder-soft focus-visible:outline-gold-ink";

  if (!asking) {
    return (
      <Button type="button" variant="outline" className={danger} onClick={() => setAsking(true)}>
        {say("Delete my account")}
      </Button>
    );
  }

  return (
    <div className="rounded-[var(--radius-control)] bg-tint/[0.06] p-4" role="group" aria-labelledby="delete-title">
      <p id="delete-title" className="font-semibold text-ink">
        {say("Delete your account for good?")}
      </p>
      <p className="mt-1">
        {say("This removes your sign-in, your agreement record and your questions to the owl. It can't be undone. The pages you've read stay on this device.")}
      </p>
      <FormAlert id="delete-error" message={error} />
      <div className="mt-4 flex flex-wrap gap-3">
        <Button type="button" variant="outline" className={danger} disabled={deleting} onClick={remove}>
          {deleting ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null}
          {say("Delete for good")}
        </Button>
        <Button type="button" variant="outline" autoFocus disabled={deleting} onClick={() => setAsking(false)}>
          {say("Keep my account")}
        </Button>
      </div>
    </div>
  );
}
