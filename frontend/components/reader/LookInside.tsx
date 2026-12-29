"use client";

import { useEffect, useRef, useState, type MouseEvent, type PointerEvent } from "react";
import { getImageProps } from "next/image";
import { Smartphone, X, ZoomIn, ZoomOut } from "lucide-react";
import { SceneCanvas, type Look } from "@/components/fx/SceneCanvas";
import { LookGlyph } from "@/components/icons/Glyphs";
import { canOptimiseImage, sceneFile } from "@/lib/stories";
import { askForTilt, tiltState, watchTilt } from "@/lib/tilt";
import { useMediaQuery } from "@/hooks/useMediaQuery";
import { usePhone } from "@/hooks/usePhone";
import { cn } from "@/lib/utils";
import { useSay } from "@/stores/languageStore";

/** A same-origin copy WebGL can read, or the file itself where the host allows that. */
export function readableArt(src: string): string {
  return canOptimiseImage(src) ? getImageProps({ src, alt: "", width: 600, height: 800 }).props.src : src;
}

export interface Looking {
  src: string;
  alt: string;
  /** Where the picture stood, so it can come forward from there. */
  from: DOMRect;
}

const CLOSE_MS = 260;
const EASE = "cubic-bezier(0.22, 1, 0.36, 1)";
const [WIDE, NEAR, NEAREST] = [1.05, 1.9, 2.6];
const clamp = (v: number, low: number, high: number) => Math.min(high, Math.max(low, v));

/** The words on a picture that offer the way in. On a turning leaf it is only printed. */
export function LookChip({ onClick, className }: { onClick?: (e: MouseEvent<HTMLButtonElement>) => void; className?: string }) {
  const say = useSay();
  const look = cn(
    "on-dark inline-flex min-h-11 items-center gap-2 rounded-full bg-[rgb(7_10_31/0.72)] px-4 font-sans text-[0.95rem] font-semibold text-[#FFF6E5] backdrop-blur-sm",
    className,
  );
  const words = (
    <>
      <LookGlyph className="size-5" />
      {say("Look inside")}
    </>
  );
  return onClick ? (
    <button type="button" onClick={onClick} className={cn(look, "transition-[background-color,scale] hover:bg-[rgb(7_10_31/0.9)] active:scale-95")}>
      {words}
    </button>
  ) : (
    <span aria-hidden className={look}>
      {words}
    </span>
  );
}

/** An open book's picture under a mouse: it gains depth while the pointer is on it and lies flat again after. */
export function LeaningArt({ src }: { src: string }) {
  const mouse = useMediaQuery("(hover: hover) and (pointer: fine)");
  const look = useRef<Look>({ x: 0, y: 0, zoom: WIDE });
  const [near, setNear] = useState(false);
  // The canvas is only made once a pointer comes by, and kept: most pages are never leaned over.
  const [wanted, setWanted] = useState(false);
  const [live, setLive] = useState(false);
  if (!mouse) return null;
  return (
    <div
      className="absolute inset-0"
      onPointerMove={(e) => {
        if (e.pointerType !== "mouse" || e.buttons) return;
        const box = e.currentTarget.getBoundingClientRect();
        const [x, y] = [(e.clientX - box.left) / box.width, 1 - (e.clientY - box.top) / box.height];
        look.current = { x: x * 2 - 1, y: y * 2 - 1, zoom: WIDE, hand: { x, y } };
        setNear(true);
        setWanted(true);
      }}
      onPointerLeave={() => setNear(false)}
    >
      {wanted ? (
        <SceneCanvas src={readableArt(src)} front={sceneFile(src)} active={near} look={look} onReady={setLive} className={cn("pointer-events-none", !live && "opacity-0")} />
      ) : null}
    </div>
  );
}

/**
 * A story picture held up close. On a phone it fills the screen and is larger
 * than the glass, so tilting or dragging looks round it; on a wider screen it
 * stands whole in a dark room and leans with the pointer.
 */
