import { ProsePage } from "@/components/legal/ProsePage";
import DisclaimerContent, { DISCLAIMER_SECTIONS, DISCLAIMER_UPDATED } from "@/components/legal/DisclaimerContent";

export const metadata = { title: "Disclaimer" };

export default function DisclaimerPage() {
  return (
    <ProsePage
      title="Disclaimer"
      description="Every story here is historical fiction made with AI. This page explains what that means."
      updated={DISCLAIMER_UPDATED}
      current="/disclaimer/"
      image="/images/capitals/rashtrakuta-empire.jpg"
      kicker="Read this first"
      sections={DISCLAIMER_SECTIONS}
    >
      <DisclaimerContent />
    </ProsePage>
  );
}
