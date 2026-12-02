# Design rules: <App name>

One page. Every screen and every AI session follows these. Paste this file into any AI
builder with "these are the rules". Change a rule here first, then in the code.

## Product

- **For**: <who>
- **Job**: <the one job the product does for them>
- **Feel**: <3 words, e.g. calm, precise, trustworthy>
- **Signature**: <the one distinctive thing: a typeface, an accent, an interaction>

## Pages and their one question

| Page | Answers / completes | Primary action |
|---|---|---|
| <Dashboard> | <What needs my attention today?> | <…> |

## Tokens

**Spacing** (px): 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64. Side margin: 16 phone / 24 desktop.

**Type** (family: <name>, fallback <stack>)

| Role | Size / line height | Weight | Colour token |
|---|---|---|---|
| Page title | 24 / 32 | 600 | text-primary |
| Section title | 16 / 24 | 600 | text-primary |
| Body | 16 / 24 | 400 | text-primary |
| Secondary | 14 / 20 | 400 | text-secondary |
| Metadata | 12 / 16 | 400 | text-muted |

**Colour** (role → light / dark; every text pair ≥ 4.5 : 1)

| Token | Light | Dark | Use |
|---|---|---|---|
| bg | | | page |
| surface | | | panels, cards |
| border | | | 1 px borders, dividers |
| text-primary / -secondary / -muted | | | text |
| accent | | | primary action, selection, focus |
| success / warning / danger / info | | | status only, always with text or icon |

Colour goes on data, status and the primary action. Chrome stays neutral.

**Radius**: small <6> (inputs, buttons, chips) · medium <10> (cards, panels) · large <16> (sheets, modals).

**Elevation**: flat by default; shadow only for sticky bars, menus, modals.

**Icons**: <Lucide | Phosphor>, <outline>, stroke <1.5>, sizes 16 / 20 / 24. No emoji in UI.

**Motion**: 120 ms state changes, 240 ms panels; ease-out in, ease-in out; nothing ambient;
reduced motion → none.

## Components

- **Buttons**: primary (filled accent, one per screen) · secondary (outlined) · tertiary
  (text). Heights 32 / 40 / 48. Labels are verbs.
- **Lists/cards**: actions in ⋯ menu; one key value right-aligned; truncate at <width> with
  ellipsis, full value on hover/detail.
- **Containers**: modal for ≤ <5> fields or one decision; side panel to inspect/edit an item
  in context; page for long or multi-step.

## Words

| Action | Always | Never |
|---|---|---|
| remove permanently | Delete | Remove, Trash, Erase |
| <…> | | |

Sentence case. Errors: what happened + how to fix. Toasts repeat the button's verb
("Publish" → "Published").

## States every screen designs

Empty (first use / no results) · loading (skeleton) · error (with recovery action) ·
offline · limit reached (with path to unblock) · success · ugly data.

## Destructive actions

Confirm naming the object and what's lost; type the name for <irreversible list>; then show
"<Thing> deleted" with undo for <5> s.

## Accessibility floors

4.5 : 1 text, 3 : 1 UI; never colour alone; targets ≥ 24 px web / 44 pt iOS / 48 dp Android;
visible focus; every icon button named.
