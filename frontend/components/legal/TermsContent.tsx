import type { TocSection } from "@/components/legal/TableOfContents";

export const TERMS_UPDATED = "July 2026";

export const TERMS_SECTIONS: TocSection[] = [
  { id: "definitions", title: "1. Definitions" },
  { id: "nature-of-the-platform", title: "2. Nature of the Platform & Absolute Disclaimer of Liability" },
  { id: "no-endorsement-of-views", title: "3. No Endorsement of Views" },
  { id: "user-eligibility-parental-consent", title: "4. User Eligibility & Parental Consent" },
  { id: "intellectual-property-limited-licence", title: "5. Intellectual Property & Limited Licence" },
  { id: "user-data-consent", title: "6. User-Generated Data and Consent to Processing" },
  { id: "ai-transparency", title: "7. AI Transparency" },
  { id: "third-party-services", title: "8. Third-Party Services & No Warranty" },
  { id: "limitation-of-liability-indemnification", title: "9. Limitation of Liability & Indemnification" },
  { id: "dispute-resolution-governing-law", title: "10. Dispute Resolution, Governing Law & Forum" },
  { id: "grievance-officer-contact", title: "11. Grievance Officer & Contact" },
  { id: "severability-entire-agreement", title: "12. Severability & Entire Agreement" },
  { id: "modifications", title: "13. Modifications" },
];

