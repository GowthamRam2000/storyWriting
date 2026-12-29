"use client";

import { useState } from "react";
import { sendEmailVerification } from "firebase/auth";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { authErrorMessage } from "@/components/auth/fields";
import { getFirebaseAuth } from "@/lib/firebase";
import { useSay } from "@/stores/languageStore";

/** "Check your inbox": resend the link, or carry on once it has been clicked. */
export function ConfirmEmail({ email, onConfirmed }: { email: string; onConfirmed?: () => void }) {
  const say = useSay();
  const [busy, setBusy] = useState<"check" | "send" | null>(null);
  const [message, setMessage] = useState("");

  const run = async (kind: "check" | "send") => {
    const user = getFirebaseAuth().currentUser;
    if (!user || busy) return;
    setBusy(kind);
    setMessage("");
    try {
      if (kind === "send") {
        await sendEmailVerification(user);
        setMessage(say("Sent. It can take a minute to arrive."));
        return;
      }
      await user.reload();
      if (!user.emailVerified) {
        setMessage(say("It isn't confirmed yet. Open the link in the email, then try again."));
        return;
      }
      // The old token still says "unconfirmed", and the server reads the token.
      localStorage.setItem("id_token", await user.getIdToken(true));
      onConfirmed?.();
    } catch (err) {
      setMessage(authErrorMessage(err, say("That didn't work. Try again in a moment.")));
    } finally {
      setBusy(null);
    }
  };

  return (
    <div>
      <p className="text-[1.0625rem] leading-relaxed text-ink-soft">
        {say("We sent a link to")}{" "}<strong className="font-semibold text-ink [overflow-wrap:anywhere]">{email}</strong>{say(". Open it to confirm the address is yours. Check your spam folder if you can't see it.")}
      </p>
      <div className="mt-5 flex flex-wrap gap-3">
        <Button type="button" onClick={() => run("check")} disabled={busy !== null}>
          {busy === "check" ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null}
          {say("I've confirmed it")}
        </Button>
        <Button type="button" variant="outline" onClick={() => run("send")} disabled={busy !== null}>
          {busy === "send" ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null}
          {say("Send it again")}
        </Button>
      </div>
      <p role="status" className="mt-3 min-h-6 text-[0.95rem] text-ink">
        {message}
      </p>
    </div>
  );
}
