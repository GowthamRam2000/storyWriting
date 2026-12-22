import type { TocSection } from "@/components/legal/TableOfContents";

export const DISCLAIMER_UPDATED = "22 December 2026";

export const DISCLAIMER_SECTIONS: TocSection[] = [
  { id: "fiction", title: "1. These stories are fiction" },
  { id: "how-made", title: "2. How they are made" },
  { id: "not-history", title: "3. Not a history book" },
  { id: "respect", title: "4. Religion, community and region" },
  { id: "pictures-maps", title: "5. Pictures and maps" },
  { id: "parents", title: "6. For parents and teachers" },
  { id: "owl", title: "7. The owl can be wrong" },
  { id: "independent", title: "8. An independent project" },
  { id: "responsibility", title: "9. Responsibility" },
  { id: "tell-me", title: "10. Found a mistake?" },
];

export default function DisclaimerContent() {
  return (
    <>

      <h2 id="fiction">1. These stories are fiction</h2>
      <p>
        Every story here is a <strong>work of historical fiction made with artificial intelligence</strong>. The empires, and many of the rulers, places and customs, are real. Most of the people you meet, what they say, and much of what happens are imagined.
      </p>
      <p>
        Apart from well-known historical figures, any likeness to a real person, living or dead, or to a real family, business or group, is a coincidence. When a real historical figure appears, their words, thoughts and private actions are invented unless a history book says otherwise.
      </p>

      <h2 id="how-made">2. How they are made</h2>
      <p>
        AI models draft the stories and pictures. I direct them, use automated checks and AI reviewers to look for mistakes, and decide what is published. Mistakes still get through. A story can mix up dates, clothes, places or customs, or sound more certain than historians are.
      </p>

      <h2 id="not-history">3. Not a history book</h2>
      <p>
        Please don&apos;t use the stories, or the owl&apos;s answers, as a source for homework, exams, research, journalism, or any legal, religious, genealogical or political claim. For facts, go to history books, museums, libraries and teachers.
      </p>

      <h2 id="respect">4. Religion, community and region</h2>
      <p>
        The stories are meant with respect for every faith, caste, community, language and region. They don&apos;t set out to praise, blame or judge any of them, and a character&apos;s views are the character&apos;s own. Past societies held beliefs and did things that would be wrong today, and showing them is not approving of them.
      </p>
      <p>
        No story is an account of any religion&apos;s teachings or of any community&apos;s true origins. If something here hurts you, please tell me. I will take it seriously.
      </p>

      <h2 id="pictures-maps">5. Pictures and maps</h2>
      <p>
        Pictures of people, buildings and objects are imagined by AI. They are not photographs, portraits or records of how anything looked.
      </p>
      <p>
        <strong>The maps are artwork.</strong> They are not to scale. They do not show the present-day borders of India or any other country, and they are not a statement about any border or territory. For India&apos;s official boundaries, see the Survey of India.
      </p>

      <h2 id="parents">6. For parents and teachers</h2>
      <p>
        The stories are for all ages, though most suit readers from about 10 upwards. Some include war, death, loss, punishment, hunger or unfair treatment, told without graphic detail. Children differ, so please look at a story first if you are unsure. You are the best judge of what suits a child in your care.
      </p>

      <h2 id="owl">7. The owl can be wrong</h2>
      <p>
        Pranzita, the owl, is an AI. Its answers are written on the spot and nobody checks them first. Treat them as a starting point, and never as medical, legal, financial, safety or religious advice.
      </p>

      <h2 id="independent">8. An independent project</h2>
      <p>
        This is one person&apos;s personal project. It is not connected with, paid for or approved by any government, archaeological body, museum, school board, religious institution, royal family or political party. Names of other organisations and products belong to their owners.
      </p>

      <h2 id="responsibility">9. Responsibility</h2>
      <p>
        The site is free and offered as it is. How far I am responsible for it is set out in the <a href="/terms/#liability">Terms</a>, which this page is part of.
      </p>

      <h2 id="tell-me">10. Found a mistake?</h2>
      <p>
        Write to <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a> with the story title and what is wrong. I will reply within 48 hours, and correct or remove a story where that is the right thing to do.
      </p>
    </>
  );
}
