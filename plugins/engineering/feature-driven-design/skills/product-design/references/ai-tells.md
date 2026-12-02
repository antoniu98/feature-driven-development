# AI tells

What marks an interface as generated. People who look at software all day spot these
instantly, and each one survives at lower intensity even in good output `[L1]`. Most fixes
take under an hour `[L1]`.

The root cause is one thing: AI optimises for a screen that **looks finished**; you need one
that helps someone **finish something** `[L1]`.

## In the app

| Tell | Fix | Source |
|---|---|---|
| Emoji as icons or decoration | One real icon set (Phosphor, Lucide), swapped meaning-for-meaning | `[L1]` |
| Saturated blue/purple default + a second bright accent fighting it | Restrained base, one muted accent; colour only on data and status | `[L1]` |
| Glow shadows, clashing gradients | Thin borders, flat or one subtle elevation by role | `[L1]` |
| Mixed font sizes / families, random greys | One family, a fixed type scale with named roles | `[L1][L3]` |
| Mixed radii (square and pill buttons together, boxes with different radii) | One radius language by role | `[L1]` |
| Off-centre labels, near-misses on alignment | One grid, consistent margins | `[L1][L3]` |
| The same four KPI cards on dashboard, analytics and billing | Each page answers one question | `[L1]` |
| Cards overloaded with buttons, chips, timestamps | Overflow menu, chips → icons, one key number | `[L1]` |
| Colour on every status, priority and button at once | Colour only what symbolises something; one encoding per dimension | `[L1]` |
| Empty slide-out panels for tiny forms | Container matches content (modal for four fields) | `[L1]` |
| Tidy demo data only | Design for ugly data: truncation, empty, loading, error | `[L1]` |
| Happy path only — no status, undo, recovery ("design theater") | States matrix, the three questions in every flow | `[L2]` |
| 80 screens that don't agree (same situation, different pattern; Delete vs Remove) | One pattern per situation, one verb per action, a written rules doc | `[L1][L2]` |
| Heavy dark dividers | Subtle dividers or spacing | `[L3]` |
| Icons of mixed style (filled + outlined, heavy + light) | One icon logic | `[L3]` |
| Shouting primary button (all caps, oversized) | Softened, still the strongest element | `[L3]` |
| Verbose badges ("20% off discount" + icon) | "20% off" | `[L3]` |
| Identical rounded cards with the same soft grey shadow everywhere | Card styling by role; lists where content is a list | `[FD][AD]` |
| Tracked-out ALL-CAPS eyebrow above every heading | Sentence case; uppercase only for a real structural role | `[FD]` |
| One word in a headline accented (italic, colour) | Let the whole headline work | `[FD]` |
| 01 / 02 / 03 markers on content that isn't a sequence | Numbering only for real sequences | `[FD][AD]` |
| Fade-and-slide-up on every section, hover effects on every card | Motion only when it tells the user something | `[L1][FD]` |
| Everything centred | Left-aligned reading content; centre only short, deliberate moments | `[AD]` |
| Unexamined "safe" face (Inter, Space Grotesk) | A face chosen for the subject | `[AD][FD]` |
| Copy that sells ("Supercharge your workflow", "blazing fast", rocket emoji) | Plain, specific, user-side language | `[L1][FD]` |
| Meta strings joined with middle dots, "→" on every link, spaced em-dash labels | Plain labels and punctuation | `[FD]` |

## On the landing page

| Tell | Fix | Source |
|---|---|---|
| Alternating text-left / image-right sections | Stacked, breathing hero; varied layout by content | `[L1]` |
| Stock photos | Cropped real product screenshots | `[L1]` |
| Different CTA labels for the same action | One label everywhere | `[L1]` |
| Separate marketing palette | Same visual system as the app | `[L1]` |
| Row of four identical feature cards | Bento grid | `[L1]` |
| Purple-to-blue gradient hero; big-number-plus-gradient hero by default | A hero that opens with the most characteristic thing in the subject's world | `[AD][FD]` |
| Describes features ("collect and analyse data") | Promises outcomes ("turn your data into decisions") | `[L1]` |

## Visual clusters to avoid when the brief is open `[FD][AD]`

All legitimate for some briefs, but defaults rather than choices:

1. Warm cream background (≈ #F4F1EA), high-contrast serif display, terracotta accent (≈ #D97757).
2. Near-black background with one acid-green or vermilion accent.
3. Broadsheet layout: hairline rules, zero radius, dense columns.
4. The SaaS card kit: identical rounded cards, one radius, the same soft shadow, gradient washes.
5. Template chrome: eyebrows everywhere, monospace for small data labels, tinted near-black for black.

## The self-test

Ask of any design: **if I gave a similar prompt for a different product, would I get this
same screen?** If yes, the part that would repeat is a default, not a choice — change it for
this subject `[FD]`.
