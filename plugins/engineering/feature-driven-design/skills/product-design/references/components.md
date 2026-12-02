# Components and patterns

## Buttons: weight encodes how much you want the action taken

Three tiers, from Attio's email composer `[L1]`:

| Tier | Treatment | Use for | Example |
|---|---|---|---|
| Primary | filled accent | the one action the screen exists for | Send email |
| Secondary | neutral / outlined | supporting actions on that screen | Save draft |
| Tertiary | least visible (text) | choices rather than progress | Discard |

- **One primary per screen or region** `[L1][J]`.
- **The primary action is softened, not shouting.** An all-caps, oversized Add to Cart
  "shouts"; refine it while keeping it the strongest element `[L3]`.
- **Label = exactly what happens**, active verb: "Save changes", not "Submit" `[FD]`; the
  same verb produces the same-verb toast `[FD]`.
- **Put the consequence on the button when it removes doubt**: the total price inside Add
  to Cart, so users know what they'll pay before clicking `[L3]`.
- **Destructive actions**: tertiary or separated by distance until the confirm step, where
  the confirm is the danger-coloured primary `[J]`. Never the loudest thing on a normal
  screen. See `states-and-flows.md` § Destructive.
- One height per size step, written in the rules doc `[L1]`. Same radius everywhere `[L1]`.
- States: default, hover, pressed, focus-visible, disabled, loading. A loading button keeps
  its width and shows progress inside `[J]`.

## Cards and lists

Where AI is worst: it dumps every button, chip and timestamp into each row `[L1]`.

- **Collapse the row of buttons into an overflow (⋯) menu** `[L1]`.
- **Turn text chips into icons** where meaning survives `[L1]`.
- **Push the number that matters to one place** (the right edge) and move everything else
  out of the way. Same information, a third of the noise `[L1]`.
- **Colour only what matters**: a high-priority bug deserves a signal, not alongside four
  other buttons in four other colours. A small dot for status *or* priority, not both as
  colour `[L1]`.
- Repeated items share edges, baselines and inner padding; recurring elements sit in the
  same place on each `[AD]`.
- **Not everything is a card.** Identical rounded cards for all content is a tell `[FD]`. A
  plain list with dividers or spacing is often better `[J]`.
- **Design for ugly data**: long names truncate with an ellipsis (decide the rule, e.g. after
  ~15 characters, or by width) `[L1]`; numbers with 1 and 7 digits; missing avatar; zero
  items `[L1][J]`. Full value available on hover or detail `[J]`.

## Containers: page, panel, modal

- Match the container to the content: four fields in an empty slide-out panel → a centred
  modal is better `[L1]`.
- Rules of thumb `[J]`:
  - **Modal**: short, focused, blocking decision or small form; one task; always
    escapable.
  - **Side panel / drawer**: inspect or edit an item while keeping the list in context.
  - **Full page**: long forms, multi-step flows, anything users will bookmark or share.
  - **Bottom sheet** (mobile): contextual actions and short forms.
  - **Popover / menu**: a handful of choices, no input beyond selection.
- Never a modal on a modal `[J]`.

## Forms

All `[STD]` / `[J]` unless tagged; none of the three lessons covers forms in depth.

- Visible label above each field; placeholder is an example, never the label.
- Group related fields; one column for most forms; logical order matching the user's mental
  model (Nielsen: match the real world).
- Mark the minority: if most fields are required, mark optional ones.
- Right input type (email, tel, number, date) so mobile keyboards help.
- Validate on blur, not every keystroke; re-validate on change after an error.
- Errors: next to the field, say what's wrong and how to fix it, no apology, never vague
  `[FD]`. Keep the user's input.
- Disable submit only with a visible reason; better, allow submit and show what's missing.
- **Paired controls are labelled consistently**: if one value has a label, its neighbour
  does too `[L3]`.
- **Preset common choices** beside a custom input (500 g / 1 kg / 2 kg + stepper), based on
  real usage data where available `[L3]`.
- **Units inside the control** (kg in the quantity selector) `[L3]`.
- **Controls that work together sit together**: quantity next to Add to Cart, because users
  choose how much and then add `[L3]`.

## Tables and data-dense views

- Text left-aligned, numbers right-aligned with tabular numerals `[STD][AD]`.
- Make rows scannable: status as a coloured pill/chip on the data, chrome grey (Airtable)
  `[L1]`.
- Summary before detail; encode state in form (pill, chip, severity stripe), not only in
  numbers `[AD]`.
- Sticky header; sort and filter where columns invite it; filters appear when the browsing
  intent exists `[L1]`; a legend when filters aren't self-explanatory `[L1]`.
- Row actions in an overflow menu; bulk actions appear on selection `[J]`.
- Empty, loading (skeleton rows) and error states for the table itself
  (`states-and-flows.md`).

## Navigation

- Sticky top or side navigation keeps context on long pages. On a scrolling detail page the
  product title can move into the sticky nav once the hero image is gone, so the user never
  loses context `[L3]`.
- **Sticky bottom action area** on long mobile pages so the main action is available when
  the user decides, wherever that is `[L3]`.
- Navigation icons on top of imagery need a container (`foundations.md` § Icons) `[L3]`.
- Current location always visible (active state, title, breadcrumb for deep hierarchies)
  `[STD]`.
- Mobile: bottom tab bar for 3–5 top-level destinations (HIG / Material) `[STD]`.
- **Mega menu** on marketing navs signals depth worth exploring `[L1]`.

## Badges, labels, chips

- Quick to scan, understood instantly: "20% off", not "20% off discount" plus an icon `[L3]`.
- Don't steal attention from the product `[L3]`.
- Not as decoration above every heading `[FD]`.

## Trust signals placement

- **Put information where the user needs it most.** Rating next to the product title answers
  "what is it, and can I trust it?" together `[L3]`.
- **Price early**, unless the product/audience context argues otherwise `[L3]`.
- **Title describes the product only**; variable attributes (quantity) live in their control,
  or the title becomes misleading ("Strawberries 1 kg" with a quantity selector) `[L3]`.

## Dashboards

- Don't repeat the same four KPI cards on every page; AI does this because it doesn't
  remember what it already built `[L1]`. Each dashboard answers its one question.
- Big-number tiles only when those numbers are the point `[AD]`.
- Charts carry the colour; chrome stays muted `[L1]`. Chart craft → `dataviz` skill.
- **A value tracker** for B2B: show what the product achieved for them this period (hours
  saved, tasks automated, leads found, revenue). Buyers must justify the subscription; left
  to guess, they guess low `[L1]`. See `states-and-flows.md` § Value.

## Copy inside components

- Name things by what users understand, not how the system is built ("notifications", not
  "webhook config") `[FD]`.
- Sentence case, plain verbs, no filler `[FD]`.
- Errors: what went wrong + how to fix it; empty screens invite an action `[FD]`.
- One verb per action across the whole app, written in the rules doc `[L1]`.
