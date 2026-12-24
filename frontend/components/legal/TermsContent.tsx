import type { TocSection } from "@/components/legal/TableOfContents";

export const TERMS_UPDATED = "24 December 2026";

export const TERMS_SECTIONS: TocSection[] = [
  { id: "who-we-are", title: "1. Who runs this site" },
  { id: "agreeing", title: "2. Agreeing to these terms" },
  { id: "fiction", title: "3. The stories are fiction" },
  { id: "accounts", title: "4. Accounts are for adults" },
  { id: "owl", title: "5. The owl is an AI" },
  { id: "allowed", title: "6. Who owns the work, and what you may do" },
  { id: "not-allowed", title: "7. What you may not do" },
  { id: "complaints", title: "8. Copyright and content complaints" },
  { id: "no-promises", title: "9. No promises about the site" },
  { id: "liability", title: "10. Limits on my responsibility" },
  { id: "misuse-costs", title: "11. If you cause me loss" },
  { id: "disputes", title: "12. Law and disputes" },
  { id: "regions", title: "13. If you live outside India" },
  { id: "changes", title: "14. Changes to these terms" },
  { id: "general", title: "15. Everything else" },
  { id: "contact", title: "16. Contact and grievances" },
];

export default function TermsContent() {
  return (
    <>

      <h2 id="who-we-are">1. Who runs this site</h2>
      <p>
        Tales of Indian Empires is made and run by <strong>Gowtham Ram M</strong>, one independent developer in Chennai, Tamil Nadu, India. In these terms, “I”, “me” and “we” mean Gowtham Ram M, and “the site” means this website, its stories, pictures and maps, and the question-answering owl.
      </p>
      <p>
        The site is a personal project. It is free, has no advertising and sells nothing.
      </p>

      <h2 id="agreeing">2. Agreeing to these terms</h2>
      <p>
        By using the site you agree to these terms, the <a href="/privacy/">Privacy Policy</a>{" "}and the <a href="/disclaimer/">Disclaimer</a>. If you open an account, you also agree by ticking the box when you sign up. If you don&apos;t agree, please don&apos;t use the site.
      </p>
      <p>
        I let you use the site free of charge in return for your keeping to these terms. This is an electronic record under the Information Technology Act, 2000. It is a binding agreement and needs no signature.
      </p>
      <p>
        <strong>If you are under 18,</strong>{" "}read with the permission of a parent or guardian. The adult who lets a child use the site agrees to these terms for that child, and decides whether the stories suit them.
      </p>

      <h2 id="fiction">3. The stories are fiction</h2>
      <p>
        The stories and pictures are <strong>historical fiction made with artificial intelligence</strong>. AI models draft them under my direction, and I choose, revise and publish them. They are set among real empires, but characters, conversations and events are often imagined and details can be wrong.
      </p>
      <p>
        Don&apos;t rely on them for schoolwork, exams, research, or any religious, legal or political purpose. The <a href="/disclaimer/">Disclaimer</a>{" "}explains this in full and is part of these terms.
      </p>

      <h2 id="accounts">4. Accounts are for adults</h2>
      <p>
        Anyone can read every story without an account. An account only adds the owl, and you must be <strong>18 or older</strong>{" "}to open one. When you do, you agree to:
      </p>
      <ul>
        <li>
          give your true age and an email address that belongs to you;
        </li>
        <li>
          keep your password to yourself, and tell me if you think someone else has used your account;
        </li>
        <li>
          have one account, and not open others to get around a limit.
        </li>
      </ul>
      <p>
        A parent may ask the owl questions together with their child, and is responsible for what is typed. If I learn that an account belongs to someone under 18, I will close it and delete its data. You can delete your own account at any time from your profile.
      </p>

      <h2 id="owl">5. The owl is an AI</h2>
      <p>
        Lolita, the owl, is a computer program. Its answers are written by an AI model run by Sarvam AI, and no person checks them before you see them. They can be wrong, out of date or incomplete, and they are not advice of any kind.
      </p>
      <p>
        Please don&apos;t type names, addresses, health details or anything else private. There is a daily limit for each account and another for the whole site, and I may change or switch off the owl at any time.
      </p>

      <h2 id="allowed">6. Who owns the work, and what you may do</h2>
      <p>
        I direct, select, revise, arrange and publish the stories, pictures, maps, owl and design of the site. They belong to me or are used with permission. As far as the law allows, they are protected by the <strong>Copyright Act, 1957</strong>, both one by one and as a collection, and by similar laws in other countries. The name “Tales of Indian Empires” and the logo are mine too. <strong>All rights are reserved,</strong>{" "}including my right to be named as the author and to object to distorted copies.
      </p>
      <p>
        These terms are also a contract. You agree to follow sections 6 and 7 even for a part of the work that a court finds copyright does not cover.
      </p>
      <p>
        I give you a personal, free permission to:
      </p>
      <ul>
        <li>
          read the stories, have them read aloud, and share links to them;
        </li>
        <li>
          show or read them to a class, family or library group, as long as nobody is charged;
        </li>
        <li>
          quote a short passage in a review, lesson or article, naming the site.
        </li>
      </ul>
      <p>
        I can withdraw this permission from anyone who breaks these terms. Nothing here stops fair dealing or any other use the law allows without permission. The site&apos;s source code is separate and has its own open-source licence, which does not cover the stories, pictures, maps, name or logo.
      </p>

      <h2 id="not-allowed">7. What you may not do</h2>
      <ul>
        <li>
          Copy, download in bulk, republish, translate, adapt, record, sell or print the stories or pictures without my written permission.
        </li>
        <li>
          Pass the work off as yours, remove my name or a notice, or use the site&apos;s name, logo or look in a way that suggests I made or approve of something.
        </li>
        <li>
          Copy the site or show it inside another website or app.
        </li>
        <li>
          <strong>Use any part of the site to train, test or build an AI system or a dataset.</strong>{" "}I expressly reserve all rights over text and data mining, including under Article 4 of the EU Directive on Copyright in the Digital Single Market.
        </li>
        <li>
          Use bots, scrapers or other automated tools on the site, except ordinary search engines that follow its robots.txt file.
        </li>
        <li>
          Get into accounts, data or systems you have no permission to use, or get around, or try to get around, the age question, daily limits, speed limits or security of the site.
        </li>
        <li>
          Try to make the owl produce harmful, hateful, sexual or illegal content, reveal its instructions, or do work unrelated to the stories.
        </li>
        <li>
          Edit a story, picture or answer, or take it out of context, so that it insults or stirs up hatred against any person, religion, caste, community or region, or present a story as true history.
        </li>
        <li>
          Break any law, harm anyone, or overload or damage the site.
        </li>
      </ul>
      <p>
        I may slow, block or close access for anyone who does these things, without notice where that is needed. Copying the work can be both a civil wrong and a crime under the Copyright Act, 1957. Taking data from a computer system, or damaging one, without permission can be the same under sections 43 and 66 of the Information Technology Act, 2000. I may go to court or to the police where the law allows.
      </p>

      <h2 id="complaints">8. Copyright and content complaints</h2>
      <p>
        If you think something here copies your work, is unlawful, is about you, or is hurtful, write to <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>{" "}with the subject “Content complaint”. Please include:
      </p>
      <ul>
        <li>
          the story title or link, and the exact words or picture;
        </li>
        <li>
          what is wrong and, if you can, a source;
        </li>
        <li>
          your name and how to reach you;
        </li>
        <li>
          for copyright, what your work is, and a statement that you own it or act for the owner and that what you say is true.
        </li>
      </ul>
      <p>
        I aim to acknowledge a complaint within 24 hours and decide it within 7 days, and sooner where the law asks for that. I may correct a story, add a note, or take it down while I look into it. Doing so is not an admission that the complaint is right. Orders from a court or an authorised government officer are followed within the time the law sets.
      </p>
      <p>
        Please don&apos;t send a complaint you know to be false. You may have to pay for the loss it causes.
      </p>

      <h2 id="no-promises">9. No promises about the site</h2>
      <p>
        The site is offered free, <strong>“as is” and “as available”</strong>. As far as the law allows, I make no promise, stated or implied, that it is accurate, complete, free of errors, always working, secure against every attack, or right for a particular purpose. I may change, pause or close the site, or remove a story, without notice.
      </p>
      <p>
        The site depends on services run by others, including Google and Sarvam AI, and links to other websites. I don&apos;t control them and am not responsible for them. I am also not responsible for copies of the stories or pictures that other people post, change or misuse elsewhere.
      </p>
      <p>
        I am not responsible for delay or failure caused by things outside my reasonable control, such as network or power failures, attacks, natural disasters, illness, or acts of a government or a supplier.
      </p>

      <h2 id="liability">10. Limits on my responsibility</h2>
      <p>
        You choose to use the site at your own risk. As far as the law allows, I am not liable, whether in contract, negligence or anything else, for:
      </p>
      <ul>
        <li>
          anything you do, or don&apos;t do, because of a story, picture, map or answer from the owl;
        </li>
        <li>
          mistakes of history, and offence or upset caused by fiction set in a violent and unequal past;
        </li>
        <li>
          lost data, bookmarks, time, profit, reputation or opportunity, or any indirect loss;
        </li>
        <li>
          faults, delays or outages, or the acts of other companies or users.
        </li>
      </ul>
      <p>
        If I am found liable despite this, my total responsibility to you for everything is limited to <strong>₹1,000 or the amount you paid to use the site, whichever is higher</strong>. The site is free, and these limits are part of what makes it possible for one person to offer it. They also protect anyone who helps me run it.
      </p>
      <p>
        <strong>Nothing here takes away rights the law says cannot be taken away.</strong>{" "}That includes liability for fraud, for death or injury caused by negligence, my duties under data protection law, and the rights of consumers.
      </p>

      <h2 id="misuse-costs">11. If you cause me loss</h2>
      <p>
        If you are an adult and you break these terms or the law in using the site, you agree to cover the reasonable losses and costs this causes me, including lawyers&apos; fees and claims made against me by others because of it. This does not cover loss that I caused, and it does not apply to children.
      </p>

      <h2 id="disputes">12. Law and disputes</h2>
      <p>
        Please write to me first. Most problems can be sorted out by email, and we both agree to try for 30 days before going to court. This does not stop either of us asking a court for an urgent order, going to the police, or complaining to a regulator, and it does not shorten any time limit the law gives you.
      </p>
      <p>
        Any claim is between you and me alone. As far as the law allows, you agree not to bring it as part of a group or class.
      </p>
      <p>
        These terms are governed by the laws of India, and the courts at Chennai, Tamil Nadu, have exclusive jurisdiction. If you are a consumer, in India or elsewhere, you keep any protection, and any right to use a consumer commission or your local courts, that the law does not allow a contract to remove.
      </p>

      <h2 id="regions">13. If you live outside India</h2>
      <p>
        The site is written and run in India and is not aimed at any other country. If you read it from elsewhere, you do so by your own choice and must follow the law where you are. If a story, a picture or the owl is not allowed there, please don&apos;t use it. Where your local law gives you a right that a contract can&apos;t remove, that law wins over these terms.
      </p>
      <p>
        <strong>United States:</strong>{" "}THE SITE IS PROVIDED WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE AND NON-INFRINGEMENT. As far as the law allows, you and I both give up the right to a jury trial and to take part in a class action against each other. Some states don&apos;t allow some of these limits, so they apply to you only as far as your state permits.
      </p>
      <p>
        <strong>Canada:</strong>{" "}the limits in these terms apply as far as the law of your province allows. If you are a consumer in Quebec, nothing here limits my responsibility for my own acts, makes you use a court outside Quebec, or stops you joining a class action.
      </p>
      <p>
        <strong>European Union, EEA, United Kingdom and Switzerland:</strong>{" "}consumers keep the protection of the law where they live and can use the courts there. Nothing here limits responsibility for harm caused on purpose or by gross negligence, or your right to join a collective action. The stories, the pictures and the owl&apos;s answers are made with AI, and are marked as such.
      </p>
      <p>
        <strong>Middle East,</strong>{" "}including the United Arab Emirates, Saudi Arabia, Qatar, Kuwait, Bahrain and Oman: the site respects all religions, and the customs, rulers and public order of every country. Its stories are fiction about India&apos;s past. They are not religious teaching or news, and are not a comment on any faith, state or ruler of today. If something here is not suitable where you live, please don&apos;t open or share it, and tell me.
      </p>

      <h2 id="changes">14. Changes to these terms</h2>
      <p>
        I may update these terms, and the date at the top shows when. If a change matters to account holders, I will ask you to agree again before you next use the owl. Other changes apply when they are published.
      </p>

      <h2 id="general">15. Everything else</h2>
      <p>
        If a court finds one part of these terms invalid, that part applies as far as the law allows and the rest still stands. If I don&apos;t enforce something straight away, I can still do so later. You can&apos;t pass your rights under these terms to someone else. I may pass mine to someone who takes over the site. Sections 3, 6 to 13 and 15 still apply after you stop using the site or close your account. These terms, the Privacy Policy and the Disclaimer are the whole agreement between us about the site. If a translation differs from the English text, the English text applies, unless the law says otherwise.
      </p>

      <h2 id="contact">16. Contact and grievances</h2>
      <p>
        <strong>Grievance Officer:</strong>{" "}Gowtham Ram M, Chennai, Tamil Nadu, India. Email <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>. I aim to acknowledge complaints within 24 hours and decide them within 7 days.
      </p>

    </>
  );
}
