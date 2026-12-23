/** A small knock in the hand, on phones that have one to give. iPhones keep theirs from web pages. */
export function buzz(pattern: number | number[]): void {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  navigator.vibrate?.(pattern);
}
