import DisclaimerContent from "@/components/legal/DisclaimerContent";

export const metadata = { title: "Disclaimer" };

export default function DisclaimerPage() {
  return (
    <main className="min-h-screen bg-parchment">
      <div className="max-w-3xl mx-auto px-6 py-16">
        <h1 className="font-serif text-4xl font-bold text-indiaNavy mb-8">Disclaimer</h1>
        <DisclaimerContent />
      </div>
    </main>
  );
}
