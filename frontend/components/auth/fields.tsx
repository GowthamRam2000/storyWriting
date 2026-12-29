"use client";

import { useState, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from "react";
import { AlertCircle, ChevronDown, Eye, EyeOff } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

// white/35 keeps the field edge at 3:1 against the dark panels it sits on; the
// gold focus ring is set here because these fields also render outside .on-dark.
export const inputClass =
  "h-12 w-full rounded-[var(--radius-control)] border border-tint/55 bg-indigo-night/70 px-4 text-[1.0625rem] text-ink transition-[border-color,box-shadow] placeholder:text-ink-faint hover:border-tint/75 focus:border-turmeric focus:shadow-[0_0_0_3px_rgba(255,182,39,0.28)] focus-visible:outline-none aria-[invalid=true]:border-madder aria-[invalid=true]:focus:shadow-[0_0_0_3px_rgba(224,87,75,0.3)] [&>option]:bg-paper [&>option]:text-ink";

/** Error text colour: madder lifted to clear 4.5:1 on madder-soft and on the dark panels. */
const ERROR_TEXT = "text-madder-ink";

/** Firebase messages read like "Firebase: Error (auth/invalid-credential)."; say what happened instead. */
const AUTH_ERRORS: Record<string, string> = {
  "auth/invalid-credential": "That email and password don't match. Check them and try again.",
  "auth/wrong-password": "That email and password don't match. Check them and try again.",
  "auth/user-not-found": "There is no account with that email. You can create one instead.",
  "auth/invalid-email": "That email address doesn't look right.",
  "auth/email-already-in-use": "An account with that email already exists. Try signing in instead.",
  "auth/weak-password": "Password must be at least 8 characters.",
  "auth/too-many-requests": "Too many tries in a row. Wait a minute, then try again.",
  "auth/network-request-failed": "We couldn't reach the sign-in service. Check your connection and try again.",
  "auth/popup-closed-by-user": "The Google window was closed before sign-in finished.",
  "auth/cancelled-popup-request": "The Google window was closed before sign-in finished.",
  "auth/popup-blocked": "Your browser blocked the Google window. Allow pop-ups for this site and try again.",
};

export function authErrorMessage(error: unknown, fallback: string): string {
  const code = (error as { code?: unknown } | null)?.code;
  if (typeof code === "string" && AUTH_ERRORS[code]) return AUTH_ERRORS[code];
  return error instanceof Error ? error.message : fallback;
}

export function ErrorText({ id, children }: { id: string; children: ReactNode }) {
  return (
    <p id={id} className={cn("mt-2 flex items-start gap-2 text-[0.95rem] font-medium leading-snug", ERROR_TEXT)}>
      <AlertCircle className="mt-0.5 size-[1.05rem] shrink-0" aria-hidden />
      <span>{children}</span>
    </p>
  );
}

/** Form-level error (anything not tied to one field), announced on change. */
export function FormAlert({ id, message }: { id: string; message: string }) {
  const say = useSay();
  if (!message) return null;
  return (
    <div
      id={id}
      role="alert"
      className={cn(
        "flex items-start gap-3 rounded-[var(--radius-control)] border border-madder/50 bg-madder-soft px-4 py-3 text-[0.95rem] font-medium leading-snug",
        ERROR_TEXT,
      )}
    >
      <AlertCircle className="mt-0.5 size-[1.1rem] shrink-0 text-madder" aria-hidden />
      <span>{say(message)}</span>
    </div>
  );
}

function describedBy(...ids: (string | false | null | undefined)[]) {
  const joined = ids.filter(Boolean).join(" ");
  return joined || undefined;
}

type FieldProps = {
  id: string;
  label: string;
  hint?: string;
  error?: string;
  /** id of a form-level alert this field contributed to. */
  alertId?: string;
};

export function TextField({
  id,
  label,
  hint,
  error,
  alertId,
  className,
  ...props
}: FieldProps & InputHTMLAttributes<HTMLInputElement>) {
  const say = useSay();
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  return (
    <div className={className}>
      <label htmlFor={id} className="mb-1.5 block text-[0.95rem] font-semibold text-ink">
        {label}
      </label>
      <input
        id={id}
        className={inputClass}
        aria-invalid={error || alertId ? true : undefined}
        aria-describedby={describedBy(errorId, alertId, hintId)}
        {...props}
      />
      {hint && !error ? (
        <p id={hintId} className="mt-1.5 text-[0.95rem] text-ink-soft">
          {hint}
        </p>
      ) : null}
      {error ? <ErrorText id={errorId!}>{say(error)}</ErrorText> : null}
    </div>
  );
}

export function PasswordField({
  id,
  label,
  hint,
  error,
  alertId,
  className,
  ...props
}: FieldProps & Omit<InputHTMLAttributes<HTMLInputElement>, "type">) {
  const say = useSay();
  const [visible, setVisible] = useState(false);
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  return (
    <div className={className}>
      <label htmlFor={id} className="mb-1.5 block text-[0.95rem] font-semibold text-ink">
        {label}
      </label>
      <div className="relative">
        <input
          id={id}
          type={visible ? "text" : "password"}
          className={cn(inputClass, "pr-14")}
          aria-invalid={error || alertId ? true : undefined}
          aria-describedby={describedBy(errorId, alertId, hintId)}
          {...props}
        />
        <button
          type="button"
          onClick={() => setVisible((v) => !v)}
          className="absolute right-0.5 top-1/2 grid size-11 -translate-y-1/2 place-items-center rounded-[0.625rem] text-ink-soft transition-colors hover:text-ink focus-visible:outline-gold-ink"
          aria-label={visible ? say("Hide password") : say("Show password")}
          aria-pressed={visible}
        >
          {visible ? <EyeOff className="size-5" aria-hidden /> : <Eye className="size-5" aria-hidden />}
        </button>
      </div>
      {hint && !error ? (
        <p id={hintId} className="mt-1.5 text-[0.95rem] text-ink-soft">
          {hint}
        </p>
      ) : null}
      {error ? <ErrorText id={errorId!}>{say(error)}</ErrorText> : null}
    </div>
  );
}

export function SelectField({
  id,
  label,
  error,
  className,
  children,
  ...props
}: Omit<FieldProps, "alertId" | "hint"> & SelectHTMLAttributes<HTMLSelectElement>) {
  const say = useSay();
  const errorId = error ? `${id}-error` : undefined;
  return (
    <div className={className}>
      <label htmlFor={id} className="mb-1.5 block text-[0.95rem] font-semibold text-ink">
        {label}
      </label>
      <div className="relative">
        <select
          id={id}
          className={cn(inputClass, "appearance-none pr-11")}
          aria-invalid={error ? true : undefined}
          aria-describedby={errorId}
          {...props}
        >
          {children}
        </select>
        <ChevronDown className="pointer-events-none absolute right-4 top-1/2 size-5 -translate-y-1/2 text-ink-soft" aria-hidden />
      </div>
      {error ? <ErrorText id={errorId!}>{say(error)}</ErrorText> : null}
    </div>
  );
}

export function CheckboxField({
  id,
  checked,
  onChange,
  error,
  children,
}: {
  id: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  error?: string;
  children: ReactNode;
}) {
  const errorId = error ? `${id}-error` : undefined;
  const say = useSay();
  return (
    <div>
      {/* The row is the 44px target: tapping anywhere in it toggles via the label. */}
      <div className="flex min-h-11 items-start gap-3">
        <input
          id={id}
          type="checkbox"
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          aria-invalid={error ? true : undefined}
          aria-describedby={errorId}
          className="mt-[0.2rem] size-5 shrink-0 cursor-pointer rounded accent-turmeric focus-visible:outline-gold-ink"
        />
        <label htmlFor={id} className="flex-1 cursor-pointer py-0.5 text-[0.95rem] leading-relaxed text-ink-soft">
          {children}
        </label>
      </div>
      {error ? (
        <div className="pl-8">
          <ErrorText id={errorId!}>{say(error)}</ErrorText>
        </div>
      ) : null}
    </div>
  );
}

export function OrDivider() {
  const say = useSay();
  return (
    <div className="flex items-center gap-4 text-[0.95rem] text-ink-soft" role="separator">
      <span className="h-px flex-1 bg-line" />
      {say("or")}
      <span className="h-px flex-1 bg-line" />
    </div>
  );
}

export function GoogleButton({ onClick, disabled, children }: { onClick: () => void; disabled?: boolean; children: ReactNode }) {
  return (
    <Button
      type="button"
      variant="outline"
      size="lg"
      onClick={onClick}
      disabled={disabled}
      className="w-full bg-indigo-night/50 text-[1.0625rem] focus-visible:outline-gold-ink"
    >
      <svg className="size-5" viewBox="0 0 24 24" aria-hidden>
        <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z" fill="#4285F4" />
        <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
        <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
        <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
      </svg>
      {children}
    </Button>
  );
}
