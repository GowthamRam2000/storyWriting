import Image from "next/image";
import { KeyArtCanvas } from "@/components/fx/KeyArtCanvas";
import type { ReactNode } from "react";
import { empires } from "@/lib/empires";

interface AuthCardProps {
  title: string;
  subtitle: string;
  /** Empire whose painting is the key art (`/images/empires/<id>.jpg`). */
  empireId: string;
  /** One line set beneath the title lockup. */
  line: string;
  /** Focal point for the crop of the 16:9 painting. */
  objectPosition?: string;
  children: ReactNode;
  footer?: ReactNode;
}

/** "Vijayanagara Empire" → "Vijayanagara": the lockup carries the place, the HUD line the rest. */
function lockupName(name: string): string {
  return name.replace(/\s+(Empire|Dynasty|Kingdom|Sultanate)$/i, "").trim() || name;
}

/**
 * Sign-in and registration as a title screen. At lg and up the painting holds
 * the left side (sticky, so a long form never stretches it) with a title
 * lockup on its scrim, and the form sits in a glass panel beside it. Below lg
 * the same painting is a dimmed backdrop that fades to obsidian behind the form.
 */
export function AuthCard({ title, subtitle, empireId, line, objectPosition = "50% 40%", children, footer }: AuthCardProps) {
  const empire = empires.find((e) => e.id === empireId);
  const src = `/images/empires/${empireId}.jpg`;
  const name = empire?.name ?? "";
  const glow = empire?.color || "#F2B441";

  return (
    <main className="relative isolate min-h-[calc(100dvh-4rem)] overflow-x-clip bg-limewash lg:grid lg:grid-cols-[minmax(0,1.15fr)_minmax(30rem,1fr)] 3xl:grid-cols-[minmax(0,1.4fr)_minmax(34rem,1fr)]">
      {/* Key art. Absolute behind the form on phones; its own sticky column at lg. */}
      <div className="absolute inset-x-0 top-0 -z-10 h-[min(68svh,34rem)] lg:relative lg:inset-auto lg:z-auto lg:h-auto">
        <div className="h-full lg:sticky lg:top-16 lg:h-[calc(100svh-4rem)] lg:min-h-[34rem]">
          <div className="on-dark film-grain h-full overflow-hidden bg-indigo-night text-on-dark">
            <Image
              src={src}
              alt=""
              fill
              priority
              sizes="(min-width: 1024px) 55vw, 100vw"
              className="object-cover motion-safe:animate-[ken-burns_26s_ease-out_forwards]"
              style={{ objectPosition }}
            />
            <KeyArtCanvas images={[src]} index={0} focus={focusOf(objectPosition)} />
            {/* Phones: dim the whole painting and fade it into the page ground. */}
            <div className="absolute inset-0 bg-[linear-gradient(180deg,rgba(6,6,8,0.55)_0%,rgba(6,6,8,0.45)_35%,rgba(12,11,14,0.92)_78%,#0C0B0E_100%)] lg:hidden" />
            {/* lg: a floor scrim under the lockup, a seam towards the form, a vignette. */}
            <div className="absolute inset-0 hidden bg-[linear-gradient(180deg,rgba(6,6,8,0.35)_0%,transparent_26%,rgba(6,6,8,0.7)_52%,rgba(6,6,8,0.95)_100%)] lg:block" />
            <div className="absolute inset-y-0 right-0 hidden w-1/3 bg-[linear-gradient(90deg,transparent,rgba(12,11,14,0.85))] lg:block" />
            <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_40%_35%,transparent_55%,rgba(0,0,0,0.5))]" />
            <div
              className="absolute -bottom-[35%] -left-[15%] hidden size-[75%] rounded-full opacity-35 blur-[120px] lg:block"
              style={{ backgroundColor: glow }}
            />

            <div className="relative z-10 hidden h-full flex-col justify-end px-10 pb-12 xl:px-14 xl:pb-16 3xl:px-20 3xl:pb-20 lg:flex">
              <div className="max-w-[40rem] motion-safe:animate-[title-rise_800ms_var(--ease-page)_both] 3xl:max-w-[52rem]">
                {name ? (
                  <p className="hud-label flex flex-wrap items-center gap-x-3 gap-y-1 text-turmeric">
                    <span>Indian Empires</span>
                    {empire?.timePeriod ? <span className="text-on-dark-soft">{empire.timePeriod}</span> : null}
                  </p>
                ) : null}
                <p
                  className="text-title mt-4 text-balance text-on-dark"
                  style={{ fontSize: "clamp(3.5rem, 1.2rem + 4.6vw, 8rem)" }}
                  aria-hidden
                >
                  {name ? lockupName(name) : "Indian Empires"}
                </p>
                <p className="mt-5 max-w-[34ch] font-display text-[1.3rem] font-medium leading-snug text-on-dark/90 xl:text-[1.45rem] 3xl:text-[1.7rem]">
                  {line}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <section className="relative flex justify-center px-4 pb-14 pt-[clamp(7.5rem,26svh,13rem)] sm:px-6 lg:items-center lg:px-10 lg:py-16 xl:px-14 [@media(max-height:520px)]:pt-24">
        <div className="w-full max-w-[30rem]">
          {name ? (
            <p className="mb-4 inline-flex items-center gap-2 rounded-full border border-white/15 bg-indigo-night/70 px-3.5 py-1.5 backdrop-blur-sm lg:hidden">
              <span className="size-2 rounded-full" style={{ backgroundColor: glow }} aria-hidden />
              <span className="hud-label text-on-dark-soft">{name}</span>
            </p>
          ) : null}

          <div className="on-dark rounded-[var(--radius-card)] border border-white/[0.12] bg-[linear-gradient(180deg,rgba(26,25,31,0.9),rgba(12,11,14,0.92))] p-5 shadow-float backdrop-blur-xl min-[400px]:p-6 sm:p-8 lg:bg-[linear-gradient(180deg,rgba(26,25,31,0.75),rgba(18,17,22,0.6))]">
            <h1 className="text-display-3 text-ink">{title}</h1>
            <p className="mt-2 text-[1.0625rem] leading-relaxed text-ink-soft">{subtitle}</p>

            <div className="mt-7">{children}</div>

            {footer ? <div className="mt-7 border-t border-white/10 pt-5 text-[0.95rem] text-ink-soft">{footer}</div> : null}
          </div>
        </div>
      </section>
    </main>
  );
}

export default AuthCard;

/** "50% 40%" → [0.5, 0.4], so the WebGL crop matches the image's object-position. */
function focusOf(position: string): [number, number] {
  const [x = 50, y = 50] = position.split(/\s+/).map((part) => parseFloat(part));
  return [Number.isFinite(x) ? x / 100 : 0.5, Number.isFinite(y) ? y / 100 : 0.5];
}
