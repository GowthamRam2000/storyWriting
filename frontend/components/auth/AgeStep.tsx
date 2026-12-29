"use client";

import { useState, useSyncExternalStore } from "react";
import Link from "next/link";
import { Button, buttonVariants } from "@/components/ui/button";
import { FormAlert, SelectField } from "@/components/auth/fields";
import { isAdultByBirth, rememberUnderAge, saidUnderAge } from "@/lib/age";
import { useSay } from "@/stores/languageStore";

const MONTHS = Array.from({ length: 12 }, (_, i) =>
  new Date(2000, i, 1).toLocaleDateString("en", { month: "long" }),
);
const OLDEST = 110;
const never = () => () => {};

/**
 * Asked before any name or email, so a child who arrives here leaves nothing
 * behind. The question doesn't hint at which answer opens the form.
 */
export function AgeStep({ onAdult, readHref = "/empires/" }: { onAdult: () => void; readHref?: string }) {
  const say = useSay();
  const [month, setMonth] = useState("");
  const [year, setYear] = useState("");
  const [error, setError] = useState("");
  const [young, setYoung] = useState(false);
  const alreadyYoung = useSyncExternalStore(never, saidUnderAge, () => false);
  const thisYear = new Date().getFullYear();

  if (young || alreadyYoung) {
    return (
      <div role="status">
        <h2 className="font-display text-[1.5rem] font-semibold leading-tight text-ink">{say("You don't need an account")}</h2>
        <p className="mt-3 text-[1.0625rem] leading-relaxed text-ink-soft">
          {say("Every story is open, and your page is remembered on this device. We haven't kept anything you just told us.")}
        </p>
        <Link href={readHref} className={buttonVariants({ variant: "primary", size: "lg", className: "mt-6 w-full" })}>
          {say("Start reading")}
        </Link>
      </div>
    );
  }

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    if (!month || !year) {
      setError(say("Choose the month and the year you were born."));
      return;
    }
    if (isAdultByBirth(Number(year), Number(month))) {
      onAdult();
      return;
    }
    rememberUnderAge();
    setYoung(true);
  };

  return (
    <form onSubmit={submit} className="space-y-5" noValidate>
      <FormAlert id="age-error" message={error} />
      <fieldset>
        <legend className="font-display text-[1.35rem] font-semibold leading-tight text-ink">{say("When were you born?")}</legend>
        <p className="mt-1.5 text-[0.95rem] text-ink-soft">{say("We check this once and don't keep it.")}</p>
        <div className="mt-4 grid grid-cols-2 gap-4">
          <SelectField id="birth-month" label={say("Month")} value={month} onChange={(e) => setMonth(e.target.value)} autoComplete="bday-month">
            <option value="" disabled>
              {say("Month")}
            </option>
            {MONTHS.map((name, i) => (
              <option key={name} value={i + 1}>
                {say(name)}
              </option>
            ))}
          </SelectField>
          <SelectField id="birth-year" label={say("Year")} value={year} onChange={(e) => setYear(e.target.value)} autoComplete="bday-year">
            <option value="" disabled>
              {say("Year")}
            </option>
            {Array.from({ length: OLDEST }, (_, i) => thisYear - i).map((y) => (
              <option key={y} value={y}>
                {y}
              </option>
            ))}
          </SelectField>
        </div>
      </fieldset>
      <Button type="submit" size="lg" className="w-full text-[1.0625rem]">
        {say("Continue")}
      </Button>
    </form>
  );
}