export default function TermsContent() {
  return (
    <>
      <h2 id="definitions">1. Definitions</h2>
      <ul>
        <li><strong>&ldquo;Platform&rdquo;</strong>{" "}means the Indian Empires Story Book website and all associated services.</li>
        <li><strong>&ldquo;Developer&rdquo;</strong>{" "}means Gowtham Ram M, the sole proprietor / individual developer operating this Platform.</li>
        <li><strong>&ldquo;User&rdquo;</strong>{" "}means any person who accesses, browses, or registers on the Platform.</li>
        <li><strong>&ldquo;Content&rdquo;</strong>{" "}means all text, stories, images, and materials displayed on the Platform.</li>
        <li><strong>&ldquo;Third-Party Services&rdquo;</strong>{" "}means Firebase, Google Cloud, and AI generation services.</li>
      </ul>

      <h2 id="nature-of-the-platform">2. Nature of the Platform & Absolute Disclaimer of Liability</h2>
      <p>
        <strong>ALL STORIES ARE AI-GENERATED WORKS OF FICTION.</strong>{" "}The Platform does not claim historical accuracy, factual correctness, or scholarly rigour. Characters, events, dialogues, and depictions are entirely algorithmic outputs created by artificial intelligence models.
      </p>
      <p>
        The Developer acts solely as a <strong>technical intermediary</strong>{" "}who operates the software pipeline. The Developer does not author, edit, endorse, fact-check, or guarantee any Content. The Developer exercises <strong>no editorial control</strong>{" "}over AI-generated outputs.
      </p>
      <p>
        <strong>TO THE MAXIMUM EXTENT PERMITTED BY LAW</strong>, the Developer disclaims all liability for:
      </p>
      <ul>
        <li>Any historical inaccuracies, anachronisms, or misrepresentations in stories.</li>
        <li>Any offence, distress, or emotional reaction caused by fictional Content.</li>
        <li>Any reliance placed by Users or third parties on Content as historical fact.</li>
        <li>Any indirect, consequential, exemplary, or punitive damages.</li>
        <li>Third-party AI service failures, hallucinations, or harmful outputs.</li>
      </ul>
      <p>
        The User expressly acknowledges that reliance on Content for academic, religious, political, or historical purposes is entirely at the User&apos;s own risk. See also our <a href="/disclaimer/">Disclaimer</a>.
      </p>

      <h2 id="no-endorsement-of-views">3. No Endorsement of Views</h2>
      <p>
        The Platform is religiously and politically neutral. Depiction of any empire, dynasty, ruler, religion, or cultural practice in a story does <strong>not</strong>{" "}constitute endorsement, criticism, or promotion by the Developer. AI-generated portrayals are stochastic outputs and do not reflect the Developer&apos;s beliefs.
      </p>

      <h2 id="user-eligibility-parental-consent">4. User Eligibility & Parental Consent</h2>
      <p>
        The Platform is designed for <strong>young readers</strong>. <strong>Accounts for users under 18 require a parent or guardian</strong>{" "}to provide consent during registration. By registering, the User (or their parent/guardian on their behalf) confirms legal capacity to enter into binding agreements under Indian law.
      </p>
      <p>
        For users under 18, the Platform implements <strong>pragmatic parental consent (Option 2 under the DPDP Rules, 2025)</strong>: the registering user declares their age band, provides a parent or guardian&apos;s name and email address, and affirms that the parent or guardian has approved use of the Platform. This affirmation, along with a timestamp and consent version identifier, is recorded at registration.
      </p>
      <p>
        <strong>DigiLocker or Rule 10 identity-token verification is not yet implemented</strong>{" "}on this Platform. Verifiable digital parental consent via DigiLocker or equivalent government-issued identity tokens is planned as a future enhancement. Until then, the Platform relies on the declarative consent process described above.
      </p>
      <p>
        The Developer reserves the right to suspend or terminate accounts of users who misrepresent age, provide false guardian information, or otherwise breach these Terms.
      </p>

      <h2 id="intellectual-property-limited-licence">5. Intellectual Property & Limited Licence</h2>
      <p>
        All software, code, UI/UX designs, and platform infrastructure are the exclusive property of the Developer. AI-generated stories and images are <strong>produced by third-party models</strong>; the Developer makes no proprietary claim to the underlying model weights or training data.
      </p>
      <p>
        The User is granted a <strong>revocable, non-exclusive, non-transferable, personal licence</strong>{" "}to read Content <strong>solely through the Platform interface</strong>. The User may not:
      </p>
      <ul>
        <li>Scrape, download, bulk-copy, or archive Content.</li>
        <li>Redistribute, publish, perform, or display Content publicly.</li>
        <li>Create derivative works, adaptations, or translations.</li>
        <li>Reverse-engineer the generation pipeline or API.</li>
        <li>Use automated tools (bots, scripts) to access the Platform.</li>
      </ul>
      <p>
        Breach of this clause entitles the Developer to immediate termination, injunctive relief, and statutory damages under the <strong>IT Act, 2000</strong>{" "}(Section 43, 66) and the <strong>Copyright Act, 1957</strong>.
      </p>

      <h2 id="user-data-consent">6. User-Generated Data and Consent to Processing</h2>
      <p>
        By registering, the User <strong>consents</strong>{" "}to the collection, processing, and storage of personal data as detailed in the Privacy Policy, including: name, email, password/authentication credentials, age band, parent/guardian name and email (for users under 18), consent metadata (affirmation, timestamp, consent version), reading progress, bookmarks, and story Q&amp;A interactions.
      </p>
      <p>
        This consent is obtained freely, with full knowledge, and for specific lawful purposes under the <strong>Digital Personal Data Protection Act, 2023</strong>{" "}and the <strong>Digital Personal Data Protection Rules, 2025</strong>.
      </p>
      <p>
        The User acknowledges that Firebase (Google) acts as a <strong>Data Processor</strong>{" "}and that data may be stored in India (asia-south1 / Mumbai) and other jurisdictions with adequate safeguards.
      </p>

      <h2 id="ai-transparency">7. AI Transparency</h2>
      <p>
        Story content is generated by <strong>third-party artificial intelligence models</strong>. The Developer does not train AI models on User personal data. AI models may produce inaccurate, inconsistent, or unexpected outputs (&ldquo;hallucinations&rdquo;). The Developer makes no warranty as to the accuracy, appropriateness, or suitability of AI-generated Content.
      </p>

      <h2 id="third-party-services">8. Third-Party Services & No Warranty</h2>
      <p>
        The Platform relies on Google Firebase (Auth, Firestore, Storage), Google Cloud, and AI generation APIs. The Developer provides <strong>no warranty</strong>{" "}as to the uptime, accuracy, or security of these third-party services. The Developer is <strong>not liable</strong>{" "}for service interruptions, data loss, or security breaches originating from third-party infrastructure.
      </p>
      <p>
        The Platform is provided <strong>&ldquo;AS IS&rdquo; and &ldquo;AS AVAILABLE&rdquo;</strong>{" "}without warranties of any kind, express or implied, including merchantability, fitness for purpose, or non-infringement.
      </p>

      <h2 id="limitation-of-liability-indemnification">9. Limitation of Liability & Indemnification</h2>
      <p>
        <strong>To the fullest extent permitted by Indian law:</strong>
      </p>
      <ul>
        <li>The Developer&apos;s total aggregate liability shall not exceed <strong>INR 5,000 (Five Thousand Rupees)</strong>, fixed and non-negotiable, regardless of whether the Platform is used free of charge or otherwise. No User has paid or will be required to pay any fee for access; therefore, the liability cap is expressly fixed at INR 5,000 and shall not be reduced to zero by operation of any &ldquo;amount paid&rdquo; clause.</li>
        <li>The Developer shall <strong>not</strong>{" "}be liable for any loss of profits, data, goodwill, or business interruption.</li>
        <li>The Developer shall <strong>not</strong>{" "}be liable for any delay or failure caused by events beyond reasonable control (force majeure).</li>
      </ul>
      <p>
        The User agrees to <strong>indemnify, defend, and hold harmless</strong>{" "}the Developer from any claim, loss, liability, or expense (including legal fees) arising from: (a) breach of these Terms, (b) misuse of the Platform, (c) violation of third-party rights, or (d) reliance on Content.
      </p>

      <h2 id="dispute-resolution-governing-law">10. Dispute Resolution, Governing Law & Forum</h2>
      <p>
        These Terms are governed by the laws of the <strong>Republic of India</strong>. Any dispute shall first be attempted to be resolved through <strong>good-faith negotiation</strong>{" "}for 30 days. If unresolved, the dispute shall be submitted to <strong>binding arbitration</strong>{" "}under the Arbitration and Conciliation Act, 1996, with a sole arbitrator appointed by the Developer. The seat of arbitration shall be <strong>Chennai, Tamil Nadu</strong>, and the language shall be English.
      </p>
      <p>
        Notwithstanding the above, the Developer retains the right to seek <strong>injunctive or equitable relief</strong>{" "}in any competent court. Subject to arbitration, the <strong>exclusive jurisdiction</strong>{" "}for all disputes shall be the courts at Chennai, Tamil Nadu.
      </p>

      <h2 id="grievance-officer-contact">11. Grievance Officer & Contact</h2>
      <p>
        <strong>Grievance Officer:</strong>{" "}Gowtham Ram M<br />
        <strong>Email:</strong>{" "}gowthamm161@gmail.com<br />
        <strong>Address:</strong>{" "}Chennai, Tamil Nadu, India<br />
        <strong>Response Time:</strong>{" "}Acknowledgment within 48 hours; resolution within 30 days.
      </p>
      <p>
        For complaints under the <strong>IT Rules, 2021</strong>{" "}(Intermediary Guidelines and Digital Media Ethics Code), contact the Grievance Officer at the email above. For content-related complaints, use the subject line: <code>[Content Complaint] &lt;story title or empire&gt;</code>.
      </p>

      <h2 id="severability-entire-agreement">12. Severability & Entire Agreement</h2>
      <p>
        If any provision is held invalid, the remainder shall continue in full force. These Terms constitute the entire agreement between the User and the Developer regarding the Platform, superseding all prior communications.
      </p>

      <h2 id="modifications">13. Modifications</h2>
      <p>
        The Developer may modify these Terms at any time. Material changes shall be notified by email or in-app notice. <strong>Continued use after changes constitutes binding acceptance.</strong>{" "}If the User does not agree, they must immediately cease using the Platform and request account deletion.
      </p>
    </>
  );
}
