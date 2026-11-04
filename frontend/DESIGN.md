# Indian Empires — design system

**Concept: the palm-leaf library.** For centuries, stories in India were written on palm-leaf manuscripts and copper plates. The site is a library of those stories, laid out along two thousand years of time. Readers are about **12–15**, so the register is *friendly young-adult*: illustration first, generous shapes, warm colour. It should never feel babyish (no mascot chatter, no rainbow text) or like a museum archive.

The one bold element: **the empire paintings**, shown large in temple-niche arches and arranged as a timeline. Everything around them stays quiet so they carry the colour.

## Colour

Tokens live in `app/globals.css` (`@theme`). Tailwind v4 reads only that; there is no `tailwind.config.ts`.

| Token | Hex | Role |
|---|---|---|
| `indigo` | #1C2557 | Navbar, hero and feature bands. Indigo dye, the brand ground. |
| `indigo-night` | #121838 | Footer, deepest layer, image gradients. |
| `indigo-raised` | #283370 | Raised surfaces on indigo (hover, panels). |
| `limewash` | #F1F2F6 | Page ground. Cool lime-wash, deliberately not cream. |
| `limewash-deep` | #E4E6EF | Tracks, quiet chips, inset areas. |
| `paper` | #FFFFFF | Cards and inputs on limewash. |
| `turmeric` | #F0A81C | **The single action colour**: primary buttons, active markers, progress fill, focus on dark. |
| `madder` | #A8322A | Bookmarks, destructive actions, errors. |
| `palm` / `palm-soft` | #D9C79A / #F3EBD6 | Palm-leaf paper: placeholders, the reader's paper theme. |
| `ink` | #1A2150 | Primary text on light grounds (13.6:1 on limewash). |
| `ink-soft` | #4A5280 | Secondary text (6.7:1). |
| `ink-faint` | #7A81A6 | Large or non-essential text only (3.8:1). Never body copy. |
| `line` | #D8DBE7 | 1px borders and dividers. |
| `on-dark` / `on-dark-soft` | #F5F6FB / #B8BEDC | Text on indigo (13.4:1 / 7.9:1). |

**Era colours** are information, not decoration. Each marks one span of the timeline wherever an era appears (frieze, era chips, filters). Use `eraBand()`, `ERA_BANDS` and `ERA_CLASSES` from `lib/empires.ts`.

| Band | Token | Span |
|---|---|---|
| Ancient | `era-ancient` #B94A2A (terracotta) | before 300 CE |
| Classical | `era-classical` #0B7A6F (peacock) | 300–1200 |
| Medieval | `era-medieval` #B8436E (lotus) | 1200–1700 |
| Early modern | `era-modern` #3563C9 (blue) | 1700–1850 |

Each also has a `-soft` tint for chips, with text in the matching darker `-ink` shade (`text-era-ancient-ink` and so on, ≥ 6:1). The vivid colour only reaches about 4:1 on its own tint, so never put it there as text. On era fills, text is solid white: translucent white drops below AA. Every empire also carries its own `color` in `lib/empires.ts`; use it to tint that empire's page (hero gradient, accents), always paired with a contrast-safe text colour.

### Contrast rules (hard, measured)

- **Turmeric is never text on a light ground** (1.8:1). Use it as a fill under `ink` text (7.5:1), or as text on indigo (7.1:1).
- **Madder is never used on indigo** (2.2:1). It works as text on light grounds (6.0:1) or as a fill under white text (6.7:1).
- Era colours: white text on the fill, or the colour as text on limewash or paper (all ≥ 4.6:1). Never on indigo.
- Text over photos or paintings always sits on a gradient scrim (`from-indigo-night/85`) or a solid chip, never bare.
- Any element inside an indigo band gets the `.on-dark` class on its band container. That switches the focus ring to turmeric.

## Type

- **Eczar** (`font-display`): headlines, empire and story titles, and **story prose in the reader**. Rosetta Type, drawn alongside Devanagari.
- **Mukta** (`font-sans`): interface, body copy, labels. Ek Type, an Indian foundry.
- Display utilities: `text-display-1` (hero, up to 120px), `text-display-2` (page titles), `text-display-3` (section titles). They are tight and large; the type itself is a design element.
- Card titles: Eczar 1.3–1.6rem, semibold or bold, tracking −0.01 to −0.015em.

### Readability (hard requirements)

- Body copy is **17px** (`text-[1.0625rem]`, the body default) with line-height 1.55–1.7. Secondary text is at least **15px** (`text-[0.95rem]`). 13–14px (`text-sm`) is for metadata only. Nothing smaller than 13px.
- Prose measure is **at most 70 characters** (`max-w-[68ch]` or similar). Never let a paragraph run the full page width.
- Reader prose: Eczar, 18–22px depending on the reader's setting, line-height 1.65–1.8, 68ch measure (already in `.reader-story-prose`; keep it).
- Sentence case everywhere. **No all-caps labels, no tracked-out eyebrows** above headings, no "A · B · C" meta strings, no "→" glued onto button text, no single accented word in a headline.
- Left-align text by default. Centre only short single-line statements.

## Layout

