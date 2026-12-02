# Foundations

The token layer. Decide these once per app, write them into `design-rules.md`, and build
every screen from them. Numbers marked `[J]` are sensible defaults, not laws; the project's
existing tokens win.

## Grid and alignment

- Everything snaps to one layout grid: text, icons, prices, buttons, sections. Off-by-a-few
  pixels is felt even when not noticed; the screen reads less calm and less trustworthy
  `[L3]`.
- Fixed side margins, the same on every screen. Example: content starts 24 px from the left
  edge and the whole page follows it `[L3]`. Defaults `[J]`: 16 px phone, 24 px tablet and
  small desktop, a max content width (≈ 1200–1440 px for apps, ≈ 65–75 characters for
  reading text `[AD][FD]`).
- Centre a label inside its button; a mis-centred "Watch demo" is a named tell `[L1]`.

## Spacing

- One scale, used everywhere `[L1]`. Default `[J]`: 4 px base — 4, 8, 12, 16, 24, 32, 48, 64.
  (Material and most systems use a 4/8 grid `[STD]`.)
- Spacing encodes relationships: related things closer, unrelated further (Gestalt
  proximity `[STD]`). Too much white space in the wrong place disconnects a layout; good
  spacing is the right relationship, not more space `[L3]`.
- Inside a component < between components < between sections `[J]`.
- Lay out siblings with flex/grid `gap`, not per-element margins `[AD]`.

## Typography

- **One strong family is usually enough**; build hierarchy from size, weight, colour and
  line height `[L3]`. Two families only if clearly distinct roles `[FD]`. Never mixed
  random fonts and random greys `[L1]`.
- Choose the face deliberately for the subject, not the default you'd reach for on any
  project `[FD]`. Inter / Space Grotesk as the unexamined "safe" face is a tell `[AD]`.
- **A fixed type scale with named roles** `[L1]`. Example roles from `[L1]`:

  | Role | Treatment | Example |
  |---|---|---|
  | Greeting / page title | bold | "Welcome back" |
  | Supporting line | secondary colour | "Here's what's happening today" |
  | Section title | small caps or uppercase + tracking, consistent | "Recent activity" |
  | Body | regular | "Three tasks completed this week" |
  | Metadata | muted | "updated two minutes ago" |

  Default scale `[J]`: 12 · 14 · 16 · 20 · 24 · 32 (· 40 · 48 for marketing). 16 px body on
  web; 17 pt iOS body (HIG), 14–16 sp Android body `[STD]`.
- **Titles stand out without shouting**; balance size and weight with the page `[L3]`.
- **Headlines attract attention, paragraphs support understanding** `[L3]`. Body line
  height ≈ 1.4–1.6 `[J]`; tight leading makes descriptions hard to read `[L3]`.
- Small uppercase labels get a little letter spacing `[L3][AD]`. See `principles.md` §8 on
  when uppercase is allowed at all.
- Line length under ~80 characters `[FD]`; `text-wrap: balance` on headings `[AD]`.
- Tabular numerals wherever digits line up `[AD]`.
- **Text inside diagrams, charts and SVGs is type too.** A scaled-to-fit SVG shrinks its
  labels with it: measure the rendered size (font size × rendered width ÷ viewBox width),
  never the source size. Keep labels ≥ 12 px at every width; when a diagram is too wide,
  re-lay it out narrower or let it scroll in its own `overflow-x: auto` box at native size
  — never shrink it `[J]`.

## Colour

- **Restrained base + one muted accent** `[L1]`. Not a saturated blue/purple default with a
  second bright accent fighting it — that reads as a template because it is one `[L1]`.
- **Let the data carry the colour.** Chrome (nav, buttons, backgrounds, borders) is muted;
  colour is reserved for charts, statuses and things that mean something `[L1]`. A dashboard
  of coloured buttons looks cheap; the same dashboard with muted chrome and colour on data
  looks expensive `[L1]`.
- **Colour only when it symbolises something or helps an action**, not on every element
  `[L1]`. Different colours are allowed when used intentionally `[L3]`.
- **Colour supports the product, never overpowers it.** Too-saturated colour lowers
  readability and weakens hierarchy because too much competes `[L3]`. Fit the palette to the
  subject: fresh organic food got a softer, natural palette `[L3]`.
- **Semantic colours are separate from the accent**: success, warning, danger, info
  `[AD]`. One meaning per hue, app-wide `[J]`.
- **Don't mix encodings for one dimension**: if priority is the coloured dot, status is
  text, not a second colour system `[L1]`.
