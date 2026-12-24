"use client";

import { useEffect, useLayoutEffect, useRef, type CSSProperties, type ReactNode, type RefObject } from "react";

const TURN_MS = 900;
/** How high the corner is lifted on its way over, as a share of the page width. */
const LIFT = 0.15;
/** Side of the square that is stretched into the shadow along the sheet's edge. */
const EDGE = 100;

type Point = [number, number];

/** A sheet held by the reader, who moves `at`; the leaf follows, and lands itself once let go. */
export interface Hand {
  /** Height on the page's outer edge where the paper is held. */
  grip: number;
  /** Where that spot of the edge is now: x from the spine, so -width is right over. */
  at: Point;
  /** Set on letting go: the side the sheet falls to. */
  fall?: "over" | "back";
}

/** Paper cannot stretch: the held spot stays as near the top and foot of the spine as it was when flat. */
function tether([x, y]: Point, w: number, h: number, grip: number): Point {
  for (let i = 0; i < 6; i++) {
    for (const pin of [0, h]) {
      const most = Math.hypot(w, grip - pin);
      const now = Math.hypot(x, y - pin);
      if (now > most) [x, y] = [(x * most) / now, pin + ((y - pin) * most) / now];
    }
  }
  return [x, y];
}

/** The part of a polygon on the positive side of the line through `m` with normal `n`. */
function beyond(poly: Point[], m: Point, n: Point): Point[] {
  const side = (p: Point) => (p[0] - m[0]) * n[0] + (p[1] - m[1]) * n[1];
  const out: Point[] = [];
  poly.forEach((a, i) => {
    const b = poly[(i + 1) % poly.length];
    const [sa, sb] = [side(a), side(b)];
    if (sa >= 0) out.push(a);
    if (sa >= 0 !== sb >= 0) {
      const k = sa / (sa - sb);
      out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]);
    }
  });
  return out;
}

const clip = (poly: Point[]) =>
  poly.length > 2 ? `polygon(${poly.map(([x, y]) => `${x.toFixed(2)}px ${y.toFixed(2)}px`).join(",")})` : "polygon(0 0)";

/** A gradient whose px stops are measured from the line through `m`, along `n`, in a w×h box. */
function shadeFrom(m: Point, n: Point, w: number, h: number, stops: [number, number][], rgb: string) {
  const origin = (Math.abs(n[0]) * w + Math.abs(n[1]) * h) / 2 + (m[0] - w / 2) * n[0] + (m[1] - h / 2) * n[1];
  const angle = (Math.atan2(n[0], -n[1]) * 180) / Math.PI;
  return `linear-gradient(${angle.toFixed(3)}deg, ${stops.map(([d, a]) => `rgb(${rgb} / ${a.toFixed(3)}) ${(origin + d).toFixed(1)}px`).join(", ")})`;
}

/**
 * One sheet of paper going over. The lower outer corner is lifted and carried
 * across; the crease is always the line midway between where that corner lay
 * and where it is now, so the sheet folds the way paper does and never pulls
 * out of the spine. What lies past the crease is the back of the sheet: a rigid
 * move of the next page, so its words stay true instead of being squashed.
 * Going back plays the same sheet in reverse. With `hand` the reader is holding
 * the sheet instead, anywhere along its edge, and the same crease follows them.
 */
