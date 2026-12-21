import Link from "next/link";
import { BrandMark } from "@/components/brand/BrandMark";

const LINK_GROUPS = [
  {
    heading: "Read",
    links: [
      { href: "/empires/", label: "The library" },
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
  return (
    <footer className="on-dark w-full border-t border-line bg-indigo-night text-on-dark">
      <div className="page-shell px-4 py-12 sm:px-6 md:py-16">
        <div className="grid gap-10 sm:grid-cols-2 md:grid-cols-[1.4fr_1fr_1fr_1fr]">
          <div className="max-w-sm">
            <Link href="/" className="inline-flex min-h-11 items-center gap-3 rounded-lg">
              <BrandMark className="size-9" />
              <span className="font-display text-[1.375rem] font-bold">Indian Empires</span>
            </Link>
            <p className="mt-3 text-[0.95rem] leading-relaxed text-on-dark-soft">
              Illustrated stories set across two thousand years of India, written for young readers.
            </p>
          </div>

          {LINK_GROUPS.map((group) => (
            <nav key={group.heading} aria-label={group.heading}>
              <h2 className="font-sans text-sm font-semibold text-ink-faint">{group.heading}</h2>
              <ul className="mt-2">
                {group.links.map((link) => (
                  <li key={link.href}>
                    <Link href={link.href} className="inline-flex min-h-11 items-center rounded text-[0.95rem] text-on-dark-soft transition-colors hover:text-on-dark">
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          ))}

          <div>
            <h2 className="font-sans text-sm font-semibold text-ink-faint">Write to us</h2>
            <a
              href="mailto:gowthamm161@gmail.com"
              className="mt-2 inline-flex min-h-11 items-center break-all rounded text-[0.95rem] text-on-dark-soft transition-colors hover:text-on-dark"
            >
              gowthamm161@gmail.com
            </a>
          </div>
        </div>

        <p className="mt-10 border-t border-white/10 pt-6 text-sm text-ink-faint">
          © {new Date().getFullYear()} Indian Empires Story Book. The stories are fiction set in real history.
        </p>
      </div>
    </footer>
  );
}
