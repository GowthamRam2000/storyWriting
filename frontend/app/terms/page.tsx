import TermsContent from "@/components/legal/TermsContent";

export const metadata = { title: "Terms & Conditions" };

export default function TermsPage() {
  return (
    <main className="min-h-screen bg-parchment">
      <div className="max-w-3xl mx-auto px-6 py-16">
        <h1 className="font-serif text-4xl font-bold text-indiaNavy mb-8">Terms & Conditions</h1>
        <TermsContent />
      </div>
    </main>
  );
}
