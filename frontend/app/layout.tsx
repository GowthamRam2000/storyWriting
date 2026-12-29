import type { Metadata, Viewport } from "next";
import { Atkinson_Hyperlegible, Eczar, Lexend, Mukta, Mukta_Malar, Noto_Serif_Tamil, Rozha_One } from "next/font/google";
import "./globals.css";
import { HOME_TITLE, SITE_LINE, SITE_URL } from "@/lib/site";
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

// Tamil, for readers who choose it: fetched only when its letters are on the page.
// Mukta Malar is Mukta's own Tamil; the serif stands in for Eczar and Rozha One.
const muktaMalar = Mukta_Malar({
  subsets: ["tamil"],
  variable: "--font-mukta-malar",
  display: "swap",
  weight: ["400", "500", "600", "700"],
  preload: false,
});

const serifTamil = Noto_Serif_Tamil({
  subsets: ["tamil"],
  variable: "--font-serif-tamil",
  display: "swap",
  preload: false,
});

export const metadata: Metadata = {
  metadataBase: SITE_URL ?? undefined,
  title: { default: HOME_TITLE, template: "%s | Tales of Indian Empires" },
  description: SITE_LINE,
  keywords: [
    "Indian history",
    "historical fiction",
    "Chola empire",
    "Maurya empire",
    "Mughal empire",
    "stories for all ages",
    "illustrated stories",
  ],
  icons: {
    icon: "/icon.svg",
    shortcut: "/icon.svg",
    apple: "/apple-icon.png",
  },
};

// Runs before the first paint, so a light page never flashes dark and Tamil gets
// its own type. Written out here because it must not wait for the bundle;
// stores/themeStore.ts and stores/languageStore.ts take over.
const SET_THEME = `(function(){var d=document.documentElement,t;try{t=localStorage.getItem("indian-empires-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";d.dataset.theme=t;try{if(localStorage.getItem("indian-empires-language")==="ta")d.lang="ta"}catch(e){}})()`;

export const viewport: Viewport = {
  themeColor: "#0B0F2B",
  viewportFit: "cover",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en-IN"
      suppressHydrationWarning
      className={`${eczar.variable} ${mukta.variable} ${rozha.variable} ${atkinson.variable} ${lexend.variable} ${muktaMalar.variable} ${serifTamil.variable}`}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: SET_THEME }} />
      </head>
      <body className="min-h-screen phone:min-h-svh antialiased flex flex-col bg-limewash text-ink font-sans">
        <ClientProviders>{children}</ClientProviders>
      </body>
    </html>
  );
}
