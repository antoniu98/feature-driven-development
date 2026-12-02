# Accessibility floors

These beat every aesthetic rule in this skill, sourced or not. None of the three lessons
addresses accessibility, and several of their rules can break it if applied literally
(muted grey on near-white, colour-only status, a barely-visible destructive option, reduced
body contrast). Target **WCAG 2.2 level AA** `[STD]`.

## Contrast `[STD]`

| What | Minimum | WCAG |
|---|---|---|
| Body text, < 24 px (or < 18.66 px bold) | **4.5 : 1** | 1.4.3 |
| Large text, ≥ 24 px (or ≥ 18.66 px bold) | **3 : 1** | 1.4.3 |
| UI component boundaries, focus indicators, icons that carry meaning, chart marks | **3 : 1** against adjacent colours | 1.4.11 |
| Disabled controls, pure decoration, logos | exempt | — |

- "Muted" metadata and placeholder text still need 4.5 : 1 if users must read them `[J]`.
- The least-visible tertiary button (e.g. Discard `[L1]`) still meets 4.5 : 1 for its label
  `[J]`.
- Check both themes; dark mode fails differently `[J]`.
- Check text on images and over gradients at their worst point `[J]`.

## Colour is never the only signal `[STD 1.4.1]`

Status dots, priority colours, red/green deltas, chart series: pair colour with text, icon,
shape or position. Roughly 1 in 12 men has a colour-vision deficiency `[STD]`.

## Targets `[STD]`

| Platform | Minimum target |
|---|---|
| Web (WCAG 2.5.8, AA) | 24 × 24 CSS px, or enough spacing that a 24 px circle doesn't overlap a neighbour |
| Web, comfortable (WCAG 2.5.5, AAA) | 44 × 44 CSS px |
| iOS (HIG) | 44 × 44 pt |
| Android (Material) | 48 × 48 dp |

2.5.8 exempts links inline in a sentence, controls whose size the browser sets, and targets
where the size is essential. Don't flag inline text links; a naive "everything under 24 px"
script flags nearly every link on a reading page.

Icons may be 16–24 px; their hit area is not `[J]`. Destructive and primary actions sit
apart, not side by side at minimum spacing (Fitts) `[J]`.

## Keyboard and focus `[STD]`

- Everything operable by keyboard, in a logical order (2.1.1, 2.4.3).
- Visible focus on every interactive element; never `outline: none` without a replacement
  (2.4.7). Focus not hidden under sticky headers or bottom bars (2.4.11) — relevant to the
  sticky patterns in `[L3]`.
- Modals trap focus, close on Esc, return focus to the trigger `[J][STD: ARIA APG]`.
- Skip link to main content on pages with long navigation.

## Names, roles, structure `[STD]`

- Every control has an accessible name (4.1.2). Icon-only buttons get `aria-label`; this is
  what lets you drop visible labels such as "price" `[L3]` or replace labels with icons
  `[L1]` without losing meaning.
- Link text says where it goes (2.4.4). Repeated "#" heading anchors, "click here" and
  "more" need an `aria-label` naming the target.
- Form fields have programmatic labels (3.3.2); errors are identified in text and linked to
  the field (3.3.1).
- One `h1` per page, headings in order; landmarks (`header`, `nav`, `main`).
- Images that carry meaning have alt text; decorative ones `alt=""`.
- Status messages (toasts, "Project deleted", loading done) announced via a live region
  (4.1.3).

## Motion and time `[STD]`

- Honour `prefers-reduced-motion`: no confetti bursts, slides become fades or nothing.
- Nothing flashes more than 3 times per second (2.3.1).
- Auto-moving content can be paused (2.2.2).
- Undo windows (e.g. 5 s `[L1]`): make them long enough to reach by keyboard and screen
  reader, or keep the undo reachable elsewhere (e.g. a Trash) `[J]`.

## Text and layout `[STD]`

- Usable at 200 % zoom (1.4.4) and reflows at 320 CSS px wide without horizontal scrolling
  (1.4.10).
- Survives user text-spacing overrides (1.4.12): no fixed heights on text containers.
- Truncation (`[L1]` ellipsis rule) never hides information with no way to reach the full
  value.

## Forms and auth `[STD]`

- Don't ask for the same information twice in a flow (3.3.7).
- No cognitive tests to log in; allow paste and password managers (3.3.8).
- Help in the same place on every page (3.2.6).

## Language and i18n `[J][STD]`

- Leave room for ~30 % text expansion (German, Finnish); never bake text into images.
- RTL languages mirror layout and directional icons.
- Dates, numbers and currency formatted per locale.

## How to check

- Contrast: compute ratios from the tokens; don't eyeball.
- In a browser: tab through every screen; run an automated pass (axe or Lighthouse, if
  installed locally) — automated tools catch roughly a third of issues, so the manual
  keyboard pass is not optional `[J]`.
- Mobile: check targets and with the OS text size at maximum.
