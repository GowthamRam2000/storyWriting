import { ProsePage } from "@/components/legal/ProsePage";
import DisclaimerContent, { DISCLAIMER_SECTIONS, DISCLAIMER_UPDATED } from "@/components/legal/DisclaimerContent";

export const metadata = { title: "Disclaimer" };

export default function DisclaimerPage() {
  return (
    <ProsePage
      title="Disclaimer"
      description="Every story here is AI-generated historical fiction. This page explains what that means and what it doesn't."
      updated={DISCLAIMER_UPDATED}
      current="/disclaimer/"
      sections={DISCLAIMER_SECTIONS}
    >
      <DisclaimerContent />
    </ProsePage>
  );
}
