import type { Metadata, Viewport } from "next";
import { Atkinson_Hyperlegible, Eczar, Lexend, Mukta, Rozha_One } from "next/font/google";
import "./globals.css";
import ClientProviders from "@/components/providers/ClientProviders";

// Both faces come from Indian foundries (Rosetta / Ek Type) and were drawn
// alongside Indic scripts — the subject's own type tradition, not a default.
const eczar = Eczar({
  subsets: ["latin"],
  variable: "--font-eczar",
  display: "swap",
  weight: ["400", "500", "600", "700", "800"],
});

const mukta = Mukta({
  subsets: ["latin"],
  variable: "--font-mukta",
  display: "swap",
  weight: ["400", "500", "600", "700", "800"],
});

// Title face for the big lockups. Indian Type Foundry, drawn with Devanagari.
const rozha = Rozha_One({
  subsets: ["latin"],
  variable: "--font-rozha",
  display: "swap",
  weight: "400",
});

// Reading aids chosen in the reader's settings: fetched only when picked.
const atkinson = Atkinson_Hyperlegible({
  subsets: ["latin"],
  variable: "--font-atkinson",
  display: "swap",
  weight: ["400", "700"],
  preload: false,
});

const lexend = Lexend({
  subsets: ["latin"],
  variable: "--font-lexend",
  display: "swap",
  preload: false,
});

export const metadata: Metadata = {
  title: { default: "Indian Empires Story Book", template: "%s | Indian Empires" },
  description:
    "Illustrated historical fiction set across 2,000 years of India's empires, written for young readers.",
  keywords: [
    "Indian history",
    "historical fiction",
    "Chola empire",
    "Maurya empire",
    "Mughal empire",
    "stories for children",
    "stories for young readers",
  ],
  openGraph: {
    title: "Indian Empires Story Book",
    description:
      "Illustrated historical fiction set across 2,000 years of India's empires, written for young readers.",
    url: "https://indianempiresbook.com",
    siteName: "Indian Empires Story Book",
    locale: "en_IN",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "Indian Empires Story Book",
    description: "Illustrated stories from 2,000 years of India's empires.",
  },
  icons: {
    icon: "/icon.svg",
    shortcut: "/icon.svg",
    apple: "/apple-icon.png",
  },
  alternates: { canonical: "https://indianempiresbook.com" },
};

// Runs before the first paint, so a light page never flashes dark. Written out
// here because it must not wait for the bundle; stores/themeStore.ts takes over.
const SET_THEME = `(function(){var d=document.documentElement,t;try{t=localStorage.getItem("indian-empires-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";d.dataset.theme=t})()`;

export const viewport: Viewport = {
  themeColor: "#0B0F2B",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en-IN"
      suppressHydrationWarning
      className={`${eczar.variable} ${mukta.variable} ${rozha.variable} ${atkinson.variable} ${lexend.variable}`}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: SET_THEME }} />
      </head>
      <body className="min-h-screen antialiased flex flex-col bg-limewash text-ink font-sans">
        <ClientProviders>{children}</ClientProviders>
      </body>
    </html>
  );
}
