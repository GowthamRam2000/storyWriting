/** Accounts, and questions to the owl, are for readers of this age and over. */
export const ADULT_AGE = 18;

/**
 * True once the birthday month has fully passed, so a reader is never counted
 * as an adult early. The date is used here and thrown away, never stored.
 */
export function isAdultByBirth(year: number, month: number, today = new Date()): boolean {
  const months = (today.getFullYear() - year) * 12 + (today.getMonth() + 1 - month);
  return months > ADULT_AGE * 12;
}

const YOUNG_KEY = "indian-empires-age-answered";

/** Remembered until the browser closes, so an answer cannot simply be retyped. */
export function rememberUnderAge(): void {
  try {
    window.sessionStorage.setItem(YOUNG_KEY, "young");
  } catch {
    /* storage blocked: the form still refuses this attempt */
  }
}

export function saidUnderAge(): boolean {
  try {
    return window.sessionStorage.getItem(YOUNG_KEY) === "young";
  } catch {
    return false;
  }
}
