/** How the phone is being held, as a lean: x to the right, y towards the reader, each -1 to 1. */
export type Lean = { x: number; y: number };

const FULL_DEG = 16;
type AsksFirst = typeof DeviceOrientationEvent & { requestPermission?: () => Promise<"granted" | "denied"> };

/** What an iPhone's reader answered; it holds until the page is loaded again. */
let answer: "granted" | "denied" | null = null;

/** iPhones share tilt only after asking the reader, and only from a tap. Everyone else shares it at once. */
export function tiltState(): "free" | "ask" | "none" {
  if (typeof DeviceOrientationEvent === "undefined" || answer === "denied") return "none";
  return (DeviceOrientationEvent as AsksFirst).requestPermission && answer !== "granted" ? "ask" : "free";
}

/** Call from the tap itself. */
export async function askForTilt(): Promise<void> {
  answer = await (DeviceOrientationEvent as AsksFirst).requestPermission!().catch(() => "denied" as const);
}

/** Reports lean measured from however the reader is holding the phone, which is allowed to drift. */
export function watchTilt(onLean: (lean: Lean) => void): () => void {
  let rest: { side: number; front: number } | null = null;
  const clamp = (v: number) => Math.min(1, Math.max(-1, v));
  const onTilt = (e: DeviceOrientationEvent) => {
    if (e.beta === null || e.gamma === null) return;
    const turned = window.screen.orientation?.angle ?? 0;
    const [side, front] = turned === 90 ? [e.beta, -e.gamma] : turned === 270 ? [-e.beta, e.gamma] : [e.gamma, e.beta];
    // Past upright the two angles jump; start again from there rather than swing the picture.
    if (!rest || Math.abs(side - rest.side) > 60 || Math.abs(front - rest.front) > 60) rest = { side, front };
    rest.side += (side - rest.side) * 0.004;
    rest.front += (front - rest.front) * 0.004;
    onLean({ x: clamp((side - rest.side) / FULL_DEG), y: clamp((front - rest.front) / FULL_DEG) });
  };
  window.addEventListener("deviceorientation", onTilt);
  return () => window.removeEventListener("deviceorientation", onTilt);
}
