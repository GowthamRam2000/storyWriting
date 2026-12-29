# Tales of Indian Empires — design system

**Concept: one living world, crossed without a cut.** The site is a map (glowing by night, a printed atlas sheet by day) of the subcontinent, and everything else is a place on it. You choose a moment in time, fly down to a capital, meet the empire in its painting, pick up a story, and the cover you picked becomes the first page. Readers are about **12–15**, so it is epic and confident, never babyish and never a museum archive.

## The journey

| Screen | Its one job | What carries you onward |
|---|---|---|
| Home (`Voyage`) | **When and where.** Drag the loom of ribbons through 2,500 years; the capitals ruling that year burn on the 3D map. The tour (`Play the tour`) glides from the first empire to the last and rests about two seconds at each. | The camera flies down through the clouds, once round the capital and in at its gate, where its painting is. |
| Travel through time (`/time`, `TimeTravel`) | **How they rose and fell.** An ordinary long page, one section per empire; where it is scrolled to decides the year, and the map behind follows with glows and ships. | The same flight to a capital. |
| Empire (`StoryArc`) | **Which story.** Covers stand in an arc; one is in front, with the only title and button. | The cover grows, then settles onto page 1. |
| Reader (`BookSpread`) | **Read.** An open book in a room lit by its own scene. | Finishing lights a lamp and offers the next story. |
| Library | **Find one you already have in mind.** Search by story, empire or region, era chips, a wall of doorways. | The door opens to fill the screen. |
| Profile | **What you have done.** The same map, lit where you finished a story. | Each lamp links to its empire. |

### On a phone held upright

It is its own design, not the laptop made small. **Up and down moves through time, sideways moves through stories and pages, and what you press sits under your thumb.** Every state and move is drawn in `docs/PHONE_JOURNEY.md`; keep it true when a screen changes.

- The rule is `phone:` in `globals.css` and `usePhone()` in code; the two must match. Prefer the CSS one: the server cannot tell a phone, so the hook is false until the page wakes.
- There is no top bar and no footer. `PhoneDock` has the three places (Journey, Library, You) and sets `--dock`, its height; a full-screen page is `100svh - var(--dock)`. The theme switch and the footer's links live on You. Inside a story and while signing in there is no dock, only a way back.
- An empire is `StoryDeck`, turned like the faces of a box. **The first face is its capital, held in the hand** (`CityInHand`): the same Blender city as the flight on a laptop, laid stone by stone while the stories load, turned with a thumb, leaning with the phone. It stands in moonlight only: no lamps, lit windows or sky lamps on it, since many capitals are real monuments. Then one story to a screen. All the stories (as painted cards) and the empire's history rise in a `Sheet`.
- **Reading is `PhoneBook`**: a leaf hinged on the left edge that follows the thumb, with the next part already lying under it. A painting opens its part edge to edge and the words rise over it. The strokes at the top are the parts; the current one fills as its words go by.
- **The end is `PhoneFinish`**: the painting goes dark, the finger carries the flame, and lighting the lamp gives the colours back. "Light it for me" does the same with one press; reduced motion and stories finished before go straight to the lit state.
- **A story is a painted card** (`PaintedCard`): ink until it is finished, then coloured with a gilt edge. Never show a card as won for any other reason. The album is on You (`CardAlbum`).
- `LivePainting` gives any painting on screen depth for about five seconds, or for as long as the phone is being tilted, then stops drawing. The city stops the same way.
- `Sheet` is the only pop-up shape: from the foot, pulled down to close. The owl and the reading settings follow it.
- While reading, both bars leave on the way down the page and come back on the way up, on a tap, or at the end.
- The home stage in 3D is `TimeFlight` (three.js): gates, lamps and a causeway between the paintings. It is an enhancement over the plain paintings of `TimeStream`, which stay when WebGL, data or motion say no.