- Neutrals with a slight hue bias toward the accent look intentional; pure mid-grey looks
  unconsidered `[AD]`.
- Palette shape `[J]`: background, surface, border, text-primary, text-secondary,
  text-muted, accent, accent-contrast, + 4 semantic. Name tokens by role (`text-muted`),
  not value (`grey-500`).
- Contrast floors in `accessibility.md` apply to every pair. Never status by colour alone.

## Icons

- **One real icon set**, never emoji as UI: Phosphor, Lucide (Feather also named) `[L1]`.
  The fastest fix and among the most important, because a set holds sizing, shape and
  colour consistent `[L1]`. Swap meaning-for-meaning (emoji delete → delete icon) `[L1]`.
- **One visual logic**: don't mix heavy and light, filled and outlined `[L3]`. Pick one
  stroke weight and one style; filled only as the "selected" state of an outline icon
  `[J][STD: Material, SF Symbols convention]`.
- **Icons can replace labels** where the meaning is unambiguous (a date, a currency, a
  company) `[L1]`; keep an accessible name and a tooltip for anything less obvious `[STD]`.
- **Icons over imagery** sit on a container with enough contrast and a thin outline so they
  survive any image `[L3]`, or on a solid circle `[L1]`.
- Sizes `[J]`: 16 / 20 / 24, aligned to text cap height; touch targets bigger than the glyph
  (`accessibility.md`).

## Radius

- **One radius language.** Never square buttons beside circular ones; never feature boxes
  with different radii `[L1]`. Attio uses one "squarish-circularish" shape for every button
  `[L1]`.
- Radius by role, not one value on everything `[FD]`: e.g. small (inputs, buttons, chips),
  medium (cards, panels), large (sheets, modals); nested radius = outer − padding `[J]`.

## Elevation, borders, dividers

- Near-white, thin-bordered, shadowless is the premium-SaaS default `[L1]`. Border, fill,
  radius and shadow each mark something as a separate object — apply by role, not to every
  block `[AD]`. The same soft grey shadow under every identical card is a generated tell
  `[FD]`.
- Glow shadows are a tell `[L1]`.
- **Dividers are subtle.** Heavy dark dividers chop the page into harsh blocks instead of
  one experience `[L3]`. Prefer spacing over a rule where spacing suffices `[J]`.
- Elevation levels `[J]`: 0 flat · 1 raised (sticky bars, cards that slide) · 2 overlay
  (menus, popovers) · 3 modal. Shadow only from level 1 up.

## Motion

- **Motion must tell the user something** `[L1]`. Allowed: skeleton shimmer while loading
  `[L1]`; completion moments (tick, confetti at milestones) `[L1]`; transitions that show
  what changed in response to an action (open, expand, slide, reorder) `[FD]`; a card sliding
  over an image or a title moving into a sticky nav to keep context `[L3]`.
- **Not allowed in product UI**: scroll-jacking, elements flying in, parallax, fade-ins on
  sections, hover effects on every card `[L1][FD]`.
- Prefer "Load more" to infinite scroll: user control, a reachable footer, lighter on the
  machine `[L1]`.
- Durations `[J][STD: Material motion]`: 100–150 ms for small state changes, 200–300 ms for
  panels and sheets, ease-out entering, ease-in leaving. Always honour
  `prefers-reduced-motion` `[STD]`.

## Dark mode

- Define every colour as a token with both themes; no colour defined only in one theme
  `[AD]`. Don't just invert: keep contrast, keep the accent working on both backgrounds
  `[AD]`.
- Dark surfaces are dark grey, not pure black, with elevation shown by lighter surfaces
  rather than shadows `[STD: Material]`. Desaturate the accent slightly for dark `[J]`.

## Imagery

- **Clear focal point on the product**, not hands or props `[L3]`.
- **Shows what is actually sold** (sold by weight → not one strawberry) `[L3]`.
- **Honest to the subject**: fresh food looks natural, not on an artificial pink backdrop `[L3]`.
- **Consistent across the catalog**: same background, lighting, framing — a strong photo
  that breaks the grid's consistency loses to a plainer one that fits `[L3]`.
- Real product screenshots, never stock photos, on marketing pages `[L1]`.

## Tokens: the deliverable

Write the tokens as named values in the project's native form (CSS custom properties,
Tailwind theme, a `theme.ts`, SwiftUI/Compose theme) and in `design-rules.md`. Every
component reads tokens; no literal colours, sizes or radii in component code `[J][AD]`.
