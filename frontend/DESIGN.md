# Indian Empires — design system

**Concept: the title screen.** The site should feel like the opening of a big story-driven console game or a film: you arrive on key art, a title rises, you choose a world and enter it. Readers are about **12–15**, so it is epic and confident, never babyish and never a museum archive.

The one bold element is **the painting**. Empire and story art runs full-bleed behind a title lockup; chrome is dark, quiet and translucent so the art carries all the colour. Reading itself stays calm: the cinema is in arriving, choosing and opening, not in the prose.

**Where it is cinematic (set-pieces):** the home stage (`EmpireStage`), the empire hero, the story title card that opens the reader, auth screens, and transitions between them. **Where it is calm:** story prose, legal text, forms, lists.

## Colour

Tokens live in `app/globals.css` (`@theme`). Tailwind v4 reads only that. Token **names are roles kept from the previous system**, so read them by role, not by the word:

| Token | Hex | Role |
|---|---|---|
| `limewash` | #0C0B0E | Page ground (obsidian). |
| `limewash-deep` | #17161B | Inset areas, tracks, quiet chips. |
| `paper` | #1A191F | Raised surfaces: cards, inputs, menus. |
| `indigo` | #121116 | Bands. `indigo-night` #060608 is the deepest layer and the scrim colour. `indigo-raised` #24232B is hover/raised on a band. |
| `turmeric` | #F2B441 | **The single action colour** (gold): primary buttons, the selected item, progress, focus. |
| `on-gold` | #1A1408 | Text on a gold or madder fill. |
| `madder` | #E0574B | Bookmarks, destructive fills, error borders. `madder-ink` #F28B80 is error and destructive **text**. |
| `ink` / `on-dark` | #F4EFE6 | Primary text (ivory). |
| `ink-soft` / `on-dark-soft` | #BDB7AB | Secondary text. |
| `ink-faint` | #8E897F | Metadata only, never body copy. |
| `line` | #2C2A33 | 1px borders and dividers. On art use `border-white/15`. |
| `turmeric-soft`, `madder-soft`, `palm-soft` | dark tints | Tinted panels under ivory text. `palm` #7A6C4E is placeholder art. |

**Era colours** mark one span of the timeline. `bg-era-*` is a vivid fill under **white** text; `era-*-soft` is a dark tint for chips with `text-era-*-ink` (the bright shade) on it; `text-era-*-ink` is also the era-coloured text on any dark ground. Always go through `ERA_CLASSES` in `lib/empires.ts`. Each empire also has its own `color`; use it as ambient light (a blurred glow, a gradient stop), never as text.

### Contrast rules (hard, measure them)

- Body text ≥ 4.5:1, large text and UI boundaries ≥ 3:1. Measure; do not eyeball.
- **Never put `text-ink`, `text-white` or `text-on-dark` on a gold fill.** Gold and madder fills take `text-on-gold`.
- **Text over art always sits on a scrim** (`indigo-night` gradient at ≥ 0.75 alpha behind the text) or a solid/blurred chip. Never bare, however dark the painting looks.
- No light surfaces. If you find `bg-white`, a light hex, or a pale tint under dark text, it is a leftover: convert it.

## Type

- **Rozha One** (`font-title`, `text-title`, `text-display-1`, `text-display-2`): the lockup face. Empire names, story titles on title cards, page heroes. One weight (400); never fake-bold it. Indian Type Foundry.
- **Eczar** (`font-display`): section and card titles (`text-display-3` and below), and **story prose in the reader**.
- **Mukta** (`font-sans`): interface, body copy, labels.
- `hud-label`: 13px tracked uppercase Mukta for **metadata only** (counters like `05 / 18`, era, years, "Chapter 3"). Never a sentence longer than ~8 words, never body copy, at most one or two per view.

### Readability (hard requirements)

- Body copy is **17px** with line-height 1.55–1.7. Secondary text ≥ **15px**. 13–14px is for metadata. Nothing smaller than 13px.
- Prose measure **≤ 70 characters**.
- Reader prose: Eczar, 18–22px, line-height 1.65–1.8, 68ch (`.reader-story-prose`; keep it). The reader keeps its own light and paper themes; the reader's reading surface is not forced dark.
- Sentence case everywhere except `hud-label`. No "→" glued onto button text.

## Layout

- **Supported canvas: 360px phones to 2560px monitors**, plus short landscape phones (about 740×360). No horizontal scroll, touch targets ≥ 44px, and wide screens are filled (art scales up, rails show more tiles, grids add columns).
- Width: `page-shell` with `px-4 sm:px-6` inside it. Breakpoints: Tailwind defaults plus `3xl` (1800px) and `4xl` (2400px).
- The navbar is sticky, 4rem tall and translucent. A stage that should run under it starts with `-mt-16` and pads its own content down.
- **Stage anatomy** (copy `EmpireStage`): art layer → left-side scrim + floor scrim + vignette → empire-colour glow → content at the lower left (`hud-label` line, title, one-line description, primary action) → optional rail. Wrap in `film-grain`.
- **Rails, not walls of cards.** Collections that browse sideways (empires, featured stories, chapters) are horizontal rails with scroll-snap; the selected or hovered tile gets `shadow-select`. Long lists a reader scans (all 20 stories) may stay a grid.

