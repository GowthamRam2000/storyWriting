import type { TocSection } from "@/components/legal/TableOfContents";

export const PRIVACY_UPDATED = "24 December 2026";

export const PRIVACY_SECTIONS: TocSection[] = [
  { id: "short-version", title: "1. The short version" },
  { id: "who", title: "2. Who is responsible" },
  { id: "reading", title: "3. If you only read" },
  { id: "account", title: "4. If you open an account" },
  { id: "owl", title: "5. If you ask the owl a question" },
  { id: "not-collected", title: "6. What I don't do" },
  { id: "why", title: "7. Why I use it" },
  { id: "sharing", title: "8. Who receives it" },
  { id: "where", title: "9. Where it is kept" },
  { id: "how-long", title: "10. How long it is kept" },
  { id: "children", title: "11. Children" },
  { id: "rights", title: "12. Your rights" },
  { id: "security", title: "13. Keeping it safe" },
  { id: "regions", title: "14. If you live outside India" },
  { id: "changes", title: "15. Changes" },
  { id: "contact", title: "16. Contact and complaints" },
];

export default function PrivacyContent() {
  return (
    <>

      <h2 id="short-version">1. The short version</h2>
      <ul>
        <li>
          <strong>Reading needs no account.</strong>{" "}Your page, bookmarks and settings stay on your own device.
        </li>
        <li>
          There are no adverts, no tracking and no analytics, and I never sell data.
        </li>
        <li>
          Accounts are for adults. They hold a name, an email address, your agreement to the terms, and your questions to the owl.
        </li>
        <li>
          Questions are answered by Sarvam AI. Account data is stored by Google in the United States.
        </li>
        <li>
          You can delete your account and everything in it from <a href="/profile/#account">your profile</a>.
        </li>
      </ul>

      <h2 id="who">2. Who is responsible</h2>
      <p>
        Gowtham Ram M, an independent developer in Chennai, Tamil Nadu, India, decides how personal data is used here. Indian law calls this the “Data Fiduciary”, and calls you the “Data Principal”. “I”, “me” and “we” mean Gowtham Ram M. For any question about your data, write to <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>.
      </p>

      <h2 id="reading">3. If you only read</h2>
      <p>
        I don&apos;t ask who you are. Your browser keeps these on your device, and they are not sent to me:
      </p>
      <ul>
        <li>
          the stories you have opened and the page you reached;
        </li>
        <li>
          your bookmarks and badges;
        </li>
        <li>
          your text size, colours, reading aids and other settings;
        </li>
        <li>
          a note that you have seen the notice about fiction.
        </li>
      </ul>
      <p>
        If you answer the age question and are too young for an account, your browser remembers that until you close it. Your date of birth is not kept or sent anywhere.
      </p>
      <p>
        Like every website, the servers record technical details of each request: your internet (IP) address, the page asked for, the time and your type of browser. I use these only to keep the site working and to stop abuse, such as limiting how fast one visitor can copy stories. The logs are deleted after 30 days.
      </p>

      <h2 id="account">4. If you open an account</h2>
      <p>I keep:</p>
      <ul>
        <li>
          the name you choose, if any, and your email address;
        </li>
        <li>
          your sign-in details, handled by Google&apos;s Firebase service. I never see your password. If you sign in with Google, I receive your name, email address and profile picture link;
        </li>
        <li>
          a record that you said you are 18 or older and agreed to the terms, with the date and version;
        </li>
        <li>
          how many questions you have asked each day.
        </li>
      </ul>
      <p>
        Firebase also records IP addresses and browser types when you sign in, to stop break-ins.
      </p>

      <h2 id="owl">5. If you ask the owl a question</h2>
      <p>
        Your question, the part of the story you are reading, and the recent conversation about that story are sent to <strong>Sarvam AI</strong>, an Indian company, which writes the answer. I send a scrambled code in place of your name and email. Please don&apos;t put personal details in a question. Sarvam AI handles what it receives under <a href="https://www.sarvam.ai/privacy-policy" target="_blank" rel="noopener">its own privacy policy</a>.
      </p>
      <p>
        I keep up to the last 20 messages for each story, so the owl can follow the conversation. A copy is kept on your device too. The bin button in the owl&apos;s window deletes both.
      </p>
      <p>
        If you use the microphone or “Listen”, your browser or device does the work, and may send sound or text to its maker, such as Google or Apple. I don&apos;t receive or store recordings.
      </p>

      <h2 id="not-collected">6. What I don&apos;t do</h2>
      <ul>
        <li>
          No advertising, and no profiling of anyone, child or adult.
        </li>
        <li>
          No analytics or tracking cookies. The site uses only the storage it needs to work.
        </li>
        <li>
          No selling or renting of personal data, and no sharing it for anyone else&apos;s marketing.
        </li>
        <li>
          No using your questions to train AI models of my own.
        </li>
        <li>
          No automated decisions that affect your legal rights.
        </li>
      </ul>

      <h2 id="why">7. Why I use it</h2>
      <p>
        I use personal data only for these reasons. The law calls for a “legal basis” in some countries, so that is given too.
      </p>
      <ul>
        <li>
          <strong>To run your account and answer your questions:</strong>{" "}your consent, and our agreement.
        </li>
        <li>
          <strong>To keep the site safe and working,</strong>{" "}including limits and logs: my legitimate interest in protecting it, and duties under the law.
        </li>
        <li>
          <strong>To answer you and handle complaints:</strong>{" "}your request, and duties under the law.
        </li>
      </ul>
      <p>
        You can withdraw consent at any time, as easily as you gave it, by deleting your account. Reading stays open to you, but the owl will stop, because it can&apos;t work without this data. That does not undo what was done before.
      </p>

      <h2 id="sharing">8. Who receives it</h2>
      <ul>
        <li>
          <strong>Google</strong>{" "}(Firebase and Google Cloud) stores account data, runs the sign-in and hosts the site.
        </li>
        <li>
          <strong>Sarvam AI</strong>{" "}receives questions to the owl, as described above.
        </li>
        <li>
          <strong>Courts, police or regulators,</strong>{" "}only where the law requires it.
        </li>
      </ul>
      <p>
        Nobody else. If someone else ever takes over the site, I will tell account holders first and this policy will still protect the data they gave.
      </p>

      <h2 id="where">9. Where it is kept</h2>
      <p>
        The website runs on Google&apos;s servers in Mumbai, India. <strong>Accounts, agreement records and conversations with the owl are stored in the United States.</strong>{" "}Google protects them under its data processing terms. Indian law allows this unless the government restricts it, and I will follow any restriction it makes. Privacy law there may differ from the law where you live.
      </p>

      <h2 id="how-long">10. How long it is kept</h2>
      <ul>
        <li>
          <strong>Account, agreement record, question counts and conversations:</strong>{" "}until you delete them or your account.
        </li>
        <li>
          <strong>Sign-in details after deletion:</strong>{" "}Google clears them from its systems and backups within 180 days.
        </li>
        <li>
          <strong>Server logs:</strong>{" "}30 days.
        </li>
        <li>
          <strong>Emails you send me:</strong>{" "}for as long as needed to deal with them.
        </li>
        <li>
          <strong>What is on your device:</strong>{" "}until you clear this site&apos;s data in your browser.
        </li>
      </ul>
      <p>
        I may keep something longer only where the law requires it, or where I need it for a complaint, a security problem or a legal claim. New Indian rules, due to apply from May 2027, will require some records to be kept for at least a year. I will update this page before they do.
      </p>

      <h2 id="children">11. Children</h2>
      <p>
        The stories are for readers of all ages, and children read them too, so the site is built to work <strong>without collecting children&apos;s names, emails or questions</strong>. Under-18s can read everything but can&apos;t open an account or use the owl. Technical logs are the only data a child&apos;s visit leaves with me, and they are used only to run and protect the site.
      </p>
      <p>
        The age question comes before any other. It relies on an honest answer, so parents, please don&apos;t help a child get past it. If a child has opened an account anyway, a parent or guardian can write to <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>{" "}to see or delete its data. If I learn of one myself, I will delete it.
      </p>

      <h2 id="rights">12. Your rights</h2>
      <p>
        Wherever you live, you can ask me to:
      </p>
      <ul>
        <li>
          tell you what data I hold about you and give you a copy;
        </li>
        <li>
          correct or complete it;
        </li>
        <li>
          delete it;
        </li>
        <li>
          stop using it, or withdraw your consent;
        </li>
        <li>
          deal with a complaint;
        </li>
        <li>
          accept a person you name to use these rights if you die or can no longer do so.
        </li>
      </ul>
      <p>
        You can delete your account yourself from <a href="/profile/#account">your profile</a>. For the rest, email <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>{" "}from the address on your account. If you can&apos;t use that address, tell me the name and email on the account, and I may ask for enough to be sure it is you. I aim to acknowledge you within 24 hours and finish within 30 days, and never later than the law allows. It is free.
      </p>

      <h2 id="security">13. Keeping it safe</h2>
      <p>
        Data is encrypted while it travels and while it is stored, each account can reach only its own records, and the owl and site have limits to slow abuse. No system is perfectly safe, and I can&apos;t promise that this one is. Please use a password you use nowhere else. If a breach affects your personal data, I will tell you and the authorities as the law requires, and say what happened and what you can do.
      </p>

      <h2 id="regions">14. If you live outside India</h2>
      <p>
        The site is run from India and is not aimed at other countries, but I give everyone the rights in section 12. Wherever you live, your account data goes to India and the United States, as section 9 explains.
      </p>
      <p>
        <strong>European Union, EEA, United Kingdom and Switzerland:</strong>{" "}you also have the right to object to or restrict use of your data, to receive it in a portable form, and to complain to your local data protection authority. Section 7 gives the legal basis for each use. You don&apos;t have to give me any data to read the stories.
      </p>
      <p>
        <strong>United States:</strong>{" "}I don&apos;t sell or share personal information as California law uses those words, and I won&apos;t treat you differently for using your rights. The site does not knowingly collect personal information from children under 13, apart from the technical logs described in section 3. Those are used only to run the site, find faults and block abuse, and never to contact, recognise or profile a child.
      </p>
      <p>
        <strong>Canada:</strong>{" "}opening an account is your consent to the uses described here, including storage outside Canada and outside Quebec, where courts and authorities may be able to ask for the data. You can also complain to the Privacy Commissioner of Canada or, in Quebec, to the Commission d&apos;accès à l&apos;information. I am the person in charge of personal information.
      </p>
      <p>
        <strong>Middle East:</strong>{" "}if the law of your country, such as that of the United Arab Emirates, Saudi Arabia or Qatar, gives you more rights over your data, you can use them by writing to me, and you can complain to your data protection authority. Please don&apos;t open an account if your country doesn&apos;t allow your data to be stored in India or the United States.
      </p>

      <h2 id="changes">15. Changes</h2>
      <p>
        The date at the top shows when this policy last changed. If I want to use account data in a new way, I will ask account holders for consent first. If a change matters to account holders, I will ask them to agree again before they next use the owl.
      </p>

      <h2 id="contact">16. Contact and complaints</h2>
      <p>
        <strong>Grievance Officer and data contact:</strong>{" "}Gowtham Ram M, Chennai, Tamil Nadu, India. Email <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>.
      </p>
      <p>
        Please write to me first, so I can put things right. I aim to acknowledge complaints within 24 hours and settle them within 30 days. If you are in India and are not satisfied, you can complain to the <strong>Data Protection Board of India</strong>{" "}once that right comes into force, which is due in May 2027.
      </p>
    </>
  );
}
