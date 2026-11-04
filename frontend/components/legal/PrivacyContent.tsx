import type { TocSection } from "@/components/legal/TableOfContents";

export const PRIVACY_UPDATED = "July 2026";

export const PRIVACY_SECTIONS: TocSection[] = [
  { id: "definitions", title: "1. Definitions" },
  { id: "data-fiduciary-legal-basis", title: "2. Data Fiduciary & Legal Basis" },
  { id: "personal-data-collected", title: "3. Personal Data Collected" },
  { id: "purpose-legality-of-processing", title: "4. Purpose & Legality of Processing" },
  { id: "parental-consent-option-2", title: "5. Parental Consent (Option 2 — DPDP Rules, 2025)" },
  { id: "data-principal-rights", title: "6. Data Principal Rights under DPDP Act, 2023" },
  { id: "data-retention-deletion", title: "7. Data Retention & Deletion" },
  { id: "data-storage-security", title: "8. Data Storage, Security & Third-Party Processors" },
  { id: "cross-border-data-transfers", title: "9. Cross-Border Data Transfers" },
  { id: "cookies-tracking-technologies", title: "10. Cookies & Tracking Technologies" },
  { id: "ai-data-processing-disclosure", title: "11. AI Data Processing Disclosure" },
  { id: "limitation-of-liability", title: "12. Limitation of Liability" },
  { id: "grievance-officer", title: "13. Grievance Officer" },
  { id: "changes-to-this-policy", title: "14. Changes to this Policy" },
  { id: "contact", title: "15. Contact" },
];

