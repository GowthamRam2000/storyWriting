"use client";

import Link from "next/link";
import { BrandMark } from "@/components/brand/BrandMark";
import { useSay } from "@/stores/languageStore";

const LINK_GROUPS = [
  {
    heading: "Read",
    links: [
      { href: "/empires/", label: "The library" },
      { href: "/time/", label: "Travel through time" },
      { href: "/about/", label: "How the stories are made" },
    ],
  },
  {
    heading: "The fine print",
    links: [
      { href: "/disclaimer/", label: "Disclaimer" },
      { href: "/terms/", label: "Terms" },
      { href: "/privacy/", label: "Privacy" },
    ],
  },
];

export default function Footer() {
  const say = useSay();
  return (
    <footer className="phone:hidden on-dark w-full border-t border-line bg-indigo-night text-on-dark">
      <div className="page-shell px-4 py-12 sm:px-6 md:py-16">
        <div className="grid gap-10 sm:grid-cols-2 md:grid-cols-[1.4fr_1fr_1fr_1fr]">
          <div className="max-w-sm">
            <Link href="/" className="inline-flex min-h-11 items-center gap-3 rounded-lg">
              <BrandMark className="size-9" />
              <span className="font-display text-[1.375rem] font-bold">{say("Tales of Indian Empires")}</span>
            </Link>
            <p className="mt-3 text-[1.125rem] leading-relaxed text-on-dark">
              {say("Illustrated stories set across two and a half thousand years of India, for readers of all ages.")}
            </p>
          </div>

          {LINK_GROUPS.map((group) => (
            <nav key={group.heading} aria-label={say(group.heading)}>
              <h2 className="font-display text-[1.25rem] font-semibold text-on-dark">{say(group.heading)}</h2>
              <ul className="mt-2">
                {group.links.map((link) => (
                  <li key={link.href}>
                    <Link href={link.href} className="inline-flex min-h-11 items-center rounded text-[1.125rem] text-on-dark decoration-turmeric decoration-2 underline-offset-4 hover:underline">
                      {say(link.label)}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          ))}

          <div>
            <h2 className="font-display text-[1.25rem] font-semibold text-on-dark">{say("Write to us")}</h2>
            <a
              href="mailto:gowthamm161@gmail.com"
              className="mt-2 inline-flex min-h-11 items-center rounded text-[1.125rem] text-on-dark decoration-turmeric decoration-2 underline-offset-4 [overflow-wrap:anywhere] hover:underline"
            >
              gowthamm161@gmail.com
            </a>
          </div>
        </div>

        <p className="mt-10 border-t border-tint/10 pt-6 text-[1.0625rem] leading-relaxed text-on-dark-soft">
          {say("© {0} Gowtham Ram M, Tales of Indian Empires. All rights reserved. The stories and pictures are fiction made with AI, set in real history.", new Date().getFullYear())}
        </p>
      </div>
    </footer>
  );
}
