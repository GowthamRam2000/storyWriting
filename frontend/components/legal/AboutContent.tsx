"use client";

import Image from "next/image";
import Link from "next/link";
import { buttonVariants } from "@/components/ui/button";
import { ProsePage } from "@/components/legal/ProsePage";
import type { TocSection } from "@/components/legal/TableOfContents";
import { useLanguageStore, useSay } from "@/stores/languageStore";

const ABOUT_SECTIONS: TocSection[] = [
  { id: "why-this-exists", title: "Why this exists" },
  { id: "who-its-for", title: "Who it's for" },
  { id: "how-stories-are-made", title: "How stories are made" },
  { id: "who-built-this", title: "Who built this" },
  { id: "the-map", title: "The map" },
  { id: "important-information", title: "Important information" },
];

// Each step is described in docs/AI_COLLABORATION.md: an AI drafts from
// historical constraints, a second AI and deterministic gates push back, and a
// person keeps the publish decision.
const STEPS = [
  {
    title: "Drafted from a historical brief",
    body: "Each story starts from notes about a real empire: its period, its places, and the work and objects of everyday life. An AI model writes the draft from that brief.",
  },
  {
    title: "Challenged by an editor and automated checks",
    body: "A second AI model acts as a tough editor, hunting for contradictions, claims that sound more certain than the history allows, and endings that aren't earned. Automated quality checks catch repeated phrases and other common problems. Weak pages are repaired and checked again.",
  },
  {
    title: "Published only if it passes",
    body: "Stories that pass the checks go on the shelf; ones that fail are repaired or dropped rather than published because they read smoothly. The characters and many events are still imagined, so every story should be read as fiction.",
  },
];

const PAINTINGS = [
  { src: "/images/capitals/maurya-empire.jpg", tilt: "-rotate-[4deg] translate-y-6" },
  { src: "/images/capitals/chola-empire.jpg", tilt: "z-10 -translate-y-2" },
  { src: "/images/capitals/vijayanagara-empire.jpg", tilt: "rotate-[4deg] translate-y-6" },
];

/** Three empire paintings fanned like chapter cards on the right of the title band (lg and up). */
function AboutArt() {
  return (
    <div className="over-art hidden items-end lg:flex" aria-hidden>
      {PAINTINGS.map((p, i) => (
        <div
          key={p.src}
          className={`relative aspect-[16/10] w-44 shrink-0 overflow-hidden rounded-[0.875rem] bg-indigo-raised ring-1 ring-tint/15 xl:w-52 2xl:w-64 3xl:w-80 4xl:w-96 ${i > 0 ? "-ml-10 xl:-ml-12 2xl:-ml-14" : ""} ${p.tilt} ${i === 1 ? "shadow-select" : "shadow-float"}`}
        >
          <Image
            src={p.src}
            alt=""
            fill
            sizes="(min-width: 2400px) 384px, (min-width: 1800px) 320px, (min-width: 1536px) 256px, (min-width: 1280px) 208px, 176px"
            className="object-cover"
          />
          <div className="absolute inset-0 bg-[linear-gradient(180deg,transparent_50%,rgb(var(--shade)/0.55))]" />
        </div>
      ))}
    </div>
  );
}

