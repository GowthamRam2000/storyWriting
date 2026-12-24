import { ProsePage } from "@/components/legal/ProsePage";
import TermsContent, { TERMS_SECTIONS, TERMS_UPDATED } from "@/components/legal/TermsContent";

export const metadata = { title: "Terms & Conditions" };

export default function TermsPage() {
  return (
    <ProsePage
      title="Terms & Conditions"
      description="The rules for using Tales of Indian Empires, in plain words, for readers and their parents."
      updated={TERMS_UPDATED}
      current="/terms/"
      image="/images/capitals/mysore-kingdom.jpg"
      kicker="The fine print"
      sections={TERMS_SECTIONS}
    >
      <TermsContent />
    </ProsePage>
  );
}
