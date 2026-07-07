import PrivacyContent from "@/components/legal/PrivacyContent";

export const metadata = { title: "Privacy Policy" };

export default function PrivacyPage() {
  return (
    <main className="min-h-screen bg-parchment">
      <div className="max-w-3xl mx-auto px-6 py-16">
        <h1 className="font-serif text-4xl font-bold text-indiaNavy mb-8">Privacy Policy</h1>
        <PrivacyContent />
      </div>
    </main>
  );
}
