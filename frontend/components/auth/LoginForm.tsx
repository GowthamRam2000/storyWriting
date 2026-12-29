"use client";

import { useState, useCallback } from "react";
import { useSearchParams } from "next/navigation";
import {
  signInWithEmailAndPassword,
  signInWithPopup,
  GoogleAuthProvider,
  deleteUser,
  getAdditionalUserInfo,
} from "firebase/auth";
import { getFirebaseAuth } from "@/lib/firebase";
import { safeRedirect } from "@/lib/redirect";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { FormAlert, GoogleButton, OrDivider, PasswordField, TextField, authErrorMessage } from "@/components/auth/fields";
import { useSay } from "@/stores/languageStore";

const ALERT_ID = "login-error";

export default function LoginForm() {
  const say = useSay();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  // Which path failed decides whether the email/password fields are marked invalid.
  const [errorSource, setErrorSource] = useState<"email" | "google" | null>(null);
  const [loading, setLoading] = useState(false);
  const searchParams = useSearchParams();
  const redirect = safeRedirect(searchParams.get("redirect"));

  const onSuccess = useCallback(() => {
    window.location.href = redirect;
  }, [redirect]);

  const handleEmailLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setErrorSource(null);
    try {
      const auth = getFirebaseAuth();
      const cred = await signInWithEmailAndPassword(auth, email, password);
      const token = await cred.user.getIdToken();
      localStorage.setItem("id_token", token);
      onSuccess();
    } catch (err: unknown) {
      setError(authErrorMessage(err, say("Invalid email or password.")));
      setErrorSource("email");
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    setLoading(true);
    setError("");
    setErrorSource(null);
    try {
      const auth = getFirebaseAuth();
      const provider = new GoogleAuthProvider();
      const cred = await signInWithPopup(auth, provider);
      // Google makes an account for anyone who signs in. A new one has skipped
      // the age question and the terms, so it is removed straight away.
      if (getAdditionalUserInfo(cred)?.isNewUser) {
        await deleteUser(cred.user);
        setError(say("You don't have an account yet. Choose “Create an account” below."));
        setErrorSource("google");
        return;
      }
      const token = await cred.user.getIdToken();
      localStorage.setItem("id_token", token);
      onSuccess();
    } catch (err: unknown) {
      setError(authErrorMessage(err, say("Google sign-in failed.")));
      setErrorSource("google");
    } finally {
      setLoading(false);
    }
  };

  const fieldAlert = error && errorSource === "email" ? ALERT_ID : undefined;

  return (
    <div className="space-y-6">
      <FormAlert id={ALERT_ID} message={error} />

      <form onSubmit={handleEmailLogin} className="space-y-5">
        <TextField
          id="email"
          label={say("Email address")}
          type="email"
          required
          autoComplete="email"
          inputMode="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          alertId={fieldAlert}
        />

        <PasswordField
          id="password"
          label={say("Password")}
          required
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          alertId={fieldAlert}
        />

        <Button type="submit" size="lg" disabled={loading} className="w-full text-[1.0625rem]">
          {loading ? <Loader2 className="size-5 animate-spin" aria-hidden /> : null}
          {loading ? say("Signing in…") : say("Sign in")}
        </Button>
      </form>

      <OrDivider />

      <GoogleButton onClick={handleGoogleSignIn} disabled={loading}>
        {say("Sign in with Google")}
      </GoogleButton>
    </div>
  );
}
