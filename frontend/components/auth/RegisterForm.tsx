"use client";

import { useState, useCallback } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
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
import { Eye, EyeOff, Loader2 } from "lucide-react";

function errorMessage(error: unknown, fallback: string) {
  return error instanceof Error ? error.message : fallback;
}

const AGE_BAND_OPTIONS: { value: AgeBand; label: string }[] = [
  { value: "under_13", label: "Under 13" },
  { value: "13_17", label: "13–17" },
  { value: "18_plus", label: "18 or older" },
];

export default function RegisterForm() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [ageBand, setAgeBand] = useState<AgeBand | "">("");
  const [parentName, setParentName] = useState("");
  const [parentEmail, setParentEmail] = useState("");
  const [parentConsent, setParentConsent] = useState(false);
  const [adultAffirmed, setAdultAffirmed] = useState(false);
  const [agreed, setAgreed] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const searchParams = useSearchParams();
  const redirect = searchParams.get("redirect") || "/";

  const isMinor = ageBand !== "" && isMinorAgeBand(ageBand);

  const onSuccess = useCallback(() => {
    window.location.href = redirect;
  }, [redirect]);

  const validateConsentFields = useCallback((): string | null => {
    if (!ageBand) {
      return "Please select your age.";
    }
    if (!agreed) {
      return "You must agree to the Terms and Privacy Policy to continue.";
    }
    if (isMinorAgeBand(ageBand)) {
      if (!parentName.trim()) {
        return "Parent or guardian full name is required.";
      }
      if (!parentEmail.trim()) {
        return "Parent or guardian email is required.";
      }
      if (!parentConsent) {
        return "Parent or guardian consent affirmation is required.";
      }
    } else if (!adultAffirmed) {
      return "Please confirm you are 18 or older.";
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
      setError(consentError);
      return;
    }

    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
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
      setError(errorMessage(err, "Registration failed."));
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    const consentError = validateConsentFields();
    if (consentError) {
      setError(consentError);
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
      setError(errorMessage(err, "Google sign-in failed."));
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    "w-full rounded-xl border-2 border-stone-200 bg-cream px-4 py-3 text-sm text-ink placeholder:text-ink-soft/50 font-baloo focus:outline-none focus:ring-4 focus:ring-candy/30 focus:border-candy transition";

  return (
    <div className="space-y-5">
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="rounded-xl bg-candy/10 border-2 border-candy/30 px-4 py-3 text-sm text-candy-ink font-semibold"
          >
            {error}
          </motion.div>
        )}
      </AnimatePresence>

      <form onSubmit={handleRegister} className="space-y-4">
        <div className="space-y-1">
          <label className="block text-sm font-bold text-ink font-baloo">Full name</label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            className={inputClass}
            autoComplete="name"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-sm font-bold text-ink font-baloo">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className={inputClass}
            autoComplete="email"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-sm font-bold text-ink font-baloo">Password</label>
          <div className="relative">
            <input
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className={`${inputClass} pr-10`}
              placeholder="Min 8 characters"
              autoComplete="new-password"
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-soft/60 hover:text-ink transition"
              aria-label={showPassword ? "Hide password" : "Show password"}
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </div>

        <div className="space-y-1">
          <label htmlFor="age-band" className="block text-sm font-bold text-ink font-baloo">
            Your age
          </label>
          <select
            id="age-band"
            value={ageBand}
            onChange={(e) => setAgeBand(e.target.value as AgeBand | "")}
            required
            className={inputClass}
          >
            <option value="" disabled>
              Select your age
            </option>
            {AGE_BAND_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        {isMinor && (
          <div className="space-y-4 rounded-xl border-2 border-saffron/20 bg-cream/50 p-4">
            <p className="text-sm font-bold text-ink font-baloo">Parent or guardian details</p>

            <div className="space-y-1">
              <label className="block text-sm font-bold text-ink font-baloo">
                Parent or guardian full name
              </label>
              <input
                value={parentName}
                onChange={(e) => setParentName(e.target.value)}
                required
                className={inputClass}
                placeholder="Full name"
              />
            </div>

            <div className="space-y-1">
              <label className="block text-sm font-bold text-ink font-baloo">
                Parent or guardian email
              </label>
              <input
                type="email"
                value={parentEmail}
                onChange={(e) => setParentEmail(e.target.value)}
                required
                className={inputClass}
                placeholder="parent@example.com"
              />
            </div>

            <div className="flex items-start gap-2">
              <input
                id="parent-consent"
                type="checkbox"
                checked={parentConsent}
                onChange={(e) => setParentConsent(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-gray-300 text-saffron focus:ring-saffron"
              />
              <label htmlFor="parent-consent" className="text-sm text-ink-soft leading-relaxed font-baloo">
                I am the parent or guardian of this child, or I have their parent or guardian&apos;s
                approval, and I consent to the processing of their personal data under the Digital
                Personal Data Protection Act, 2023.
              </label>
            </div>
          </div>
        )}

        {ageBand === "18_plus" && (
          <div className="flex items-start gap-2">
            <input
              id="adult-affirm"
              type="checkbox"
              checked={adultAffirmed}
              onChange={(e) => setAdultAffirmed(e.target.checked)}
              className="mt-0.5 h-4 w-4 rounded border-gray-300 text-saffron focus:ring-saffron"
            />
            <label htmlFor="adult-affirm" className="text-sm text-ink-soft leading-relaxed font-baloo">
              I confirm that I am 18 years of age or older and have the legal capacity to use this
              platform.
            </label>
          </div>
        )}

        <div className="flex items-start gap-2">
          <input
            id="terms"
            type="checkbox"
            checked={agreed}
            onChange={(e) => setAgreed(e.target.checked)}
            className="mt-0.5 h-4 w-4 rounded border-gray-300 text-saffron focus:ring-saffron"
          />
          <label htmlFor="terms" className="text-sm text-ink-soft leading-relaxed font-baloo">
            I agree to the{" "}
            <Link href="/terms/" className="text-saffron font-bold hover:underline">
              Terms & Conditions
            </Link>{" "}
            and{" "}
            <Link href="/privacy/" className="text-saffron font-bold hover:underline">
              Privacy Policy
            </Link>
            .
          </label>
        </div>

        <motion.button
          whileTap={{ scale: 0.96 }}
          type="submit"
          disabled={loading}
          className="w-full rounded-2xl bg-gradient-to-r from-candy to-saffron py-3 text-white font-bold shadow-sticker-candy hover:shadow-sticker-lg transition disabled:opacity-50 flex items-center justify-center gap-2 font-baloo"
        >
          {loading ? <Loader2 size={18} className="animate-spin" /> : null}
          {loading ? "Creating account..." : "Create Account"}
        </motion.button>
      </form>

      <div className="relative">
        <div className="absolute inset-0 flex items-center">
          <div className="w-full border-t border-stone-200" />
        </div>
        <div className="relative flex justify-center text-sm">
          <span className="bg-white px-4 text-ink-soft font-baloo font-semibold">Or</span>
        </div>
      </div>

      <motion.button
        whileTap={{ scale: 0.96 }}
        onClick={handleGoogleSignIn}
        disabled={loading}
        className="w-full rounded-2xl border-2 border-stone-200 bg-white py-3 font-bold text-ink-soft hover:bg-cream shadow-sticker transition disabled:opacity-50 flex items-center justify-center gap-2 font-baloo"
      >
        <svg className="h-5 w-5" viewBox="0 0 24 24">
          <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z" fill="#4285F4" />
          <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
          <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
          <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
        </svg>
        Sign up with Google
      </motion.button>
    </div>
  );
}
