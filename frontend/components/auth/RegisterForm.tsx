"use client";

import { useState, useCallback } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  createUserWithEmailAndPassword,
  updateProfile,
  signInWithPopup,
  GoogleAuthProvider,
  type User,
} from "firebase/auth";
import { getFirebaseAuth } from "@/lib/firebase";
import { saveUserConsentProfile, isMinorAgeBand } from "@/lib/user-consent";
import type { AgeBand } from "@/types/user-consent";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  CheckboxField,
  FormAlert,
  GoogleButton,
  OrDivider,
  PasswordField,
  SelectField,
  TextField,
  authErrorMessage,
} from "@/components/auth/fields";

const AGE_BAND_OPTIONS: { value: AgeBand; label: string }[] = [
  { value: "under_13", label: "Under 13" },
  { value: "13_17", label: "13–17" },
  { value: "18_plus", label: "18 or older" },
];

/** Field ids double as the key that places a validation message under its field. */
type FieldId = "age-band" | "terms" | "parent-name" | "parent-email" | "parent-consent" | "adult-affirm" | "password";
type FormError = { message: string; field: FieldId | null };

const ALERT_ID = "register-error";

const linkClass = "font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink";

export default function RegisterForm() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ageBand, setAgeBand] = useState<AgeBand | "">("");
  const [parentName, setParentName] = useState("");
  const [parentEmail, setParentEmail] = useState("");
  const [parentConsent, setParentConsent] = useState(false);
  const [adultAffirmed, setAdultAffirmed] = useState(false);
  const [agreed, setAgreed] = useState(false);
  const [error, setErrorState] = useState<FormError>({ message: "", field: null });
  const [loading, setLoading] = useState(false);
  const searchParams = useSearchParams();
  const redirect = searchParams.get("redirect") || "/";

  const isMinor = ageBand !== "" && isMinorAgeBand(ageBand);

  const setError = useCallback((message: string, field: FieldId | null = null) => {
    setErrorState({ message, field });
    if (field) requestAnimationFrame(() => document.getElementById(field)?.focus());
  }, []);

  const fieldError = (field: FieldId) => (error.field === field ? error.message : undefined);

  const onSuccess = useCallback(() => {
    window.location.href = redirect;
  }, [redirect]);

  const validateConsentFields = useCallback((): FormError | null => {
    if (!ageBand) {
      return { message: "Please select your age.", field: "age-band" };
    }
    if (!agreed) {
      return { message: "You must agree to the Terms and Privacy Policy to continue.", field: "terms" };
    }
    if (isMinorAgeBand(ageBand)) {
      if (!parentName.trim()) {
        return { message: "Parent or guardian full name is required.", field: "parent-name" };
      }
      if (!parentEmail.trim()) {
        return { message: "Parent or guardian email is required.", field: "parent-email" };
      }
      if (!parentConsent) {
        return { message: "Parent or guardian consent affirmation is required.", field: "parent-consent" };
      }
    } else if (!adultAffirmed) {
      return { message: "Please confirm you are 18 or older.", field: "adult-affirm" };
    }
    return null;
  }, [ageBand, agreed, parentName, parentEmail, parentConsent, adultAffirmed]);

  const persistConsent = useCallback(
    async (user: User, displayName: string, userEmail: string) => {
      if (!ageBand) return;
      try {
        await saveUserConsentProfile({
          uid: user.uid,
          displayName,
          email: userEmail,
          ageBand,
          parentName: isMinorAgeBand(ageBand) ? parentName.trim() : undefined,
          parentEmail: isMinorAgeBand(ageBand) ? parentEmail.trim() : undefined,
        });
      } catch (err) {
        console.error("Failed to save consent profile:", err);
      }
    },
    [ageBand, parentName, parentEmail],
  );

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    const consentError = validateConsentFields();
    if (consentError) {
      setError(consentError.message, consentError.field);
      return;
    }

    if (password.length < 8) {
      setError("Password must be at least 8 characters.", "password");
      return;
    }

    setLoading(true);
    try {
      const auth = getFirebaseAuth();
      const cred = await createUserWithEmailAndPassword(auth, email, password);
      await updateProfile(cred.user, { displayName: name });
      const token = await cred.user.getIdToken();
      localStorage.setItem("id_token", token);
      await persistConsent(cred.user, name, email);
      onSuccess();
    } catch (err: unknown) {
      setError(authErrorMessage(err, "Registration failed."));
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    const consentError = validateConsentFields();
    if (consentError) {
      setError(consentError.message, consentError.field);
      return;
    }

    setLoading(true);
    setError("");
    try {
      const auth = getFirebaseAuth();
      const provider = new GoogleAuthProvider();
      const cred = await signInWithPopup(auth, provider);
      const token = await cred.user.getIdToken();
      localStorage.setItem("id_token", token);
      await persistConsent(
        cred.user,
        cred.user.displayName || name || "Reader",
        cred.user.email || email,
      );
      onSuccess();
    } catch (err: unknown) {
      setError(authErrorMessage(err, "Google sign-in failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Messages tied to a field show under that field; anything else shows here. */}
      <FormAlert id={ALERT_ID} message={error.field ? "" : error.message} />

      <form onSubmit={handleRegister} className="space-y-5">
        <TextField
          id="name"
          label="Full name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
          autoComplete="name"
        />

        <TextField
          id="register-email"
          label="Email address"
          type="email"
          inputMode="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
        />

        <PasswordField
          id="password"
          label="Password"
          hint="At least 8 characters."
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          autoComplete="new-password"
          error={fieldError("password")}
        />

        <SelectField
          id="age-band"
          label="Your age"
          value={ageBand}
          onChange={(e) => setAgeBand(e.target.value as AgeBand | "")}
          required
          error={fieldError("age-band")}
        >
          <option value="" disabled>
            Select your age
          </option>
          {AGE_BAND_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </SelectField>

        {isMinor && (
          <fieldset className="space-y-5 rounded-[var(--radius-card)] border border-turmeric/25 bg-turmeric-soft/30 p-4 sm:p-5">
            <legend className="sr-only">Parent or guardian details</legend>
            <div>
              <p aria-hidden className="font-display text-[1.2rem] font-semibold leading-tight text-ink">Parent or guardian details</p>
              <p className="mt-1 text-[0.95rem] leading-relaxed text-ink-soft">
                Readers under 18 need a parent or guardian to agree to this account.
              </p>
            </div>

            <TextField
              id="parent-name"
              label="Parent or guardian full name"
              value={parentName}
              onChange={(e) => setParentName(e.target.value)}
              required
              autoComplete="off"
              error={fieldError("parent-name")}
            />

            <TextField
              id="parent-email"
              label="Parent or guardian email"
              type="email"
              inputMode="email"
              value={parentEmail}
              onChange={(e) => setParentEmail(e.target.value)}
              required
              autoComplete="off"
              error={fieldError("parent-email")}
            />

            <CheckboxField
              id="parent-consent"
              checked={parentConsent}
              onChange={setParentConsent}
              error={fieldError("parent-consent")}
            >
              I am the parent or guardian of this child, or I have their parent or guardian&apos;s approval, and I
              consent to the processing of their personal data under the Digital Personal Data Protection Act, 2023.
            </CheckboxField>
          </fieldset>
        )}

        {ageBand === "18_plus" && (
          <CheckboxField
            id="adult-affirm"
            checked={adultAffirmed}
            onChange={setAdultAffirmed}
            error={fieldError("adult-affirm")}
          >
            I confirm that I am 18 years of age or older and have the legal capacity to use this platform.
          </CheckboxField>
        )}

        <CheckboxField id="terms" checked={agreed} onChange={setAgreed} error={fieldError("terms")}>
          I agree to the{" "}
          <Link href="/terms/" className={linkClass}>
            Terms and Conditions
          </Link>{" "}
          and{" "}
          <Link href="/privacy/" className={linkClass}>
            Privacy Policy
          </Link>
          .
        </CheckboxField>

        <Button type="submit" size="lg" disabled={loading} className="w-full text-[1.0625rem]">
          {loading ? <Loader2 className="size-5 animate-spin" aria-hidden /> : null}
          {loading ? "Creating your account…" : "Create account"}
        </Button>
      </form>

      <OrDivider />

      <div>
        <GoogleButton onClick={handleGoogleSignIn} disabled={loading}>
          Sign up with Google
        </GoogleButton>
        <p className="mt-2.5 text-[0.95rem] text-ink-soft">Choose your age and agree to the terms above first.</p>
      </div>
    </div>
  );
}
