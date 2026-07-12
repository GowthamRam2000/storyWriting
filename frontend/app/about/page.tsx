import AboutContent from "@/components/legal/AboutContent";

export const metadata = { title: "About Us" };

export default function AboutPage() {
  return (
    <main className="min-h-screen bg-cream">
      <div className="max-w-3xl mx-auto px-6 py-16">
        <h1 className="font-baloo text-4xl font-extrabold text-indiaNavy mb-3">About Us</h1>
        <p className="text-ink-soft text-sm sm:text-base mb-10">
          A safe, story-filled space for young readers to discover India&apos;s heritage.
        </p>
        <AboutContent />
      </div>
    </main>
  );
}
