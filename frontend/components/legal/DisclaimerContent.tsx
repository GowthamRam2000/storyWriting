import Link from "next/link";
import type { TocSection } from "@/components/legal/TableOfContents";

export const DISCLAIMER_UPDATED = "July 2026";

export const DISCLAIMER_SECTIONS: TocSection[] = [
  { id: "ai-generated-fiction", title: "1. AI-Generated Fiction" },
  { id: "not-historical-fact", title: "2. Not Historical Fact" },
  { id: "neutrality", title: "3. Religious & Political Neutrality" },
  { id: "educational-doorway", title: "4. Educational Doorway Only" },
  { id: "ai-limitations", title: "5. AI Limitations & Hallucinations" },
  { id: "limitation-of-liability", title: "6. Limitation of Liability" },
  { id: "content-complaints", title: "7. Content Complaints" },
  { id: "related-policies", title: "8. Related Policies" },
];

export default function DisclaimerContent() {
  return (
    <>
      <h2 id="ai-generated-fiction">1. AI-Generated Fiction</h2>
      <p>
        All stories on Indian Empires Story Book are <strong>works of fiction</strong>{" "}created by
        artificial intelligence. They are inspired by historical periods, empires, and cultures, but
        characters, dialogues, events, and depictions are algorithmic outputs — not authored,
        fact-checked, or endorsed by historians.
      </p>

      <h2 id="not-historical-fact">2. Not Historical Fact</h2>
      <p>
        <strong>Do not treat any story as a factual account.</strong>{" "}The Platform does not claim
        historical accuracy, scholarly rigour, or completeness. Names, dates, battles, customs, and
        relationships may be invented, simplified, or anachronistic. Readers — especially young ones —
        should consult textbooks, museums, libraries, and trusted educational resources for accurate
        knowledge about India&apos;s past.
      </p>

      <h2 id="neutrality">3. Religious &amp; Political Neutrality</h2>
      <p>
        The Platform is <strong>religiously and politically neutral</strong>. Depiction of any empire,
        dynasty, ruler, religion, or cultural practice in a story does not constitute endorsement,
        criticism, or promotion. AI-generated portrayals are stochastic outputs and do not reflect the
        beliefs or opinions of the operator.
      </p>

      <h2 id="educational-doorway">4. Educational Doorway Only</h2>
      <p>
        These tales are designed to <strong>spark curiosity</strong>{" "}about India&apos;s heritage — not
        to replace formal education. Let them be a doorway into history, not the destination. Parents
        and teachers are encouraged to discuss stories with children and guide them toward authentic
        sources.
      </p>

      <h2 id="ai-limitations">5. AI Limitations &amp; Hallucinations</h2>
      <p>
        Stories are produced by third-party AI models. These models can produce inaccurate, inconsistent,
        or surprising content (&ldquo;hallucinations&rdquo;). The operator exercises no editorial control
        over individual AI outputs and makes no warranty as to their quality, appropriateness, or
        suitability for any particular reader.
      </p>

      <h2 id="limitation-of-liability">6. Limitation of Liability</h2>
      <p>
        To the maximum extent permitted by law, the operator disclaims liability for any reliance on
        story content, any offence or distress caused by fictional material, and any indirect or
        consequential damages. Full liability terms are set out in our{" "}
        <Link href="/terms/">Terms &amp; Conditions</Link>.
      </p>

      <h2 id="content-complaints">7. Content Complaints</h2>
      <p>
        If you believe any story contains objectionable, inaccurate, or harmful content, please contact
        our Grievance Officer:
      </p>
      <ul>
        <li><strong>Name:</strong>{" "}Gowtham Ram</li>
        <li><strong>Email:</strong> <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a></li>
        <li><strong>Subject line:</strong> <code>[Content Complaint] &lt;story title or empire&gt;</code></li>
      </ul>
      <p>
        Complaints are acknowledged within <strong>48 hours</strong>{" "}and addressed within{" "}
        <strong>30 days</strong>, in accordance with the IT Rules, 2021 (Intermediary Guidelines and
        Digital Media Ethics Code).
      </p>

      <h2 id="related-policies">8. Related Policies</h2>
      <ul>
        <li><Link href="/terms/">Terms &amp; Conditions</Link></li>
        <li><Link href="/privacy/">Privacy Policy</Link></li>
        <li><Link href="/about/">About Us</Link></li>
      </ul>
    </>
  );
}
