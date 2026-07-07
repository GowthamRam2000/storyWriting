import type { Metadata } from "next";
import { Noto_Serif, Noto_Sans, Kalam, Baloo_2 } from "next/font/google";
import "./globals.css";
import ClientProviders from "@/components/providers/ClientProviders";

const notoSerif = Noto_Serif({
  subsets: ["latin"],
  variable: "--font-noto-serif",
  display: "swap",
  weight: ["400", "500", "600", "700"],
});

const notoSans = Noto_Sans({
  subsets: ["latin"],
  variable: "--font-noto-sans",
  display: "swap",
  weight: ["400", "500", "600", "700"],
});

const kalam = Kalam({
  subsets: ["latin"],
  variable: "--font-kalam",
  display: "swap",
  weight: ["400", "700"],
});

const baloo2 = Baloo_2({
  subsets: ["latin"],
  variable: "--font-baloo",
  display: "swap",
  weight: ["400", "500", "600", "700", "800"],
});

export const metadata: Metadata = {
  title: { default: "Indian Empires Story Book", template: "%s | Indian Empires" },
  description:
    "AI-powered historical fiction stories celebrating India's greatest empires for young readers of all ages.",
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
      "Immerse yourself in the grandeur of India's greatest empires through beautifully crafted stories.",
    url: "https://indianempiresbook.com",
    siteName: "Indian Empires Story Book",
    locale: "en_IN",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "Indian Empires Story Book",
    description: "Discover India's greatest empires through stories.",
  },
  icons: {
    icon: "/icon.svg",
    shortcut: "/icon.svg",
  },
  alternates: { canonical: "https://indianempiresbook.com" },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en-IN"
      className={`${notoSerif.variable} ${notoSans.variable} ${kalam.variable} ${baloo2.variable} font-sans`}
    >
      <body className="min-h-screen antialiased flex flex-col bg-parchment">
        <ClientProviders>{children}</ClientProviders>
      </body>
    </html>
  );
}