/** The three-step sequence shown between the title band and the prose. */
function AboutSteps() {
  const say = useSay();
  return (
    <section aria-labelledby="steps-heading" className="border-b border-tint/10">
      <div className="page-shell px-4 py-12 sm:px-6 md:py-16">
        <h2 id="steps-heading" className="text-display-3 text-ink">
          {say("How a story reaches the shelf")}
        </h2>
        <ol className="mt-8 grid gap-5 md:grid-cols-3 lg:gap-6 2xl:gap-8">
          {STEPS.map((step, i) => (
            <li
              key={step.title}
              className="relative overflow-hidden rounded-[var(--radius-card)] border border-tint/10 light:border-line light:bg-paper light:bg-none bg-[linear-gradient(165deg,var(--color-indigo-raised),var(--color-paper))] p-6 lg:p-7 2xl:p-8"
            >
              {/* Oversized step numeral as a quiet watermark behind the card. */}
              <span
                className="pointer-events-none absolute -right-2 -top-6 font-title text-[7rem] leading-none text-tint/[0.04]"
                aria-hidden
              >
                {i + 1}
              </span>
              <span
                className="relative flex size-11 items-center justify-center rounded-full bg-turmeric font-display text-xl font-bold text-on-gold shadow-[0_8px_24px_-8px_rgba(255,182,39,0.6)]"
                aria-hidden
              >
                {i + 1}
              </span>
              <h3 className="relative mt-5 font-display text-[1.4rem] font-semibold leading-tight tracking-[-0.01em] text-ink">
                <span className="sr-only">{say("Step {0}:", i + 1)} </span>
                {say(step.title)}
              </h3>
              <p className="relative mt-3 max-w-[60ch] leading-relaxed text-ink-soft">{say(step.body)}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

/** Closing call to action, kept outside .legal-prose so its link styles don't apply. */
function AboutCta() {
  const say = useSay();
  return (
    <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg", className: "mt-10" })}>
      {say("Browse the library")}
    </Link>
  );
}

function InEnglish() {
  return (
    <>
      <h2 id="why-this-exists">Why this exists</h2>
      <p>
        Tales of Indian Empires is a warm place for readers of all ages to discover India&apos;s past
        through imaginative stories. History should feel alive — not like a textbook, but like an
        adventure waiting to unfold. The aim is simple: spark curiosity, build pride in India&apos;s
        heritage, and gently point readers toward real history books and trusted resources.
      </p>

      <h2 id="who-its-for">Who it&apos;s for</h2>
      <p>
        This site is for <strong>readers of all ages</strong>{" "}who love stories about kings, queens,
        warriors, and the empires that shaped India. You can read alone or as a family. Some
        stories include war, loss or unfair treatment, so look at one first if you are choosing for a child.
      </p>
      <p>
        <strong>You don&apos;t need an account to read.</strong>{" "}Every story is open, and your page and
        bookmarks stay on your own device. Accounts are only for adults who want to ask the owl
        questions, so the site never needs a child&apos;s name or email.
      </p>

      <h2 id="how-stories-are-made">How stories are made</h2>
      <p>
        Every story here is <strong>AI-generated fiction</strong>. Artificial intelligence weaves
        historical settings — empires, eras, and cultures — into stories for readers of all ages. The
        pictures are made with AI too.
      </p>
      <p>
        These tales are inspired by real historical periods, but characters, dialogues, and specific
        events are imagined to make reading fun. They are <strong>not factual accounts</strong>{" "}and
        should never replace proper history books or classroom learning. Think of them as a friendly
        doorway into India&apos;s magnificent past.
      </p>

      <h2 id="who-built-this">Who built this</h2>
      <p>
        <strong>Built by Gowtham Ram M</strong>, an independent developer based in Chennai, Tamil
        Nadu, India. This is a solo passion project — a tribute to the great empires that shaped a
        civilization of extraordinary depth.
      </p>
      <p>
        Questions, feedback, or concerns? Email{" "}
        <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a>. Messages go straight to me.
      </p>

      <h2 id="the-map">The map</h2>
      <p>
        Heights beyond India come from{" "}
        <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain Tiles</a>{" "}on
        Amazon&apos;s open data, which draws on ETOPO1, GMTED2010 and SRTM (courtesy of the U.S. Geological
        Survey and NOAA). Coasts come from{" "}
        <a href="https://www.naturalearthdata.com/">Natural Earth</a>. The map shows land and
        sea, not countries or borders. The <Link href="/disclaimer/#pictures-maps">Disclaimer</Link>{" "}says more.
      </p>

      <h2 id="important-information">Important information</h2>
      <p>Parents and guardians can read how this platform works here:</p>
      <ul>
        <li>
          <Link href="/terms/">Terms &amp; Conditions</Link>: rules for using the platform
        </li>
        <li>
          <Link href="/privacy/">Privacy Policy</Link>: what is kept, and how to delete it
        </li>
        <li>
          <Link href="/disclaimer/">Disclaimer</Link>: what these stories are (and are not)
        </li>
      </ul>

    </>
  );
}

function InTamil() {
  return (
    <>
      <h2 id="why-this-exists">இந்தத் தளம் எதற்காக</h2>
      <p>
        இந்தியாவின் கடந்த காலத்தைக் கற்பனைக் கதைகள் வழியே எல்லா வயதினரும் கண்டறியும் இடம் இது. வரலாறு பாடப்புத்தகம்
        போல இல்லாமல், தொடங்கக் காத்திருக்கும் ஒரு சாகசம் போல உயிரோடு இருக்க வேண்டும். நோக்கம் எளியது: ஆர்வத்தைத்
        தூண்டுவது, இந்தியாவின் மரபின் மீது பெருமை கொள்ளச் செய்வது, உண்மையான வரலாற்று நூல்களை நோக்கி மெல்ல
        வழிகாட்டுவது.
      </p>

      <h2 id="who-its-for">யாருக்காக</h2>
      <p>
        அரசர்கள், அரசிகள், வீரர்கள், இந்தியாவை உருவாக்கிய பேரரசுகள் பற்றிய கதைகளை விரும்பும்{" "}
        <strong>எல்லா வயதினருக்கும்</strong> இந்தத் தளம். தனியாகவும் படிக்கலாம், குடும்பமாகவும் படிக்கலாம். சில
        கதைகளில் போர், இழப்பு, அநீதி ஆகியவை வரும்; ஒரு குழந்தைக்காகத் தேர்ந்தெடுக்கிறீர்கள் என்றால் முதலில் நீங்கள்
        ஒருமுறை பாருங்கள்.
      </p>
      <p>
        <strong>படிக்கக் கணக்கு தேவையில்லை.</strong> எல்லாக் கதைகளும் திறந்தே இருக்கின்றன. நீங்கள் படிக்கும் பக்கமும்
        அடையாளங்களும் உங்கள் கருவியிலேயே இருக்கும். ஆந்தையிடம் கேள்வி கேட்க விரும்பும் பெரியவர்களுக்கு மட்டுமே
        கணக்கு. அதனால் ஒரு குழந்தையின் பெயரோ மின்னஞ்சலோ இந்தத் தளத்திற்கு ஒருபோதும் தேவைப்படாது.
      </p>

      <h2 id="how-stories-are-made">கதைகள் உருவாகும் விதம்</h2>
      <p>
        இங்குள்ள ஒவ்வொரு கதையும் <strong>AI உருவாக்கிய புனைவு</strong>. பேரரசுகள், காலங்கள், பண்பாடுகள் ஆகிய
        வரலாற்றுப் பின்னணிகளைக் கொண்டு எல்லா வயதினருக்குமான கதைகளை AI பின்னுகிறது. படங்களும் AI கொண்டு
        உருவாக்கியவையே.
      </p>
      <p>
        உண்மையான வரலாற்றுக் காலங்களிலிருந்து இந்தக் கதைகள் பிறந்தாலும், படிக்கச் சுவையாக இருக்க வேண்டும் என்பதற்காகப்
        பாத்திரங்களும் உரையாடல்களும் குறிப்பிட்ட நிகழ்வுகளும் கற்பனையாகச் சேர்க்கப்பட்டவை. இவை{" "}
        <strong>உண்மைப் பதிவுகள் அல்ல</strong>; வரலாற்று நூல்களுக்கோ வகுப்பறைக் கல்விக்கோ மாற்றாகாது. இந்தியாவின்
        சிறப்புமிக்க கடந்த காலத்திற்குள் நுழைய ஒரு நட்பான வாசல் என்று இவற்றை எண்ணுங்கள்.
      </p>

      <h2 id="who-built-this">உருவாக்கியவர்</h2>
      <p>
        <strong>உருவாக்கியவர் Gowtham Ram M</strong>, தமிழ்நாட்டின் சென்னையில் இருந்து தனியாக இயங்கும் மென்பொருள்
        உருவாக்குநர். ஆழம் மிக்க ஒரு நாகரிகத்தை உருவாக்கிய பெரும் பேரரசுகளுக்குச் செலுத்தும் மரியாதையாக, ஆர்வத்தால்
        தனி ஒருவர் செய்யும் முயற்சி இது.
      </p>
      <p>
        கேள்விகள், கருத்துகள், குறைகள் இருந்தால்{" "}
        <a href="mailto:gowthamm161@gmail.com">gowthamm161@gmail.com</a> என்ற முகவரிக்கு எழுதுங்கள். அவை நேராக என்னிடம்
        வரும்.
      </p>

      <h2 id="the-map">வரைபடம்</h2>
      <p>
        இந்தியாவிற்கு வெளியே உள்ள நிலத்தின் உயரங்கள் Amazon-இன் திறந்த தரவில் உள்ள{" "}
        <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain Tiles</a> என்பதிலிருந்து
        வருகின்றன; அது ETOPO1, GMTED2010, SRTM ஆகியவற்றைப் பயன்படுத்துகிறது (U.S. Geological Survey, NOAA ஆகியவற்றுக்கு
        நன்றி). கடற்கரைகள் <a href="https://www.naturalearthdata.com/">Natural Earth</a> தளத்திலிருந்து வருகின்றன.
        வரைபடம் நிலத்தையும் கடலையும் காட்டுகிறது; நாடுகளையோ எல்லைகளையோ அல்ல. மேலும் அறிய{" "}
        <Link href="/disclaimer/#pictures-maps">பொறுப்புத் துறப்பு</Link> பக்கத்தைப் பாருங்கள்.
      </p>

      <h2 id="important-information">முக்கியத் தகவல்கள்</h2>
      <p>இந்தத் தளம் எப்படி இயங்குகிறது என்பதைப் பெற்றோரும் பாதுகாவலர்களும் இங்கே படிக்கலாம் (ஆங்கிலத்தில்):</p>
      <ul>
        <li>
          <Link href="/terms/">விதிமுறைகளும் நிபந்தனைகளும்</Link>: தளத்தைப் பயன்படுத்துவதற்கான விதிகள்
        </li>
        <li>
          <Link href="/privacy/">தனியுரிமைக் கொள்கை</Link>: எவை சேமிக்கப்படுகின்றன, அவற்றை எப்படி நீக்குவது
        </li>
        <li>
          <Link href="/disclaimer/">பொறுப்புத் துறப்பு</Link>: இந்தக் கதைகள் எவை, எவை அல்ல
        </li>
      </ul>
    </>
  );
}

export function AboutScreen() {
  const tamil = useLanguageStore((s) => s.language === "ta");
  return (
    <ProsePage
      title="How the stories are made"
      description="A safe, story-filled space for readers of all ages to discover India's heritage."
      current="/about/"
      image="/images/capitals/gupta-empire.jpg"
      kicker="How it works"
      sections={ABOUT_SECTIONS}
      art={<AboutArt />}
      intro={<AboutSteps />}
      after={<AboutCta />}
      translated
    >
      {tamil ? <InTamil /> : <InEnglish />}
    </ProsePage>
  );
}
