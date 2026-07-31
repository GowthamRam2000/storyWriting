import Link from "next/link";
import { Crown, Sparkles, BookOpen, Heart } from "lucide-react";

export default function AboutContent() {
  return (
    <div className="space-y-8">
      {/* Mission */}
      <section className="rounded-card border-2 border-saffron/20 bg-white/90 p-6 sm:p-8 shadow-sticker">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex items-center justify-center w-10 h-10 rounded-2xl bg-gradient-to-br from-saffron to-[#E68A2E] text-white shadow-sticker">
            <Heart size={18} />
          </div>
          <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy">Why This Exists</h2>
        </div>
        <p className="text-ink-soft leading-relaxed">
          Indian Empires Story Book is a warm place for young readers to discover India&apos;s past
          through imaginative stories. History should feel alive — not like a textbook, but like an
          adventure waiting to unfold. The aim is simple: spark curiosity, build pride in India&apos;s
          heritage, and gently point children toward real history books and trusted resources.
        </p>
      </section>

      {/* Who it's for */}
      <section className="rounded-card border-2 border-sky/30 bg-white/90 p-6 sm:p-8 shadow-sticker-sky">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex items-center justify-center w-10 h-10 rounded-2xl bg-sky text-white shadow-sticker-sky">
            <BookOpen size={18} />
          </div>
          <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy">Who It&apos;s For</h2>
        </div>
        <p className="text-ink-soft leading-relaxed mb-3">
          This site is for <strong className="text-ink">young readers</strong> who love stories about
          kings, queens, warriors, and the empires that shaped India. Whether you read alone or with
          a parent, every visit should feel safe and inspiring.
        </p>
        <p className="text-ink-soft leading-relaxed">
          <strong className="text-ink">Accounts for users under 18 require a parent or guardian.</strong>{" "}
          If you are under 18, please sign up only with your parent&apos;s or guardian&apos;s knowledge
          and approval. Children&apos;s privacy matters here, and the site follows India&apos;s data
          protection laws.
        </p>
      </section>

      {/* How stories are made */}
      <section className="rounded-card border-2 border-grape/30 bg-white/90 p-6 sm:p-8 shadow-sticker-grape">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex items-center justify-center w-10 h-10 rounded-2xl bg-grape text-white shadow-sticker-grape">
            <Sparkles size={18} />
          </div>
          <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy">How Stories Are Made</h2>
        </div>
        <p className="text-ink-soft leading-relaxed mb-3">
          Every story here is <strong className="text-ink">AI-generated fiction</strong>. Artificial
          intelligence weaves historical settings — empires, eras, and cultures — into engaging
          narratives meant for young minds.
        </p>
        <p className="text-ink-soft leading-relaxed">
          These tales are inspired by real historical periods, but characters, dialogues, and specific
          events are imagined to make reading fun. They are <strong className="text-ink">not factual
          accounts</strong> and should never replace proper history books or classroom learning. Think
          of them as a friendly doorway into India&apos;s magnificent past.
        </p>
      </section>

      {/* Operator identity */}
      <section className="rounded-card border-2 border-mint/30 bg-white/90 p-6 sm:p-8 shadow-sticker-mint">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex items-center justify-center w-10 h-10 rounded-2xl bg-mint text-white shadow-sticker-mint">
            <Crown size={18} />
          </div>
          <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy">Who Built This</h2>
        </div>
        <p className="text-ink-soft leading-relaxed mb-3">
          <strong className="text-ink">Built by Gowtham Ram M</strong>, an independent developer
          based in Chennai, Tamil Nadu, India. This is a solo passion project — a tribute to the great
          empires that shaped a civilization of extraordinary depth.
        </p>
        <p className="text-ink-soft leading-relaxed">
          Questions, feedback, or concerns? Email{" "}
          <a
            href="mailto:gowthamm161@gmail.com"
            className="font-bold text-saffron hover:underline"
          >
            gowthamm161@gmail.com
          </a>
          . Messages go straight to me.
        </p>
      </section>

      {/* Legal links */}
      <section className="rounded-card border-2 border-sunshine/40 bg-sunshine-soft p-6 sm:p-8 shadow-sticker-sunshine">
        <h2 className="font-baloo text-xl sm:text-2xl font-extrabold text-indiaNavy mb-4">
          Important Information
        </h2>
        <p className="text-ink-soft leading-relaxed mb-4">
          Parents and guardians can read how this platform works here:
        </p>
        <ul className="space-y-2 text-sm sm:text-base">
          <li>
            <Link href="/terms/" className="font-bold text-saffron hover:underline">
              Terms &amp; Conditions
            </Link>
            <span className="text-ink-soft"> — rules for using the platform</span>
          </li>
          <li>
            <Link href="/privacy/" className="font-bold text-saffron hover:underline">
              Privacy Policy
            </Link>
            <span className="text-ink-soft"> — how your data is handled</span>
          </li>
          <li>
            <Link href="/disclaimer/" className="font-bold text-saffron hover:underline">
              Disclaimer
            </Link>
            <span className="text-ink-soft"> — what these stories are (and are not)</span>
          </li>
        </ul>
      </section>

      {/* CTA */}
      <div className="text-center pt-2">
        <Link
          href="/empires/"
          className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-saffron to-[#E68A2E] px-6 py-3 text-sm sm:text-base font-bold text-white shadow-sticker hover:shadow-sticker-lg transition-shadow"
        >
          <Crown size={18} />
          Explore the Empires
        </Link>
      </div>
    </div>
  );
}