- **Nothing is said twice.** A fact, a control or a list has one home. Before adding a section, find the screen whose job it is. No teaser rows of another screen's content.
- **The flight to a capital** (`components/world/flight.ts`, `useCapitalFlight.tsx`; started by `World3D`'s `dive`) takes 4.2 s the first time in a visit, 2.8 s after that and 2.6 s on a phone. The mouse, or a finger, looks around; a click, tap or key skips it. The picture in the gate is drawn exactly where `TravelVeil` will draw it, so keep the two crops the same (`cover`, 50% 25%). Reduced motion goes straight to the page.
- **The towns** show the kind of building an age and region is known for, not a survey of the real place. Blender models and lights them ahead of time (`blender -b --python scripts/cities/build.py -- <id>`, about a minute each) into `public/models/cities/<id>.city`, about 2 MB; `components/world/city.ts` reads them and `cityShaders.ts` adds colour, stone grain and the sun. A new empire needs a line in `components/world/cities.json`, a place in `raise_town` (`scripts/cities/places.py`) and a build, or it gets the Gupta temple. The gate's size is written in both `city.ts` and `stones.py`; `write` in `build.py` and `loadCity` must agree on the format.
- **A town is fetched before it is chosen**: once a capital has been looked at for a moment, but never during the tour, with data saver or with reduced motion. If it is late, the flight waits in the clouds, and then the picture opens over them.
- **Down in the country the map stops being a map**: `uDown` swaps the printed relief for fields, haze and a sky. Nothing else about the map may change with it.
- **Every move is one picture.** A link that opens on art calls `depart` (`stores/travelStore.ts`) with that art; the destination calls `arrive`. `TravelVeil` resizes the picture between the two and settles it on `[data-travel-plate]`. Modified clicks and reduced motion navigate normally.
- **A lamp shows how far a story has got**: unlit, low (started), lit (finished). Use `LampGlyph`, never a tick or percentage. A button that opens a story carries the open book (`BookGlyph`): nobody reads a lamp as "story" on sight.

## Colour

Tokens live in `app/globals.css` (`@theme static`), with the values of each theme under `[data-theme]`. Always use a token, never a hex: a hex is right in one theme only. Token **names are roles kept from the previous system**, so read them by role, not by the word:

The table gives the dark values; the light ones sit beside them in the file.

| Token | Dark | Role |
|---|---|---|
| `limewash` | #0B0F2B | Page ground (deep indigo). |
| `limewash-deep` | #121739 | Inset areas, tracks, quiet chips. |
| `paper` | #181D45 | Raised surfaces: cards, inputs, menus. |
| `indigo` | #101537 | Bands. `indigo-night` #070A1F is the deepest layer and the scrim colour. `indigo-raised` #262C61 is hover/raised on a band. |
| `turmeric` | #FFB627 | **The single action colour** (gold): primary buttons, the selected item, progress, focus. A fill, never text. |
| `gold-ink` | #FFB627 | Gold as **text or icon**; a deep bronze by day so it stays readable. |
| `tint` | white | Hairlines and faint fills (`border-tint/15`); indigo by day. Use it instead of `white/`. |
| `on-gold` | #1B1230 | Text on a gold or madder fill. |
| `madder` | #F0584A | Bookmarks, destructive fills, error borders. `madder-ink` #FF9C8E is error and destructive **text**. |
| `ink` / `on-dark` | #FFF6E5 | Primary text (ivory). |
| `ink-soft` / `on-dark-soft` | #C3C4DE | Secondary text. |
| `ink-faint` | #9497BD | Metadata only, never body copy. |
| `line` | #2F366E | 1px borders and dividers. On art use `border-tint/15`. |
| `turmeric-soft`, `madder-soft`, `palm-soft` | dark tints | Tinted panels under ivory text. `palm` #5A62A8 is placeholder art. |

**Era colours** mark one span of the timeline. `bg-era-*` is a vivid fill under **white** text; `era-*-soft` is a dark tint for chips with `text-era-*-ink` (the bright shade) on it; `text-era-*-ink` is also the era-coloured text on any dark ground. Always go through `ERA_CLASSES` in `lib/empires.ts`. Each empire also has its own `color`; one distinct dye each, so no two that ruled together look alike. Use it as light through `lightOf`, and for an emblem, line or word through `emblemInk`, which darkens it to 4.5:1 by day.

### Contrast rules (hard, measure them)

- Body text ≥ 4.5:1, large text and UI boundaries ≥ 3:1. Measure; do not eyeball.
- **Never put `text-ink`, `text-white` or `text-on-dark` on a gold fill.** Gold and madder fills take `text-on-gold`.
- **Text over art always sits on a scrim** (`indigo-night` gradient at ≥ 0.75 alpha behind the text) or a solid/blurred chip. Never bare, however dark the painting looks.
- Never signal state with a coloured left edge or a half gradient on a card or notification. Use an even surface.

### Two themes

- The theme follows the device until the reader picks one (`stores/themeStore.ts`, `ThemeButton`). `SET_THEME` in `app/layout.tsx` applies it before first paint.
- **Night glows, day is print.** By day nothing fades, blurs or shines: solid ground, clean edges, thin ink lines. Use the `light:` variant to remove a scrim, blur or glow; `--glow` (1 or 0) scales one inside a shadow.
- **Daylight is a colour.** The ground is pale lagoon (`limewash` #E3F2F6) and white is only for things lying on it. An empire's page stands on a pale wash of its own dye (`--floor`), with its painting hung as a panorama and nothing laid over it.
- **Darken a painting with `glaze`** (it multiplies), then add only the navy scrim the words need. Navy alone turns sunsets olive.
- **Never wash a painting with a pale scrim.** By day either put the words on solid ground beside the picture (`Stage`, `EmpireHero`), or wrap picture and words in `.over-art`, which keeps the night palette in both themes (`AuthCard`, `ProsePage`, `StatusBand`).
- The map mixes its two looks in `worldShaders.ts` with `uDay`. The lands round the subcontinent run off the screen from a second, coarser sheet (`around.webp`, from `scripts/make-around.py`) that loads after the first; its source is credited on `/about/`. On wide screens by day the words stand in a sea-blue clearing. No country is marked: every land is printed alike, with no line, tint or name to show a border, and no outline of India appears in icons either. `FIT_NORTH`, `FIT_PEAKS` and `FIT_EAST` in `World3D` keep the far north and east clear of the header and the screen's edge. The north shows only because the camera looks down steeply (`PITCH`) and the sheet's top edge fades late; every page that shows the map passes a `band`. The map must hold 50 frames a second: only the look being shown is worked out, patterns come from `noiseTile()`, and `World3D` gives up sharpness before speed. No place names on the land. Pressing a capital flies to it at once; the chips only select.

## Type

- **Rozha One** (`font-title`, `text-title`, `text-display-1`, `text-display-2`): the lockup face. Empire names, story titles on title cards, page heroes. One weight (400); never fake-bold it. Indian Type Foundry.
- **Eczar** (`font-display`): section and card titles (`text-display-3` and below), and **story prose in the reader**.
- **Mukta** (`font-sans`): interface, body copy, labels.
- `hud-label`: 0.95rem semibold Mukta in sentence case, for **metadata only** (years, page counts). Never a small label above a heading that repeats it.

### Tamil

The whole app reads in English or Tamil, chosen with the button that names the other language (`LanguageButton`: header, phone home, reader bar, reader settings, reading page). The choice is `languageStore`, and it sets `lang` on the page.

- **Noto Serif Tamil** stands in for Rozha and Eczar, **Mukta Malar** for Mukta. Both come after the Latin faces in each stack, so numbers keep the Latin design.
- `:lang(ta)` in `globals.css` holds the size and spacing changes: Tamil stands taller and its words run longer. Do not set a tight line height or letter spacing on Tamil by hand.
- Every string a reader sees goes through `say("English text {0}", value)` from `useSay()`, with its Tamil in `lib/tamil.ts`. A missing entry shows English. The text of the legal pages and the consent statements stay in English on purpose, with a line in Tamil saying so; About is in both.
- Check long names at 390px: ஸ்ரீரங்கப்பட்டணம் is the longest place, பாடலிபுத்திரம் செல் the longest button.

### Readability (hard requirements)

- Body copy is **17px** with line-height 1.55–1.7. Secondary text ≥ **15px**. 13–14px is for metadata. Nothing smaller than 13px.
- Prose measure **≤ 70 characters**.
- Reader prose starts in Eczar at 68ch (`.reader-story-prose`; keep it). The reader chooses size, line height, letter spacing, page colour (including high contrast) and letter shapes (Eczar, Atkinson Hyperlegible or Lexend) in `ReaderSettings`, with a live sample. All sizes are in rem.
- Reading aids: **Listen** (`hooks/useReadAloud.ts`) reads with the device's voice and marks the sentence and word; the **line guide** (`ReadingGuide.tsx`); **Keep pages still** turns off page and room motion. Reader controls never fade out on a timer.
- Sentence case everywhere. No "→" glued onto button text.

## Layout

- **Supported canvas: 360px phones to 2560px monitors**, plus short landscape phones (about 740×360). No horizontal scroll, touch targets ≥ 44px, and wide screens are filled (art scales up, rails show more tiles, grids add columns).
- Width: `page-shell` with `px-4 sm:px-6` inside it. Breakpoints: Tailwind defaults plus `3xl` (1800px) and `4xl` (2400px).
- The navbar is sticky, 4rem tall and translucent. A stage that should run under it starts with `-mt-16` and pads its own content down.
- **Wide screens and laptops read a book.** From 70rem × 36rem the reader is `BookSpread`: facing pages set with CSS columns, never a scrollbar, art filling the left page, a leaf that turns. Type grows with the book so the measure holds. Smaller screens, and readers who choose "Scrolling page", get `PageView`.
- **No spread is left nearly bare.** `fit()` in `BookSpread` measures each part out of sight and, in this order, sets the text slightly closer, shortens a tall picture, or shares a short ending across the last pages. Large or loose text settings are never overridden.
- **Pages are the book's, parts are the story's.** The foot of the book counts real pages ("8 of 18") and changes with screen and text size. A saved place, a bookmark and the arc point to one of the story's parts, so they say "Part 4".

## Shape and surface

- Radius: **card** 20px (`rounded-[var(--radius-card)]`) > tile 14px (`rounded-[0.875rem]`) > **control** 12px > **chip** full. Arches belong to the library doors only.
- **Story art is painted 3:4 portrait.** Show it 3:4 or filling a page; if a crop is unavoidable use `object-[50%_25%]` so nobody loses their head. Empire paintings are landscape.
- Resting surfaces: `bg-paper border border-line`, or on art `bg-indigo-night/45 backdrop-blur-sm border border-white/15`. Shadows: `shadow-lift` (hover), `shadow-float` (menus, dialogs), `shadow-select` (the gold halo on the one selected thing).
- `blockprint-edge` is retired; remove it where you touch it.

## Components

| Pattern | File |
|---|---|
| Home on an upright phone: paintings in the order of time | `components/home/TimeStream.tsx` |
| Home everywhere else, and the phone's second view: map, time, dive | `components/home/Voyage.tsx`, `TimeLoom.tsx`, `components/world/` |
| Travel through time | `components/time/TimeTravel.tsx`, `components/world/ships.ts` |
| Transition between screens | `components/fx/TravelVeil.tsx`, `stores/travelStore.ts` |
| Open book, its room and page arc | `components/reader/BookSpread.tsx`, `ReadingRoom.tsx`, `HourArc.tsx` |
| Story arc, and the phone's deck of stories | `components/stories/StoryArc.tsx`, `StoryDeck.tsx` |
| Phone: capital in the hand, book, ending, cards | `components/world/CityInHand.tsx`, `components/reader/PhoneBook.tsx`, `PhoneFinish.tsx`, `components/stories/PaintedCard.tsx`, `components/profile/CardAlbum.tsx` |
| Phone tab bar and pull-up sheet | `components/layout/PhoneDock.tsx`, `components/ui/Sheet.tsx` |
| Each empire's drawn plate | `components/stories/EmpirePlate.tsx` |
| Empire emblems, lamp and tool glyphs | `components/icons/` |
| Page turn | `components/reader/PageLeaf.tsx` |
| Theme | `stores/themeStore.ts`, `components/layout/ThemeButton.tsx` |
| App icon | `components/brand/BrandMark.tsx` (copies: `app/icon.svg`, `app/favicon.ico/route.ts`, `app/apple-icon.png`, `public/icons/`) |
| Capitals, weather, map projection | `lib/geo.ts` |
| WebGL key art, tile tilt | `components/fx/` |
| Buttons | `components/ui/button.tsx` |
| Navbar / Footer | `components/layout/` |
| Empire doorway | `components/empires/EmpireCard.tsx` |
| Story tile (profile shelf) | `components/stories/StoryCard.tsx` |
| Era and year helpers | `lib/empires.ts` |
| Story helpers (`pageTotal`, `storyCover`) | `lib/stories.ts` |

Buttons: `primary` (gold, one per view; lead with a filled `Play` icon when it starts or resumes reading), `outline` (translucent, for secondary actions on any ground), `outline-dark` (on art, add `bg-indigo-night/45 backdrop-blur-sm`), `ghost`/`ghost-dark` (icon buttons in toolbars and menu rows only), `danger`, `link`. Sizes `sm` 36px, `md` 44px, `lg` 56px.

**Icons.** The brand mark is an open book under a lamp flame in a temple doorway. Toolbar and nav glyphs come from `components/icons/Glyphs.tsx` (24px grid, 1.75 stroke, one solid part); lucide is only for everyday controls such as close, search and chevrons.

**Listening (`Storytime`)** is a slow film of the story's paintings, on the night palette in both themes. The painting fills an upright phone and stands full height beside the words when the screen is on its side. `MovingPainting` travels across it in step with the voice, so the edges a phone crops are seen too; paintings dissolve into each other. Under a full-screen painting the controls fade after 4.5 seconds and only the spoken line stays; wherever the full words show, the controls stay. Parts are chosen from a strip of their paintings. The words and title follow the language of the voice, not of the site.

## Imagery

- **Empire art is our own**: `/images/capitals/<id>.jpg` (1920×1080) and `<id>-tall.webp` (1600×2000, for phones, through `tallArt()` and always `unoptimized`, since the server is slow to resize; `--tall` renders only these), both rendered from the empire's 3D capital by `blender -b --python scripts/cities/portrait.py -- [id]`. One light, lens and air for all, with an hour of the day each (`HOUR`). Never use stock or found pictures, or any whose maker is not recorded. After rendering, run `node scripts/make-depth.mjs --force`.
- **Covers in the arc and on tiles** go through `StoryCover`, which uses small WebP copies in `public/images/covers`. After publishing stories, run `node scripts/make-covers.mjs --api <backend>` before deploying; without it a new cover still shows, but slowly the first time.
- Story art is large (about 3 MB PNGs from the backend, or local files under `/images/stories/`). **In tiles and cards, always render it through `next/image`** with an accurate `sizes` so it is resized. `next/image` throws on hosts outside `next.config.ts` `remotePatterns`, so pass `unoptimized={!canOptimiseImage(src)}` (`lib/stories.ts`). The one exception is full-page art inside the reader, which may be a plain `<img>` because it can come from a local backend over http.
- **Drawn plates:** `EmpirePlate` is one vector scene per empire: on the map at the chosen capital, beside the empire's name, behind a library door on hover, and in for any story without a painting. A new empire needs a scene there; until then it shows its emblem. Buildings and objects only, never gods or real people.
- **Page borders:** `PageOrnament` prints one repeat per empire (`MOTIFS`) down the outer margin and along the top, with the emblem in the corners. It stays inside the margin, under no words, and the high-contrast page has none. A new empire needs a motif there.
- **A story's opening:** `components/reader/LivingPainting.tsx` (canvas), `TitleStage.tsx` (where the painting stands; shapes in `.title-art`) and `TitleView` (the words, each on a `data-cue`). By night a lamp lights the figures, then the room; by day the colour soaks up through the paper. It waits for the first-story notice and for a travelling picture to land, runs short for a story already seen this visit or half read, and any key or touch brings everything in at once. Unread stories are linked without `?page=` so that they open here; half-read ones go straight to their page. The painting keeps swaying gently afterwards: "Keep pages still" in the reading settings, and reduced motion, turn all of it off and show the plain picture.
- **Look inside** (`components/reader/LookInside.tsx`, drawn by `components/fx/SceneCanvas.tsx`): a page's painting leans with the mouse, and its button opens it full size to tilt, drag and step closer. The plain picture always stays underneath. The viewer is dark by day too, so its text is set in ivory, not `ink`. An iPhone or iPad puts its own permission question over the picture, so it is asked only from the **Tilt** button inside. Each picture's depth is `public/images/scenes/<empire>/<story>-<page>.webp`, made by `make-depth.mjs --api`; one without it moves as a flat sheet.
- **Depth for the opening** comes from `<picture>-front.webp` beside each cover and empire painting: outline of what stands in front on the left half, softened depth on the right. After `make-covers.mjs`, or after adding an empire painting, run `node scripts/make-depth.mjs` (macOS only: it uses Apple's Vision). Without the file the picture still opens, but moves as one flat sheet.
- **Home on a phone** (`TimeStream`, styles `.stream-*`) is its own design, not the map made small. One empire fills the screen and a swipe up goes forward in time. The year stands in open sky and rolls with the thumb; nothing ever covers it. The whole capital, from its highest roof to the foot of its gate, stands clear between the year and the words: `portrait.py` puts roof and foot at the heights in `TALL` (`lib/empires.ts`), and `fit()` sizes each picture to its own words. Keep the two in step. If a picture cannot load, the empire's colour stands in. An ordinary scroll-snap list of real links drives everything. The rail on the right jumps, the play button runs the tour, and any touch stops it. A first visit falls back from this year to the first kingdom in about three seconds. `HomeScreen` picks the home.
- **WebGL key art:** `components/fx/KeyArtCanvas.tsx` relights a painting: the pointer is a lamp, brush strokes catch it, and `weather` adds embers, rain or petals from `lib/geo.ts`. `soft` and `grade` turn it into the reading room. It is an enhancement layer only: keep the `next/image` underneath and the scrims above. It turns itself off for reduced motion, data saver, lost contexts and slow GPUs.
- **Sharpness:** canvases render at up to 2x. Lines drawn in a shader get their width from `fwidth`; MSAA does not reach them.
- **The map** (`World3D`) is real NASA relief baked into `public/images/world/relief.webp` (red height, green distance from the coast, blue rivers). Rivers are approximate and there are no borders: do not add any. On `/time` each empire instead glows softly over the lands where it was felt (`REACH` in `lib/geo.ts`: a rough middle, half-width and the years of its height). The glow has no edge and the page says it is not a border; keep both true. A new empire needs a line there. Ships (`components/world/ships.ts`) sail only in the years a route is well known for. Without WebGL it falls back to a flat map with the same buttons.
- **3D tilt:** art tiles that link somewhere spread `useTilt()` (`components/fx/useTilt.ts`) on their root, with `transform` in the tile's transition list.
- Never show `nameNative`; the data is unreliable.

## Motion

- Motion is welcome where it tells the story: a slow push-in on key art (`ken-burns`), cross-fades between selections, a title rising (`title-rise`), page turns, a title card dissolving into the first page. Durations 300–700ms for UI, 1–1.5s for art cross-fades, ease `var(--ease-page)`.
- **Content is never gated behind animation.** Anything that starts from `opacity: 0` must be a CSS animation with `both` fill or have `initial={false}`, so it is visible if JS or animation fails. No scroll-triggered reveals that hide content.
- Anything that moves on its own for more than 5 seconds has a pause control (see the stage).
- `prefers-reduced-motion` is honoured globally and by `useReducedMotion()`: no push-in, no auto-advance, instant cross-fades.
- **Hover** answers with light and a small lift: `sheen` on the gold button, `lamplight` under the pointer on pictures, the empire's dye around a door. Touch gets a slight press (`active:scale`) instead.
- **The book opens and shuts** on its boards (`BookCover`): the front when a story starts, the back when it ends. A picture travelling in from the last screen lands on the cover first. Turning a page while it opens skips the rest.
- **While time runs on the map**, each ruling empire takes a turn in front (`TURN_MS`); choosing one stops the clock.
- A page turns from its lifted corner: the crease, the mirrored back and the shading are computed per frame in `PageLeaf`, 900ms, and going back plays it in reverse. A reader can also take the sheet by its outer edge (a mouse) or anywhere on the page (a finger) and carry it: the held spot stays under the hand, the page changes only once it is let go past the spine, and the rustle (`lib/paper-sound.ts`) can be turned off in the reading settings. Words must stay selectable, so a mouse takes hold only in the margin.
- Hover on a tile: lift or `shadow-select`, image scale ≤ 1.04. No wiggle, no bounce.
- A gamepad works as arrow keys and Enter (`GamepadKeys`).

## Voice

Plain, specific, sentence case, written for a 13-year-old without talking down. Buttons say what happens ("Fly to Madurai", "Continue from part 4", "Sign in to read"). Empty and error states say what happened and what to do next. No "Oops!", no exclamation marks, no mascot chatter. The owl (`StoryOwl`) lives only inside the reader's Q&A.

## Verifying UI work

```bash
node scripts/ui-shot.mjs --url /empires/ --widths 360,390,768,1280,1920,2560,740x360 --out <dir> --full --wait "main a"
```

This launches its own headless Chromium (safe in parallel), saves screenshots, and reports horizontal overflow, console errors and failed requests per width. **Look at the screenshots.** Then `npx tsc --noEmit` and `npx eslint <your files>`.

`app/globals.css` edits are sometimes served stale by the Turbopack dev server. After editing it, confirm the new rule is in the CSS chunk the page links; if not, tell the orchestrator rather than restarting the shared dev server yourself.