- **Supported canvas: 5–6-inch phones to 20-inch-plus monitors**, that is 360px (5-inch Android) and 390–430px (6-inch phones) up to 2560px wide, plus short landscape phones (about 740×360). Every screen must use the space at both ends: no cramped or clipped content at 360px (stack, shorten and wrap; no horizontal scroll; touch targets ≥ 44px), and no narrow column floating in empty space at 1600–2560px (grids add columns, art scales up, heroes fill the viewport). Prose measure (≤ 70ch) is the only thing that deliberately stays narrow, and wide layouts put art or side panels beside it instead of empty margin.
- Width: `page-shell` (92vw, 64rem floor, 160rem cap) with `px-4 sm:px-6` **inside** it, so every edge lines up with the navbar. Breakpoints: Tailwind defaults plus `3xl` (1800px) and `4xl` (2400px). Grids add columns as the screen widens; never leave wide screens with a narrow column of content (prose measure is the exception).
- Vertical rhythm: sections `py-16 md:py-24`; related blocks `gap-6`–`gap-10`.
- Editorial and left-aligned, with asymmetric heroes (text on one side, art on the other).

## Shape and surface

- Radius hierarchy: **arch** (empire paintings only: `arch` on a 4:5 frame, `arch-tall` on 2:3) > **card** 20px (`rounded-[var(--radius-card)]`) > **control** 12px (buttons, inputs) > **chip** (`rounded-full`).
- Resting cards are `bg-paper border border-line` with **no shadow**. `shadow-lift` is for hover and raised things; `shadow-float` is for menus, popovers and dialogs. Never put the same soft shadow under every card.
- `blockprint-edge` (a stamped flower strip) marks where an indigo band meets the page. Use it only at those edges, at most once per band.

## Components (copy these patterns)

| Pattern | File |
|---|---|
| Brand glyph | `components/brand/BrandMark.tsx` |
| Buttons (`Button` for actions, `buttonVariants()` on `<Link>` for navigation) | `components/ui/button.tsx` |
| Navbar (indigo, active marker, menus) | `components/layout/Navbar.tsx` |
| Footer (indigo-night + block-print edge) | `components/layout/Footer.tsx` |
| Empire tile (arch painting, era chip) | `components/empires/EmpireCard.tsx` |
| Story tile (cover from page art, progress) | `components/stories/StoryCard.tsx` |
| Loading | `components/ui/LeafLoader.tsx` |
| Era and year helpers (`parseEra`, `byEra`, `eraBand`, `formatYear`) | `lib/empires.ts` |
| Story helpers (`pageTotal`, `storyCover`, `StoryStatus`) | `lib/stories.ts` |

Button variants: `primary` (turmeric fill, ink text, one per view where possible), `indigo`, `outline`, `ghost`, `outline-dark` and `ghost-dark` (on indigo), `danger`, `link`. **Anything that acts as a button has a visible boundary, either a fill or a border.** `ghost` and `ghost-dark` are only for icon buttons inside a toolbar or for rows inside a menu, never for a standalone labelled button. On top of a painting, use `outline-dark` with a translucent indigo backing (`bg-indigo-night/45 backdrop-blur-sm`). Sizes: `sm` 36px, `md` 44px, `lg` 56px. Touch targets are at least 44px on mobile.

## Imagery

- Local empire art (`/images/empires/*.jpg`, 1280×720): use `next/image` with `fill` and an accurate `sizes`. Use `priority` only for above-the-fold images.
- Story art comes from the backend image proxy: use a plain `<img loading="lazy">` with an `eslint-disable-next-line @next/next/no-img-element` comment explaining why. Use `storyCover()` for a story's cover.
- Brand render: `/images/brand/palm-leaf-hero.webp` (open manuscript) and `/images/brand/palm-leaf-bundle.webp` (closed, for empty states). These come from Blender (`scripts/blender/palm_leaf.py`).
- Never show `nameNative`; the data is unreliable.

## Motion

- One orchestrated moment per page at most (for example, the hero frieze settling in on load). No per-card entrance staggers, no wiggle, no float loops, no rotate-on-hover.
- **Content is never gated behind scroll animations.** If JavaScript or animation fails, everything must still be visible. Remove `whileInView` reveals that start from `opacity: 0`.
- Hover: image scales to 1.04 and the title gets a turmeric underline. That's all.
- User-triggered motion (menus, page turns, dialogs) is welcome when it shows what changed. `prefers-reduced-motion` is honoured globally.

## Voice

Plain, specific, sentence case, written for a 13-year-old reader without talking down. Buttons say what happens ("Start reading", "Continue from page 4", "Sign in to read"). Empty and error states say what happened and what to do next. No "Oops!", no exclamation marks, no mascot chatter.

**The owl** (`StoryOwl`) survives only as the reader's Q&A guide inside the reader. It is retired everywhere else, along with the panda loader (`LoadingDuel`) and `SpeechBubble`.

## Retired tokens (don't use; remove them from files you touch)

`saffron`, `candy*`, `sunshine*`, `sky*`, `mint*`, `grape*`, `cream*`, `parchment`, `indiaNavy`, `indiaGreen`, the empire-named colour tokens, `shadow-sticker*`, `shadow-soft`, `shadow-pop`, `text-rainbow`, `shimmer-kids`, `animate-wiggle`/`float`/`hop`/`wave-wing`/`sparkle-twinkle`/`z-float`, `font-baloo`. Use `font-display` instead of `font-baloo`. These get deleted from `globals.css` once nothing references them.

## Verifying UI work

```bash
node scripts/ui-shot.mjs --url /empires/ --widths 360,390,768,1280,1600,1920,2560,740x360 --out <dir> --full --wait "main a"
```

This launches its own headless Chromium (safe to run in parallel), saves screenshots, and reports horizontal overflow, console errors and failed requests per width. Look at the screenshots. Then run `npx tsc --noEmit` and `npx eslint <your files>`.
