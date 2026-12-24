import { ProsePage } from "@/components/legal/ProsePage";
import PrivacyContent, { PRIVACY_SECTIONS, PRIVACY_UPDATED } from "@/components/legal/PrivacyContent";

export const metadata = { title: "Privacy Policy" };

export default function PrivacyPage() {
  return (
    <ProsePage
      title="Privacy Policy"
      description="You can read without giving us your name. This page covers what the site keeps, why, and how to delete it."
      updated={PRIVACY_UPDATED}
      current="/privacy/"
      image="/images/capitals/pallava-empire.jpg"
      kicker="Your data"
      sections={PRIVACY_SECTIONS}
    >
      <PrivacyContent />
    </ProsePage>
  );
}
