# Layout check: find and fix broken layout before the user sees it

Text outside its button, menu items past the menu box, a card wider than the page: these are
easy to spot and cost trust fast `[J]`. This check finds them by measuring the rendered page,
fixes them, and measures again. It runs by itself; don't ask before fixing.

Run it after **each new screen or component** is built, and once more on the whole screen
before showing anything.

## 1. Stress the page first

Tidy demo data hides these bugs `[L1]`. Before probing, put the worst realistic data on the
page (for a mockup, a "stress" state in the state switcher, kept outside the design):

- a 200-character name and a 40-character word with no spaces
- the longest label a button, tab, badge or menu item could get (and a translation ~40 % longer)
- 0, negative and 10-digit numbers; many items (menus and lists at their maximum)
- missing image; a user-set larger text size

## 2. Probe, per viewport

For each screen, state and width (≈ 1280 desktop and 375 phone, plus 320 once per screen
`[STD]` WCAG 1.4.10):

1. Resize the browser (built-in browser: `resize_window` presets `desktop` / `mobile`) and
   reload. Reset to `desktop` when finished.
2. Read `scripts/layout-probe.js` (this skill's directory) and pass its whole content as the
   expression to the browser's JavaScript tool. It returns compact JSON:
   `{viewport, scanned, total, open_dialogs, unchecked_controls, issues:[{type, severity, el, detail, text}]}`.
3. Mark anything that is not part of the design (a mockup's state switcher, dev toolbars)
   with `data-probe-ignore`; the probe skips it.
4. Check `open_dialogs` against the state you are probing: 0 unless the state is a dialog
   state, then 1. `unchecked_controls` counts controls off screen, which could not be
   hit-tested; when it is above 0, scroll them into view and probe again.
5. Run it on every open state of a popup too (menu open, dialog open, toast showing),
   not only on the page at rest: a popup's own items can be the ones nobody can click.

| Issue type | Means | Severity |
|---|---|---|
| `page-h-scroll` | the page scrolls sideways | high |
| `overflows-box`, `overflows-box-y` | content larger than its own box | high |
| `clipped-text`, `clipped-content` | `overflow: hidden` is cutting content off | high |
| `sticks-out-of-parent` | a child extends past its parent's edge (menu item past the menu) | high |
| `off-viewport` | part of an element is off screen | high |
| `overlap` | two siblings draw over each other | high |
| `covered` | a click at the control's centre lands on something else (a stray scrim, a toast, a sticky bar), or the control has `pointer-events: none`. Controls behind the one open dialog, or under an open menu or popover, are covered on purpose and not reported | high |
| `stacked-dialogs` | more than one dialog open at once: usually every state showing because the state switcher depends on a script that did not run | high |
| `truncated` | ellipsis in use; the full value must be reachable (tooltip, expand, detail view) `[STD]` | low |
| `small-text` | rendered text under 12 px, SVG text included | low |
| `small-target` | button, input or link under 24 × 24 px `[STD]` | low |

The probe reports deepest culprits first and caps at 40 issues. It sees structure, not looks,
so it can't tell that a layout is ugly or that colours clash. That is the screenshot's job
(§ 4).

## 3. Fix, then probe again

Fix every high issue and the low ones that apply, without asking. Fix the **cause**:

| Symptom | Fix |
|---|---|
| Long text escapes a flex or grid child | `min-width: 0` on the child, `overflow-wrap: anywhere` on the text |
| Button label outside the button | let the button grow (`min-width` + padding, not fixed `width`/`height`), allow the label to wrap, or shorten the copy |
| Menu items past the menu box | menu `min-width: max-content` with `max-width` and `max-height` + `overflow: auto`, or wrap/truncate items by rule |
| Row of items wider than the page | `flex-wrap: wrap`, or move extras into an overflow menu `[L1]` |
| Fixed-height box cuts text | drop the fixed height (`min-height`) `[STD]` WCAG 1.4.12 |
| Wide table, code or diagram | its own `overflow-x: auto` box, or re-lay out narrower (`foundations.md` § Typography) |
| Truncated with no way to the full value | add the full value on hover/focus or in a detail view |
| Toast or sticky bar over a control | place it where it covers no control, or reserve room for it (`padding-bottom` on the page) |
| Stray scrim or layer over the page | show it only in the state it belongs to; a dialog gets `role="dialog"` and `aria-modal="true"`, so its scrim reads as intended |
| Several dialogs open at once | switch states with HTML and CSS (radio inputs and `:checked`), so exactly one state shows with or without scripts |

Not a fix: adding `overflow: hidden` to make the report go quiet, shrinking text below 12 px,
or deleting the stress data.

Re-run the probe on the same screen, state and width. Stop when `total` is 0 for the high
issues. **Maximum 3 rounds.** If high issues remain, stop and report each one with what was
tried; don't loop.

## 4. One look per screen

When the probe is clean, take **one screenshot per viewport** of the finished screen (and of
the stress state) and look for what measuring misses: cramped or uneven spacing, misaligned
edges, clashing colour, an element that technically fits but looks wrong. Fix those too.
Don't screenshot on every probe round; the JSON is the cheap signal.

## 5. Say what happened

One line in the hand-off: how many issues were found and fixed, which widths and states were
covered, and any low issue left on purpose with the reason. "Clean" means the probe reported
none at the widths and states you ran, nothing more.
