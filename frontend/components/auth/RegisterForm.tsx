"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  createUserWithEmailAndPassword,
  deleteUser,
  getAdditionalUserInfo,
  GoogleAuthProvider,
  sendEmailVerification,
  signInWithPopup,
  updateProfile,
  type User,
} from "firebase/auth";
import { Loader2 } from "lucide-react";
import { getFirebaseAuth } from "@/lib/firebase";
import { safeRedirect } from "@/lib/redirect";
import { saveAdultConsent } from "@/lib/user-consent";
import { Button } from "@/components/ui/button";
import { AgeStep } from "@/components/auth/AgeStep";
import { ConfirmEmail } from "@/components/auth/ConfirmEmail";
import {
  CheckboxField,
  FormAlert,
  GoogleButton,
  OrDivider,
  PasswordField,
  TextField,
  authErrorMessage,
} from "@/components/auth/fields";
import { useSay } from "@/stores/languageStore";

/** Field ids double as the key that places a validation message under its field. */
type FieldId = "terms" | "password";
type FormError = { message: string; field: FieldId | null };

const ALERT_ID = "register-error";

const linkClass = "font-semibold text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink";

export default function RegisterForm() {
  const say = useSay();
  const [step, setStep] = useState<"age" | "details" | "confirm">("age");
  // Each step is shorter or longer than the last, so it starts from its own top.
  useEffect(() => window.scrollTo({ top: 0, behavior: "instant" }), [step]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [agreed, setAgreed] = useState(false);
  const [error, setErrorState] = useState<FormError>({ message: "", field: null });
  const [loading, setLoading] = useState(false);
  const redirect = safeRedirect(useSearchParams().get("redirect"));

  const setError = useCallback((message: string, field: FieldId | null = null) => {
    setErrorState({ message, field });
    if (field) requestAnimationFrame(() => document.getElementById(field)?.focus());
  }, []);

  const fieldError = (field: FieldId) => (error.field === field ? error.message : undefined);
  const finish = () => {
    window.location.href = redirect;
  };

  /** Never leaves a new account behind without the record of what was agreed to. */
  const recordConsent = async (user: User, displayName: string, isNew: boolean) => {
    try {
      await saveAdultConsent({ uid: user.uid, displayName, email: user.email ?? email });
    } catch (err) {
      console.error("Failed to save consent record:", err);
      if (isNew) await deleteUser(user);
      throw new Error(say("We couldn't finish setting up your account. Check your connection and try again."));
    }
  };

  const agreedToTerms = () => {
    if (agreed) return true;
    setError(say("Read and agree to the Terms and Privacy Policy to continue."), "terms");
    return false;
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (password.length < 8) {
      setError(say("Password must be at least 8 characters."), "password");
      return;
    }
    if (!agreedToTerms()) return;

    setLoading(true);
    try {
      const { user } = await createUserWithEmailAndPassword(getFirebaseAuth(), email, password);
      await recordConsent(user, name.trim() || say("Reader"), true);
      if (name.trim()) await updateProfile(user, { displayName: name.trim() });
      localStorage.setItem("id_token", await user.getIdToken());
      // The next step can send it again, so a failure here isn't the end.
      await sendEmailVerification(user).catch((err) => console.error("Failed to send confirmation email:", err));
      setStep("confirm");
    } catch (err: unknown) {
      setError(authErrorMessage(err, say("We couldn't create your account.")));
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    setError("");
    if (!agreedToTerms()) return;

    setLoading(true);
    try {
      const cred = await signInWithPopup(getFirebaseAuth(), new GoogleAuthProvider());
      const isNew = getAdditionalUserInfo(cred)?.isNewUser ?? false;
      await recordConsent(cred.user, cred.user.displayName || say("Reader"), isNew);
      localStorage.setItem("id_token", await cred.user.getIdToken());
      finish();
    } catch (err: unknown) {
      setError(authErrorMessage(err, say("Google sign-up failed.")));
    } finally {
      setLoading(false);
    }
  };

  if (step === "age") {
    return (
      <AgeStep
        onAdult={() => setStep("details")}
        readHref={redirect.startsWith("/empires/") ? redirect : undefined}
      />
    );
  }

  if (step === "confirm") {
    return (
      <div className="space-y-4">
        <h2 className="font-display text-[1.5rem] font-semibold leading-tight text-ink">{say("Confirm your email")}</h2>
        <ConfirmEmail email={email} onConfirmed={finish} />
        <Link href={redirect} className={`inline-flex min-h-11 items-center ${linkClass}`}>
          {say("Do this later and read")}
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Messages tied to a field show under that field; anything else shows here. */}
      <FormAlert id={ALERT_ID} message={error.field ? "" : error.message} />

      <form onSubmit={handleRegister} className="space-y-5">
        <TextField
          id="name"
          label={say("Name (optional)")}
          hint={say("Shown only to you.")}
          value={name}
          onChange={(e) => setName(e.target.value)}
          maxLength={80}
          autoComplete="nickname"
        />

        <TextField
          id="register-email"
          label={say("Email address")}
          type="email"
          inputMode="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
        />

        <PasswordField
          id="password"
          label={say("Password")}
          hint={say("At least 8 characters.")}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          autoComplete="new-password"
          error={fieldError("password")}
        />

        <CheckboxField id="terms" checked={agreed} onChange={setAgreed} error={fieldError("terms")}>
          {say("I am 18 or older, I agree to the")}{" "}
          <Link href="/terms/" target="_blank" className={linkClass}>
            {say("Terms")}
          </Link>
          {say(", and I consent to my data being used as the")}{" "}
          <Link href="/privacy/" target="_blank" className={linkClass}>
            {say("Privacy Policy")}
          </Link>{" "}{say("describes, including storage in the United States.")}
        </CheckboxField>

        <p className="text-[0.95rem] leading-relaxed text-ink-soft">
          {say("We keep your name, email, this agreement and your questions to the owl. Questions are answered by Sarvam AI. You can delete all of it from your profile at any time.")}
        </p>

        <Button type="submit" size="lg" disabled={loading} className="w-full text-[1.0625rem]">
          {loading ? <Loader2 className="size-5 animate-spin" aria-hidden /> : null}
          {loading ? say("Creating your account…") : say("Create account")}
        </Button>
      </form>

      <OrDivider />

      <div>
        <GoogleButton onClick={handleGoogleSignIn} disabled={loading}>
          {say("Sign up with Google")}
        </GoogleButton>
        <p className="mt-2.5 text-[0.95rem] text-ink-soft">{say("Tick the agreement above first.")}</p>
      </div>
    </div>
  );
}
