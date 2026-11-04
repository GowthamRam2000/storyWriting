import { ProsePage } from "@/components/legal/ProsePage";
import PrivacyContent, { PRIVACY_SECTIONS, PRIVACY_UPDATED } from "@/components/legal/PrivacyContent";

export const metadata = { title: "Privacy Policy" };

export default function PrivacyPage() {
  return (
    <ProsePage
      title="Privacy Policy"
      description="What personal data the site collects, why it needs it, and how you can ask for it to be corrected or deleted."
      updated={PRIVACY_UPDATED}
      current="/privacy/"
      sections={PRIVACY_SECTIONS}
    >
      <PrivacyContent />
    </ProsePage>
  );
}
