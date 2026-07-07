import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        parchment: "#FDF5E6",
        saffron: "#FF9933",
        indiaGreen: "#138808",
        indiaNavy: "#000080",
        cholaBronze: "#B7410E",
        cholaGreen: "#1B4D3E",
        cholaGold: "#D4AF37",
        mauryaRed: "#8B0000",
        mauryaGrey: "#2F4F4F",
        mauryaSand: "#CD853F",
        mughalIndigo: "#4B0082",
        mughalMarble: "#C19A6B",
        mughalLeaf: "#FFD700",
        // Kids palette
        candy: { DEFAULT: "#FF5C8A", soft: "#FFB3CD", ink: "#C2185B" },
        sunshine: { DEFAULT: "#FFD54F", soft: "#FFE9A3", ink: "#E6A800" },
        sky: { DEFAULT: "#4FC3F7", soft: "#B3E0F8", ink: "#0277BD" },
        mint: { DEFAULT: "#4FD1A8", soft: "#B7E9D5", ink: "#00897B" },
        grape: { DEFAULT: "#9C6FE0", soft: "#CDB7EE", ink: "#6A1B9A" },
        cream: { DEFAULT: "#FFF8E7", warm: "#FFF1D6" },
        ink: { DEFAULT: "#2C2416", soft: "#6B5D4A" },
      },
      fontFamily: {
        serif: ["var(--font-noto-serif)", "Georgia", "serif"],
        sans: ['"Google Sans Flex"', "var(--font-noto-sans)", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["var(--font-kalam)", "cursive"],
        baloo: ['"Google Sans Flex"', "var(--font-baloo)", "var(--font-noto-sans)", "sans-serif"],
      },
      borderRadius: {
        card: "var(--radius-card)",
        pop: "var(--radius-pop)",
      },
      boxShadow: {
        soft: "var(--shadow-soft)",
        pop: "var(--shadow-pop)",
        "card-hover": "var(--shadow-card-hover)",
        sticker: "var(--shadow-sticker)",
        "sticker-lg": "var(--shadow-sticker-lg)",
        "sticker-candy": "var(--shadow-sticker-candy)",
        "sticker-sky": "var(--shadow-sticker-sky)",
        "sticker-mint": "var(--shadow-sticker-mint)",
        "sticker-sunshine": "var(--shadow-sticker-sunshine)",
        "sticker-grape": "var(--shadow-sticker-grape)",
      },
      transitionTimingFunction: {
        page: "var(--ease-page)",
        bounce: "var(--ease-bounce)",
        wobble: "var(--ease-wobble)",
      },
      backgroundImage: {
        "parchment-texture": "url(/textures/parchment.svg)",
      },
      keyframes: {
        "shimmer-sweep": {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        "wiggle-soft": {
          "0%, 100%": { transform: "rotate(0deg)" },
          "25%": { transform: "rotate(-2deg)" },
          "75%": { transform: "rotate(2deg)" },
        },
        "float-gentle": {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-4px)" },
        },
        "pulse-ring": {
          "0%": { boxShadow: "0 0 0 0 rgba(255,153,51,0.5)" },
          "70%": { boxShadow: "0 0 0 12px rgba(255,153,51,0)" },
          "100%": { boxShadow: "0 0 0 0 rgba(255,153,51,0)" },
        },
        "typing-dot": {
          "0%, 60%, 100%": { transform: "translateY(0)", opacity: "0.4" },
          "30%": { transform: "translateY(-4px)", opacity: "1" },
        },
        "blink": {
          "0%, 92%, 100%": { transform: "scaleY(1)" },
          "96%": { transform: "scaleY(0.1)" },
        },
        "hop": {
          "0%, 100%": { transform: "translateY(0)" },
          "30%": { transform: "translateY(-8px) scaleY(0.96)" },
          "60%": { transform: "translateY(0) scaleY(1.04)" },
        },
        "wave-wing": {
          "0%, 100%": { transform: "rotate(0deg)" },
          "25%": { transform: "rotate(-18deg)" },
          "50%": { transform: "rotate(0deg)" },
          "75%": { transform: "rotate(-12deg)" },
        },
        "pop-in": {
          "0%": { transform: "scale(0.6)", opacity: "0" },
          "60%": { transform: "scale(1.1)", opacity: "1" },
          "100%": { transform: "scale(1)" },
        },
        "sparkle-twinkle": {
          "0%, 100%": { opacity: "0.2", transform: "scale(0.6) rotate(0deg)" },
          "50%": { opacity: "1", transform: "scale(1.1) rotate(180deg)" },
        },
        "page-curl": {
          "0%": { transform: "rotateY(0deg)", opacity: "1" },
          "100%": { transform: "rotateY(-110deg)", opacity: "0" },
        },
        "rainbow-sweep": {
          "0%": { backgroundPosition: "0% 50%" },
          "100%": { backgroundPosition: "200% 50%" },
        },
        "z-float": {
          "0%": { transform: "translateY(0) scale(0.8)", opacity: "0" },
          "20%": { opacity: "0.8" },
          "100%": { transform: "translateY(-22px) scale(1.2)", opacity: "0" },
        },
      },
      animation: {
        "shimmer-sweep": "shimmer-sweep 1.4s ease-in-out infinite",
        "wiggle-soft": "wiggle-soft 4s ease-in-out infinite",
        "float-gentle": "float-gentle 3s ease-in-out infinite",
        "pulse-ring": "pulse-ring 2s ease-out infinite",
        "typing-dot": "typing-dot 1.2s ease-in-out infinite",
        "blink": "blink 5s ease-in-out infinite",
        "hop": "hop 0.5s var(--ease-bounce)",
        "wave-wing": "wave-wing 1.6s ease-in-out infinite",
        "pop-in": "pop-in 0.4s var(--ease-bounce)",
        "sparkle-twinkle": "sparkle-twinkle 2.4s ease-in-out infinite",
        "page-curl": "page-curl 0.4s var(--ease-page)",
        "rainbow-sweep": "rainbow-sweep 6s linear infinite",
        "z-float": "z-float 2.2s ease-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;