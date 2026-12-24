import { ProsePage } from "@/components/legal/ProsePage";
import AboutContent, { ABOUT_SECTIONS, AboutArt, AboutCta, AboutSteps } from "@/components/legal/AboutContent";

export const metadata = { title: "How the stories are made" };

export default function AboutPage() {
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
    >
      <AboutContent />
    </ProsePage>
  );
}