export function PageLeaf({
  forward,
  half,
  height,
  paperClass,
  onDark,
  earlier,
  later,
  hand,
  onDone,
}: {
  forward: boolean;
  /** Width of one page. */
  half: number;
  height: number;
  paperClass: string;
  onDark: boolean;
  /** Full spreads: the one before the sheet turns and the one after. */
  earlier: ReactNode;
  later: ReactNode;
  hand?: RefObject<Hand | null>;
  /** The sheet has landed; `over` is false when a held one fell back where it came from. */
  onDone: (over: boolean) => void;
}) {
  const front = useRef<HTMLDivElement>(null);
  const under = useRef<HTMLDivElement>(null);
  const back = useRef<HTMLDivElement>(null);
  const fold = useRef<HTMLDivElement>(null);
  const edge = useRef<HTMLDivElement>(null);
  const roll = useRef<HTMLDivElement>(null);
  const done = useRef(onDone);
  useEffect(() => {
    done.current = onDone;
  });

  useLayoutEffect(() => {
    const [w, h] = [half, height];
    const sheet: Point[] = [[0, 0], [w, 0], [w, h], [0, h]];
    // The dark page needs a deeper shadow and a fainter shine to read as paper.
    const [deep, shine] = onDark ? [0.62, 0.16] : [0.34, 0.6];

    /** `corner` is where the spot that lay at height `grip` on the outer edge has got to. */
    const draw = (corner: Point, grip: number) => {
      const a = Math.acos(Math.min(1, Math.max(-1, corner[0] / w)));
      const d: Point = [w - corner[0], grip - corner[1]];
      const len = Math.hypot(d[0], d[1]);
      const n: Point = [d[0] / len, d[1] / len];
      const away: Point = [-n[0], -n[1]];
      const m: Point = [(w + corner[0]) / 2, (grip + corner[1]) / 2];

      const lifted = beyond(sheet, m, n);
      if (front.current) front.current.style.clipPath = clip(beyond(sheet, m, away));
      if (under.current) under.current.style.clipPath = clip(lifted);

      // Mirror the page (its other side), then reflect it over the crease.
      const [r11, r12, r22] = [1 - 2 * n[0] * n[0], -2 * n[0] * n[1], 1 - 2 * n[1] * n[1]];
      const k = 2 * (m[0] * n[0] + m[1] * n[1]);
      const [e, f] = [r11 * w + k * n[0], r12 * w + k * n[1]];
      if (back.current) {
        back.current.style.transform = `matrix(${-r11}, ${-r12}, ${r12}, ${r22}, ${w + e}, ${f})`;
        back.current.style.clipPath = clip(lifted.map(([x, y]) => [w - x, y]));
      }

      // Light, in book coordinates: the spine is at x = w.
      const onBook = (p: Point): Point => [p[0] + w, p[1]];
      const over = lifted.map(([x, y]): Point => onBook([r11 * x + r12 * y + k * n[0], r12 * x + r22 * y + k * n[1]]));
      const height01 = Math.sin(a);
      // A sheet lying flat casts nothing, so the shadows arrive and leave with the lift.
      const dark = deep * Math.min(1, height01 * 2.5);
      const reach = 30 + w * 0.22 * height01;
      const crease = onBook(m);
      if (roll.current) {
        roll.current.style.clipPath = clip(over);
        // Measured back from the crease: dark in the fold, bright where the sheet rounds over, then flat.
        roll.current.style.background = shadeFrom(
          crease,
          away,
          w * 2,
          h,
          [[0, dark * 0.16], [reach * 0.4, 0.02 * height01], [reach, 0], [reach * 2.2, deep * 0.2 * height01]],
          "8 8 28",
        );
        const gleam = shadeFrom(crease, away, w * 2, h, [[reach * 0.12, 0], [reach * 0.42, shine * height01], [reach * 0.95, 0]], "255 255 255");
        roll.current.style.background = `${gleam}, ${roll.current.style.background}`;
      }
      // Both shadows end where the paper does. Drawn as endless gradients they ran on as a dark streak over both pages.
      if (fold.current) {
        fold.current.style.clipPath = clip(lifted.map(onBook));
        fold.current.style.background = shadeFrom(crease, n, w * 2, h, [[-1, 0], [0, dark * 0.42], [reach * 0.6, dark * 0.2], [reach * 1.8, 0]], "4 5 20");
      }
      if (edge.current) {
        // The outer edge of the sheet, as much of it as is off the page, carried over with it.
        const off = lifted.filter(([x]) => x > w - 0.5).map(([, y]) => y);
        const [from, to] = off.length ? [Math.min(...off), Math.max(...off)] : [h, h];
        const [ex, ey] = onBook([r11 * w + r12 * from + k * n[0], r12 * w + r22 * from + k * n[1]]);
        const [sx, sy] = [(18 + reach * 0.35) / EDGE, (to - from) / EDGE];
        edge.current.style.transform = `matrix(${r11 * sx}, ${r12 * sx}, ${r12 * sy}, ${r22 * sy}, ${ex}, ${ey})`;
        edge.current.style.opacity = (deep * 0.8 * height01).toFixed(3);
      }
    };

    let raf = 0;
    if (hand?.current) {
      let last = 0;
      let at: Point = [...hand.current.at];
      let fell: { from: Point; since: number; ms: number } | null = null;
      const follow = (now: number) => {
        const dt = last ? Math.min(50, now - last) : 16;
        last = now;
        const held = hand.current;
        if (!held) return;
        if (held.fall) {
          const end = held.fall === "over" ? -w : w;
          fell ??= { from: at, since: now, ms: 220 + 480 * Math.min(1, Math.abs(end - at[0]) / (2 * w)) };
          const p = Math.min(1, (now - fell.since) / fell.ms);
          const k = 1 - Math.pow(1 - p, 2.6);
          at = tether([fell.from[0] + (end - fell.from[0]) * k, fell.from[1] + (held.grip - fell.from[1]) * k], w, h, held.grip);
          draw([Math.min(w - 0.1, Math.max(0.1 - w, at[0])), at[1]], held.grip);
          if (p === 1) return done.current(held.fall === "over");
        } else {
          // Paper has a little weight, so it trails the hand by a moment.
          const k = 1 - Math.exp(-dt / 38);
          at = tether([at[0] + (held.at[0] - at[0]) * k, at[1] + (held.at[1] - at[1]) * k], w, h, held.grip);
          draw([Math.min(w - 0.1, Math.max(0.1 - w, at[0])), at[1]], held.grip);
        }
        raf = requestAnimationFrame(follow);
      };
      draw([Math.min(w - 0.1, Math.max(0.1 - w, at[0])), at[1]], hand.current.grip);
      raf = requestAnimationFrame(follow);
      return () => cancelAnimationFrame(raf);
    }

    const swing = (turn: number) => {
      const a = Math.PI * Math.min(0.9995, Math.max(0.0005, turn));
      draw([w * Math.cos(a), h - LIFT * w * Math.sin(a)], h);
    };
    let start = 0;
    const frame = (now: number) => {
      start ||= now;
      const p = Math.min(1, (now - start) / TURN_MS);
      // Lifted gently, carried over, laid down softly.
      const eased = 0.35 * p + 0.65 * p * p * (3 - 2 * p);
      swing(forward ? eased : 1 - eased);
      if (p < 1) raf = requestAnimationFrame(frame);
      else done.current(true);
    };
    swing(forward ? 0 : 1);
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [forward, half, height, onDark, hand]);

  const pageBox: CSSProperties = { width: half, height };
  const face = (content: ReactNode, side: "left" | "right") => (
    // Isolated: a page's own shadow and number must never rise above the sheet passing over it.
    <div className={`isolate absolute inset-0 overflow-hidden ${paperClass}`}>
      <div className="absolute inset-y-0" style={{ width: half * 2, left: side === "left" ? 0 : -half }}>
        {content}
      </div>
    </div>
  );

  return (
    <div inert aria-hidden className="pointer-events-none absolute left-0 top-0 z-20" style={{ width: half * 2, height }}>
      {/* The live page beneath already shows the arriving spread; cover the half it should not show yet.
          Under a held sheet it still shows the old one, as the reader may put the sheet back. */}
      {forward !== !!hand ? (
        <div className="absolute left-0 top-0" style={pageBox}>
          {face(earlier, "left")}
        </div>
      ) : (
        <div ref={under} className="absolute top-0" style={{ ...pageBox, left: half }}>
          {face(later, "right")}
        </div>
      )}
      <div ref={front} className="absolute top-0" style={{ ...pageBox, left: half }}>
        {face(earlier, "right")}
      </div>
      <div ref={fold} className="absolute inset-0" />
      <div className="absolute inset-0 overflow-hidden">
        <div
          ref={edge}
          className="absolute left-0 top-0 origin-top-left bg-[linear-gradient(90deg,rgb(4_5_20),transparent)] will-change-transform [mask-image:linear-gradient(transparent,#000_22%,#000_94%,transparent)]"
          style={{ width: EDGE, height: EDGE }}
        />
      </div>
      <div ref={back} className="absolute left-0 top-0 origin-top-left will-change-transform" style={pageBox}>
        {face(later, "left")}
      </div>
      <div ref={roll} className="absolute inset-0" />
    </div>
  );
}
