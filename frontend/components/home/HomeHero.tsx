"use client";

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { buttonVariants } from "@/components/ui/button";

/**
 * The opening statement on the indigo band: headline and two routes in on the
 * left, the open palm-leaf manuscript under lamp-light on the right.
 */
export function HomeHero() {
  const [artFailed, setArtFailed] = useState(false);

  return (
    <div className="page-shell grid items-center gap-10 px-4 pt-12 pb-10 sm:px-6 sm:pt-16 md:pb-14 lg:min-h-[min(44rem,calc(100svh-4rem-6rem))] lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)] lg:gap-12 lg:pt-20 3xl:gap-20">
      <div className="max-w-[54rem]">
        <h1 className="text-display-1 text-on-dark">Two thousand years of India, told as stories.</h1>
        <p className="mt-6 max-w-[60ch] text-[1.125rem] leading-relaxed text-on-dark-soft sm:text-[1.2rem] 3xl:text-[1.3rem]">
          Illustrated historical fiction for young readers, across 18 empires from the Pandyas to the Sikh
          Empire. Each story is set in a real place and time, with characters you will not find in a
          textbook.
        </p>
        <div className="mt-8 flex flex-col gap-3 min-[400px]:flex-row min-[400px]:flex-wrap">
          <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg" })}>
            Browse the library
          </Link>
          <Link href="/about/" className={buttonVariants({ variant: "outline-dark", size: "lg" })}>
            How the stories are made
          </Link>
        </div>
      </div>

      <div className="relative mx-auto w-full max-w-[24rem] sm:max-w-[36rem] lg:mr-[-6%] lg:w-[112%] lg:max-w-[1100px] [@media(max-height:500px)_and_(max-width:1023px)]:max-w-[20rem]" aria-hidden>
        {/* Lamp-light: a warm pool on the indigo, turmeric at the heart fading through madder. */}
        <div className="pointer-events-none absolute inset-[-12%] rounded-full bg-[radial-gradient(closest-side,rgba(240,168,28,0.34),rgba(168,50,42,0.16)_55%,transparent_100%)] blur-2xl" />
        <div className="relative aspect-[3/2]">
          {artFailed ? null : (
            <Image
              src="/images/brand/palm-leaf-hero.webp"
              alt=""
              width={1800}
              height={1200}
              priority
              sizes="(min-width: 1800px) 48vw, (min-width: 1024px) 52vw, (min-width: 640px) 576px, 384px"
              className="size-full object-contain drop-shadow-[0_30px_40px_rgba(18,24,56,0.55)]"
              onError={() => setArtFailed(true)}
            />
          )}
        </div>
      </div>
    </div>
  );
}