## Shape and surface

- Radius: **card** 20px (`rounded-[var(--radius-card)]`) > tile 14px (`rounded-[0.875rem]`) > **control** 12px > **chip** full. The old `arch` shape is retired from new work.
- Art tiles are **16:10 landscape** (key-art framing), with a bottom scrim when text overlays them.
- Resting surfaces: `bg-paper border border-line`, or on art `bg-indigo-night/45 backdrop-blur-sm border border-white/15`. Shadows: `shadow-lift` (hover), `shadow-float` (menus, dialogs), `shadow-select` (the gold halo on the one selected thing).
- `blockprint-edge` is retired; remove it where you touch it.

## Components

| Pattern | File |
|---|---|
| Home stage (reference set-piece) | `components/home/EmpireStage.tsx` |
| WebGL key art, tile tilt | `components/fx/` |
| Buttons | `components/ui/button.tsx` |
| Navbar / Footer | `components/layout/` |
| Empire tile | `components/empires/EmpireCard.tsx` |
| Story tile | `components/stories/StoryCard.tsx` |
| Era and year helpers | `lib/empires.ts` |
| Story helpers (`pageTotal`, `storyCover`) | `lib/stories.ts` |

Buttons: `primary` (gold, one per view; lead with a filled `Play` icon when it starts or resumes reading), `outline` (translucent, for secondary actions on any ground), `outline-dark` (on art, add `bg-indigo-night/45 backdrop-blur-sm`), `ghost`/`ghost-dark` (icon buttons in toolbars and menu rows only), `danger`, `link`. Sizes `sm` 36px, `md` 44px, `lg` 56px.

## Imagery

- Empire art: `/images/empires/*.jpg`, **1280×720**. Full-bleed is an upscale, so always pair it with scrims and `film-grain`; use `object-[center_35%]` unless a painting needs another crop.
- Story art is large (about 3 MB PNGs from the backend, or local files under `/images/stories/`). **In tiles and cards, always render it through `next/image`** with an accurate `sizes` so it is resized. `next/image` throws on hosts outside `next.config.ts` `remotePatterns`, so pass `unoptimized={!canOptimiseImage(src)}` (`lib/stories.ts`). The one exception is full-page art inside the reader, which may be a plain `<img>` because it can come from a local backend over http.
- **WebGL key art:** `components/fx/KeyArtCanvas.tsx` (three.js) adds a noise dissolve between paintings, pointer parallax, drifting light, grain and embers. It is an enhancement layer only: keep the `next/image` underneath, place the canvas above it and below the scrims, and pass `focus` to match the image's `object-position`. It turns itself off for reduced motion, data saver, lost contexts and slow GPUs.
- **3D tilt:** art tiles that link somewhere spread `useTilt()` (`components/fx/useTilt.ts`) on their root, with `transform` in the tile's transition list.
- Never show `nameNative`; the data is unreliable.

## Motion

- Motion is welcome where it tells the story: a slow push-in on key art (`ken-burns`), cross-fades between selections, a title rising (`title-rise`), page turns, a title card dissolving into the first page. Durations 300–700ms for UI, 1–1.5s for art cross-fades, ease `var(--ease-page)`.
- **Content is never gated behind animation.** Anything that starts from `opacity: 0` must be a CSS animation with `both` fill or have `initial={false}`, so it is visible if JS or animation fails. No scroll-triggered reveals that hide content.
- Anything that moves on its own for more than 5 seconds has a pause control (see the stage).
- `prefers-reduced-motion` is honoured globally and by `useReducedMotion()`: no push-in, no auto-advance, instant cross-fades.
- Hover on a tile: lift or `shadow-select`, image scale ≤ 1.04. No wiggle, no bounce.

## Voice

Plain, specific, sentence case, written for a 13-year-old without talking down. Buttons say what happens ("Enter the Gupta Empire", "Continue from page 4", "Sign in to read"). Empty and error states say what happened and what to do next. No "Oops!", no exclamation marks, no mascot chatter. The owl (`StoryOwl`) lives only inside the reader's Q&A.

## Verifying UI work

```bash
node scripts/ui-shot.mjs --url /empires/ --widths 360,390,768,1280,1920,2560,740x360 --out <dir> --full --wait "main a"
```

This launches its own headless Chromium (safe in parallel), saves screenshots, and reports horizontal overflow, console errors and failed requests per width. **Look at the screenshots.** Then `npx tsc --noEmit` and `npx eslint <your files>`.

`app/globals.css` edits are sometimes served stale by the Turbopack dev server. After editing it, confirm the new rule is in the CSS chunk the page links; if not, tell the orchestrator rather than restarting the shared dev server yourself.