export default function PrivacyContent() {
  return (
    <>
      <h2 id="definitions">1. Definitions</h2>
      <ul>
        <li><strong>&ldquo;Data Fiduciary&rdquo;</strong>{" "}means the Developer (Gowtham Ram M), the sole proprietor operating this Platform.</li>
        <li><strong>&ldquo;Data Principal&rdquo;</strong>{" "}means the User whose personal data is processed.</li>
        <li><strong>&ldquo;Personal Data&rdquo;</strong>{" "}means any data about an individual who is identifiable by or in relation to such data.</li>
        <li><strong>&ldquo;Processing&rdquo;</strong>{" "}means any operation performed on Personal Data.</li>
        <li><strong>&ldquo;Third-Party Processor&rdquo;</strong>{" "}means Google Firebase and other service providers engaged by the Developer.</li>
      </ul>

      <h2 id="data-fiduciary-legal-basis">2. Data Fiduciary & Legal Basis</h2>
      <p>
        The Developer acts as the <strong>Data Fiduciary</strong>{" "}under the <strong>Digital Personal Data Protection Act, 2023</strong>{" "}and the <strong>Digital Personal Data Protection Rules, 2025</strong>. All Personal Data is processed based on <strong>explicit consent</strong>{" "}obtained during registration, which the User affirms is given freely, with full knowledge, and for specific lawful purposes as required under Section 6 of the DPDP Act.
      </p>
      <p>
        The User acknowledges that the Developer is a <strong>sole individual developer</strong>{" "}and not a large corporate entity. Data protection measures are proportionate to the scale of operations and reliance on industry-standard third-party infrastructure.
      </p>

      <h2 id="personal-data-collected">3. Personal Data Collected</h2>
      <p>We collect and process the following categories of Personal Data:</p>
      <ul>
        <li><strong>Identity Data:</strong>{" "}display name, email address.</li>
        <li><strong>Authentication Data:</strong>{" "}password (hashed by Firebase), Firebase UID, authentication provider metadata.</li>
        <li><strong>Age &amp; Consent Data:</strong>{" "}self-declared age band; for users under 18 — parent/guardian name, parent/guardian email, recorded parental affirmation, consent timestamp, and consent version identifier.</li>
        <li><strong>Activity Data:</strong>{" "}reading progress, bookmarks, story completion status, session timestamps.</li>
        <li><strong>Q&amp;A Data:</strong>{" "}questions submitted through the in-story reader Q&amp;A feature and associated responses.</li>
        <li><strong>Technical Data:</strong>{" "}anonymized IP address, browser type, operating system, device category (via Firebase Analytics, where enabled).</li>
      </ul>
      <p>
        <strong>We do NOT collect:</strong>{" "}government IDs, payment information, precise geolocation, biometric data, or sensitive personal data as defined under the DPDP Act.
      </p>

      <h2 id="purpose-legality-of-processing">4. Purpose & Legality of Processing</h2>
      <p>Personal Data is processed strictly for the following lawful purposes:</p>
      <ul>
        <li>To create and maintain user accounts and authenticate access.</li>
        <li>To sync reading progress and bookmarks across devices.</li>
        <li>To fulfil parental-consent obligations for users under 18 under the DPDP Rules, 2025.</li>
        <li>To provide the in-story Q&amp;A feature and enforce daily usage limits.</li>
        <li>To send service-related communications (no marketing without separate opt-in).</li>
        <li>To generate anonymized aggregate analytics for Platform improvement.</li>
        <li>To comply with legal obligations and respond to lawful government requests.</li>
      </ul>
      <p>
        Data is <strong>not sold, rented, or traded</strong>{" "}to any third party for commercial purposes.
      </p>

      <h2 id="parental-consent-option-2">5. Parental Consent (Option 2 — DPDP Rules, 2025)</h2>
      <p>
        The Platform is designed for <strong>young readers</strong>. <strong>Accounts for users under 18 require a parent or guardian.</strong>{" "}During registration, users under 18 must:
      </p>
      <ul>
        <li>Declare their age band.</li>
        <li>Provide a parent or guardian&apos;s name and email address.</li>
        <li>Affirm that the parent or guardian has approved use of the Platform.</li>
      </ul>
      <p>
        This affirmation, along with a timestamp and consent version identifier, is recorded and stored as consent metadata. This constitutes <strong>pragmatic parental consent (Option 2)</strong>{" "}under the DPDP Rules, 2025.
      </p>
      <p>
        <strong>DigiLocker or Rule 10 identity-token verification is not yet implemented.</strong>{" "}Verifiable digital parental consent via DigiLocker or equivalent government-issued identity tokens is planned as a future enhancement. Until then, the Platform relies on the declarative consent process described above.
      </p>

      <h2 id="data-principal-rights">6. Data Principal Rights under DPDP Act, 2023</h2>
      <p>Subject to verification of identity and applicable exceptions under Section 12, 13, and 14 of the DPDP Act, every Data Principal has the right to:</p>
      <ul>
        <li><strong>Access:</strong>{" "}Obtain confirmation of processing and a summary of Personal Data held.</li>
        <li><strong>Correction & Erasure:</strong>{" "}Request rectification of inaccurate data or deletion of account data.</li>
        <li><strong>Grievance Redressal:</strong>{" "}Register a complaint with the Grievance Officer (detailed below).</li>
        <li><strong>Nomination:</strong>{" "}Nominate another individual to exercise rights in case of death or incapacity.</li>
      </ul>
      <p>
        <strong>Limitation:</strong>{" "}The Developer may refuse requests where identity cannot be verified, where the request is manifestly unfounded or excessive, or where compliance would require disproportionate effort given the Developer&apos;s status as an individual operator. The User agrees that the Developer&apos;s liability for any failure to fulfil a rights request is limited to the extent permitted under the Terms &amp; Conditions.
      </p>

      <h2 id="data-retention-deletion">7. Data Retention & Deletion</h2>
      <ul>
        <li>Personal Data is retained only as long as the User&apos;s account is active.</li>
        <li>Upon account deletion request, Personal Data is purged within <strong>30 days</strong>, except where retention is required by law or for the exercise/defence of legal claims.</li>
        <li>Anonymized analytics data may be retained indefinitely as it is no longer Personal Data.</li>
        <li>Backup systems may retain residual copies for up to 90 days after deletion.</li>
      </ul>

      <h2 id="data-storage-security">8. Data Storage, Security & Third-Party Processors</h2>
      <p>
        Personal Data is stored in <strong>Firebase Firestore</strong>{" "}and <strong>Google Cloud Storage</strong>{" "}(Google Cloud infrastructure). Firebase Authentication manages session cookies and identity tokens.
      </p>
      <p>
        The Developer relies on Google&apos;s security certifications and does not operate independent data centres. Industry-standard measures are applied: <strong>TLS encryption in transit</strong>, encryption at rest, Firebase Security Rules, and admin-only write access to production data.
      </p>
      <p>
        <strong>No warranty of absolute security is provided.</strong>{" "}The Developer shall not be liable for data breaches, leaks, or unauthorized access originating from third-party infrastructure failures, zero-day exploits, or force majeure events, to the maximum extent permitted by law.
      </p>

      <h2 id="cross-border-data-transfers">9. Cross-Border Data Transfers</h2>
      <p>
        While primary storage is in India, Google&apos;s global infrastructure may process or replicate data in other jurisdictions with adequacy decisions or standard contractual clauses. By using the Platform, the User expressly consents to such transfers as necessary for service delivery.
      </p>

      <h2 id="cookies-tracking-technologies">10. Cookies & Tracking Technologies</h2>
      <p>
        We use essential cookies for Firebase Authentication session management. Firebase Analytics may deploy anonymized usage tracking cookies. Users may disable analytics tracking through browser or device settings. No third-party advertising cookies are used.
      </p>

      <h2 id="ai-data-processing-disclosure">11. AI Data Processing Disclosure</h2>
      <p>
        Story content is generated by <strong>third-party artificial intelligence models</strong>. The Developer does <strong>not</strong>{" "}train AI models on User Personal Data. Reading history, bookmarks, and Q&amp;A interactions are used solely for internal sync, feature delivery, and usage limits — they are not fed into AI training datasets. AI models may produce inaccurate outputs (&ldquo;hallucinations&rdquo;); see our <a href="/disclaimer/">Disclaimer</a>.
      </p>

      <h2 id="limitation-of-liability">12. Limitation of Liability</h2>
      <p>
        <strong>To THE MAXIMUM EXTENT PERMITTED BY LAW</strong>, the Developer&apos;s aggregate liability for any claim arising from data protection or privacy matters shall not exceed <strong>INR 5,000 (Five Thousand Rupees)</strong>, fixed and non-negotiable, regardless of whether the Platform is used free of charge or otherwise. No User has paid or will be required to pay any fee for access; therefore, the liability cap is expressly fixed at INR 5,000 and shall not be reduced to zero by operation of any &ldquo;amount paid&rdquo; clause. The Developer shall not be liable for indirect, consequential, or punitive damages.
      </p>

      <h2 id="grievance-officer">13. Grievance Officer</h2>
      <p>
        <strong>Name:</strong>{" "}Gowtham Ram M<br />
        <strong>Email:</strong>{" "}gowthamm161@gmail.com<br />
        <strong>Address:</strong>{" "}Chennai, Tamil Nadu, India<br />
        <strong>Response Time:</strong>{" "}Acknowledgment within 48 hours; substantive resolution within 30 days.
      </p>
      <p>
        For complaints under the <strong>IT Rules, 2021</strong>{" "}(Intermediary Guidelines and Digital Media Ethics Code), contact the Grievance Officer at the email above. For content-related complaints, use the subject line: <code>[Content Complaint] &lt;story title or empire&gt;</code>. Unresolved grievances may be escalated to the Data Protection Board of India under the DPDP Act, 2023.
      </p>

      <h2 id="changes-to-this-policy">14. Changes to this Policy</h2>
      <p>
        The Developer may modify this Privacy Policy at any time. Material changes shall be notified by email or in-app notice. <strong>Continued use after changes constitutes binding acceptance.</strong>{" "}If the User does not agree, they must immediately cease using the Platform and request account deletion.
      </p>

      <h2 id="contact">15. Contact</h2>
      <p>
        For questions, data access requests, or complaints, email <strong>gowthamm161@gmail.com</strong>.
      </p>
    </>
  );
}
