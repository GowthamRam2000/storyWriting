import Image from "next/image";
import type { ReactNode } from "react";
import { empires } from "@/lib/empires";

interface AuthCardProps {
  title: string;
  subtitle: string;
  /** Empire whose painting fills the art side (`/images/empires/<id>.jpg`). */
  empireId: string;
  /** One line set beneath the painting. */
  line: string;
  /** Focal point for the 2:3 crop of a 16:9 painting. */
  objectPosition?: string;
  children: ReactNode;
  footer?: ReactNode;
}

/**
 * Sign-in and registration frame. At lg and up: an indigo band holding one
 * empire painting in a tall arch, the form on limewash beside it. Below lg the
 * form comes first, under a short strip of the same painting.
 */
export function AuthCard({ title, subtitle, empireId, line, objectPosition = "50% 50%", children, footer }: AuthCardProps) {
  const empire = empires.find((e) => e.id === empireId);
  const src = `/images/empires/${empireId}.jpg`;
  const name = empire?.name ?? "";

  return (
    <main className="grid min-h-[calc(100dvh-4rem)] lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] xl:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
      <aside className="on-dark relative hidden items-center justify-center overflow-hidden bg-indigo px-10 py-14 text-on-dark lg:flex xl:px-16">
        <figure className="flex w-full flex-col items-center">
          {/* Sized from the viewport height so the 2:3 arch stays above the fold,
              but never below 22vw so very wide screens still get large art. */}
          <div className="arch-tall relative aspect-[2/3] w-[min(100%,44rem,max(calc((100dvh-15rem)*0.6667),22vw))] min-w-[18rem] overflow-hidden bg-indigo-raised">
            <Image
              src={src}
              alt={name ? `Painting of the ${name}` : ""}
              fill
              priority
              sizes="(min-width: 1024px) 40vw, 1px"
              className="object-cover"
              style={{ objectPosition }}
            />
          </div>
          <figcaption className="mt-8 w-[min(100%,44rem,max(calc((100dvh-15rem)*0.6667),22vw))] min-w-[18rem]">
            <p className="font-display text-[1.45rem] font-medium leading-snug tracking-[-0.01em] text-on-dark 3xl:text-[1.75rem]">
              {line}
            </p>
            {name ? <p className="mt-2 text-[0.95rem] text-on-dark-soft">{name}</p> : null}
          </figcaption>
        </figure>
      </aside>

      <section className="flex justify-center px-4 py-8 sm:px-6 sm:py-12 lg:items-center lg:px-10 lg:py-16">
        <div className="w-full max-w-[28rem]">
          <div className="relative mb-8 h-[140px] overflow-hidden rounded-[var(--radius-card)] bg-indigo lg:hidden [@media(max-height:30rem)]:hidden">
            <Image
              src={src}
              alt=""
              fill
              priority
              sizes="(min-width: 1024px) 1px, (min-width: 640px) 28rem, 92vw"
              className="object-cover"
              style={{ objectPosition }}
            />
            <div className="absolute inset-0 bg-gradient-to-t from-indigo-night/85 via-indigo-night/20 to-transparent" />
            {name ? <p className="absolute bottom-3 left-4 text-sm font-semibold text-on-dark">{name}</p> : null}
          </div>

          <h1 className="text-display-3 text-ink">{title}</h1>
          <p className="mt-2 text-[1.0625rem] leading-relaxed text-ink-soft">{subtitle}</p>

          <div className="mt-8">{children}</div>

          {footer ? <div className="mt-8 border-t border-line pt-6 text-[0.95rem] text-ink-soft">{footer}</div> : null}
        </div>
      </section>
    </main>
  );
}

export default AuthCard;
