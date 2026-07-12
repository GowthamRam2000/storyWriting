import Link from "next/link";
import { motion } from "framer-motion";
import { Crown } from "lucide-react";
import { StoryOwl } from "@/components/icons/StoryOwl";

export default function Footer() {
  return (
    <footer className="w-full border-t-2 border-saffron/15 bg-cream">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-40px" }}
        transition={{ duration: 0.4 }}
        className="mx-auto max-w-7xl px-6 py-10"
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="flex items-start gap-3">
            <motion.div
              animate={{ y: [0, -4, 0], rotate: [0, -3, 3, 0] }}
              transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
            >
              <StoryOwl size={44} pose="wave" />
            </motion.div>
            <div>
              <div className="flex items-center gap-2 mb-1">
                <div className="flex items-center justify-center w-7 h-7 rounded-lg bg-gradient-to-br from-saffron to-[#E68A2E] text-white">
                  <Crown size={14} />
                </div>
                <h3 className="font-baloo text-lg font-extrabold text-indiaNavy">Indian Empires</h3>
              </div>
              <p className="text-sm text-ink-soft">Stories that breathe history.</p>
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <h4 className="font-baloo font-bold text-sm text-ink">Legal</h4>
            <Link href="/about/" className="text-sm text-ink-soft hover:text-saffron transition">About</Link>
            <Link href="/disclaimer/" className="text-sm text-ink-soft hover:text-saffron transition">Disclaimer</Link>
            <Link href="/terms/" className="text-sm text-ink-soft hover:text-saffron transition">Terms & Conditions</Link>
            <Link href="/privacy/" className="text-sm text-ink-soft hover:text-saffron transition">Privacy Policy</Link>
          </div>
          <div className="flex flex-col gap-2">
            <h4 className="font-baloo font-bold text-sm text-ink">Contact</h4>
            <p className="text-sm text-ink-soft">gowthamm161@gmail.com</p>
            <p className="text-xs text-ink-soft/70 mt-2">Made with love for young readers everywhere.</p>
          </div>
        </div>
        <p className="mt-8 text-xs text-ink-soft/70 text-center">
          © {new Date().getFullYear()} Indian Empires Story Book. All rights reserved.
        </p>
      </motion.div>
    </footer>
  );
}