export function LookInside({ src, alt, from, title, still, onClose }: Looking & { title: string; still: boolean; onClose: () => void }) {
  const say = useSay();
  const phone = usePhone();
  const dialog = useRef<HTMLDialogElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const look = useRef<Look>({ x: 0, y: 0, zoom: WIDE, at: { x: 0.5, y: 0.6 } });
  /** Where the reader has moved the picture to; tilt leans away from here. */
  const held = useRef({ x: 0.5, y: 0.6 });
  const lean = useRef({ x: 0, y: 0 });
  const grab = useRef<{ x: number; y: number } | null>(null);
  const [live, setLive] = useState(false);
  const [zoom, setZoom] = useState(WIDE);
  const [aspect, setAspect] = useState(3 / 4);
  const [tilts, setTilts] = useState(false);
  const [tilt, setTilt] = useState(tiltState);
  const [moved, setMoved] = useState(false);
  const touch = useMediaQuery("(pointer: coarse)");

  const settle = () => {
    const pan = { x: held.current.x + lean.current.x * 0.16, y: held.current.y + lean.current.y * 0.08 };
    look.current = { ...look.current, x: clamp(lean.current.x + (held.current.x - 0.5) * 1.6, -1, 1), y: lean.current.y, at: pan };
  };

  useEffect(() => {
    const el = dialog.current!;
    const before = document.activeElement as HTMLElement | null;
    el.showModal();
    if (!still) {
      const to = frame.current!.getBoundingClientRect();
      const shift = `translate(${from.left + from.width / 2 - to.left - to.width / 2}px, ${from.top + from.height / 2 - to.top - to.height / 2}px) scale(${from.width / to.width})`;
      frame.current!.animate([{ transform: shift }, { transform: "none" }], { duration: 520, easing: EASE });
      el.animate([{ backgroundColor: "rgb(5 7 22 / 0)" }, {}], { duration: 420 });
    }
    return () => {
      el.close();
      before?.focus({ preventScroll: true });
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- comes forward once, from where it stood
  }, []);

  useEffect(() => {
    if (still || !touch || tilt !== "free") return;
    return watchTilt((l) => {
      lean.current = { x: l.x, y: -l.y };
      setTilts(true);
      settle();
    });
  }, [still, touch, tilt]);

  const close = () => {
    if (still) return onClose();
    dialog.current!.animate([{}, { opacity: 0 }], { duration: CLOSE_MS, easing: "ease-in", fill: "forwards" }).onfinish = onClose;
  };
  const zoomTo = (z: number) => {
    const next = clamp(z, WIDE, NEAREST);
    look.current = { ...look.current, zoom: next };
    setZoom(next);
  };
  /** Share of the picture that can be seen, across and down. */
  const seen = () => {
    const box = frame.current!.getBoundingClientRect();
    const b = box.width / box.height;
    return { box, w: (b > aspect ? 1 : b / aspect) / look.current.zoom, h: (b > aspect ? aspect / b : 1) / look.current.zoom };
  };
  const moveBy = (dx: number, dy: number) => {
    const { w, h } = seen();
    held.current = { x: clamp(held.current.x + dx, w / 2, 1 - w / 2), y: clamp(held.current.y + dy, h / 2, 1 - h / 2) };
    setMoved(true);
    settle();
  };

  const onPointerMove = (e: PointerEvent) => {
    const { box, w, h } = seen();
    const [x, y] = [(e.clientX - box.left) / box.width, 1 - (e.clientY - box.top) / box.height];
    if (e.pointerType === "mouse") look.current.hand = { x, y };
    if (grab.current) {
      const [dx, dy] = [e.clientX - grab.current.x, e.clientY - grab.current.y];
      grab.current = { x: e.clientX, y: e.clientY };
      moveBy((-dx / box.width) * w, (dy / box.height) * h);
    } else if (e.pointerType === "mouse") {
      lean.current = { x: clamp((e.clientX / window.innerWidth) * 2 - 1, -1, 1), y: clamp(1 - (e.clientY / window.innerHeight) * 2, -1, 1) };
      settle();
    }
  };

  const button = "grid size-12 place-items-center rounded-full bg-[rgb(7_10_31/0.72)] text-[#FFF6E5] backdrop-blur-sm transition-colors hover:bg-[rgb(7_10_31/0.95)]";
  const hint = still || !live ? null : tilts ? say("Tilt the phone, or drag") : touch ? say("Drag to look around") : say("Move the mouse to look around");

  return (
    <dialog
      ref={dialog}
      aria-label={say("The picture up close. {0}", alt)}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onKeyDown={(e) => {
        const step = { ArrowLeft: [-0.06, 0], ArrowRight: [0.06, 0], ArrowUp: [0, 0.06], ArrowDown: [0, -0.06] }[e.key];
        if (step) moveBy(step[0], step[1]);
        else if (e.key === "+" || e.key === "=") zoomTo(zoom + 0.4);
        else if (e.key === "-") zoomTo(zoom - 0.4);
        else return;
        e.preventDefault();
        // The page underneath turns on these same keys.
        e.stopPropagation();
      }}
      className="on-dark fixed inset-0 m-0 size-full max-h-none max-w-none overflow-hidden bg-[rgb(5_7_22)] text-[#FFF6E5] backdrop:bg-transparent"
    >
      {/* eslint-disable-next-line @next/next/no-img-element -- the same file as the picture, far out of focus */}
      {phone ? null : <img src={src} alt="" className="absolute -inset-[10%] size-[120%] max-w-none object-cover opacity-35 blur-[70px]" />}
      <div className="absolute inset-0 grid place-items-center" onClick={(e) => e.target === e.currentTarget && close()}>
        <div
          ref={frame}
          onPointerDown={(e) => {
            if (e.button) return;
            grab.current = { x: e.clientX, y: e.clientY };
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={onPointerMove}
          onPointerUp={() => (grab.current = null)}
          onPointerCancel={() => (grab.current = null)}
          onDoubleClick={() => zoomTo(zoom > 1.4 ? WIDE : NEAR)}
          onWheel={(e) => zoomTo(zoom * Math.exp(-e.deltaY * 0.002))}
          className={cn("relative cursor-grab touch-none select-none overflow-hidden active:cursor-grabbing", phone ? "size-full" : "rounded-[6px] shadow-[0_40px_120px_rgb(0_0_0/0.6)]")}
          style={phone ? undefined : { aspectRatio: aspect, height: `min(calc(100svh - 8.5rem), ${(92 / aspect).toFixed(2)}vw)`, marginBottom: "4.5rem" }}
        >
          {/* eslint-disable-next-line @next/next/no-img-element -- already loaded by the page beneath */}
          <img
            src={src}
            alt={alt}
            draggable={false}
            onLoad={(e) => setAspect(e.currentTarget.naturalWidth / e.currentTarget.naturalHeight)}
            className="absolute inset-0 size-full object-cover object-[50%_25%]"
          />
          {still ? null : <SceneCanvas src={readableArt(src)} front={sceneFile(src)} active look={look} onReady={setLive} className={cn("transition-opacity duration-300", !live && "opacity-0")} />}
        </div>
      </div>
      <button type="button" onClick={close} aria-label={say("Close the picture")} className={cn(button, "absolute right-3 top-[max(0.75rem,env(safe-area-inset-top))] sm:right-6 sm:top-6")}>
        <X className="size-6" aria-hidden />
      </button>
      <div className="pointer-events-none absolute inset-x-0 bottom-0 flex items-end justify-between gap-4 bg-[linear-gradient(transparent,rgb(5_7_22/0.55)_35%,rgb(5_7_22/0.92))] px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-16 sm:justify-center sm:px-8">
        <div className="max-w-[46rem] sm:text-center">
          <p className="font-display text-[1.125rem] font-medium leading-snug text-balance">{title}</p>
          <p className={cn("mt-1 font-sans text-[0.95rem] text-[#C3C4DE] transition-opacity duration-500", (!hint || moved) && "opacity-0")}>{hint ?? "\u00a0"}</p>
        </div>
        {live ? (
          <div className="pointer-events-auto flex shrink-0 gap-2 sm:absolute sm:bottom-6 sm:right-6">
            {/* An iPhone puts its own question over the picture, so it waits to be wanted. */}
            {touch && tilt === "ask" ? (
              <button type="button" onClick={() => void askForTilt().then(() => setTilt(tiltState()))} className={cn(button, "flex w-auto items-center gap-2 px-4 font-sans text-[1rem] font-semibold")}>
                <Smartphone className="size-5 -rotate-12" aria-hidden />
                {say("Tilt")}
              </button>
            ) : null}
            <button type="button" onClick={() => zoomTo(zoom > 1.4 ? WIDE : NEAR)} aria-label={zoom > 1.4 ? say("Step back") : say("Step closer")} className={button}>
              {zoom > 1.4 ? <ZoomOut className="size-6" aria-hidden /> : <ZoomIn className="size-6" aria-hidden />}
            </button>
          </div>
        ) : null}
      </div>
    </dialog>
  );
}
