# Sources

What each tag means, what the source covers, and what it doesn't. Read this when a rule's
strength matters: a sourced claim is a practitioner's opinion unless marked `[STD]`.

## `[L1]` How I Design SaaS That Looks Expensive

Olly Rosewell, video 28:38, published 2026-08-01.

- **Covers**: undoing AI defaults (icons, colour, layout, cards), the laws (subtract, write
  rules down, hierarchy, intent, ugly data), onboarding, perceived speed, value tracker,
  ethical friction and completion, animation, landing pages, using references.
- **Examples**: Stripe, Attio, Basecamp, Airtable, LinkedIn, Supabase, PostHog, Paper Schedule.
- **Limits**: figures uncited (88 % abandon after one poor experience; 7 % conversion loss
  per second). No accessibility. Approves examples that break its own colour rule.
  Typography covered only lightly.

## `[L2]` The Psychology of Premium Apps

Tim Gabe, video 10:12, published 2026-10-15.

- **Covers**: the commodity ceiling; premium as evidence in three places (what AI leaves
  out, the product as one whole, failure handling); design theater; service recovery
  paradox; Undertone and crypto-card case studies.
- **Limits**: no study is cited by name; figures (≈ a quarter of AI reasoning lost, +60 %
  accounts, +79 % loaded money, a third quit after one bad experience) are the speaker's
  report, effects not isolated. The York nav-bar study is applied by analogy.

## `[L3]` Product page redesign: 15 mistakes and 3 improvements

uxpeak, video 13:32, published 2026-08-27.

- **Covers**: images in a system, grid, colour, one font family, labels and badges, title vs
  paragraph, rating placement, icon consistency, dividers, spacing, the buying area, sticky
  card and action area, preset quantities.
- **Limits**: one mobile fresh-food product page; visual-only details not reproducible in
  text; no testing or data cited; "reduce body contrast" needs the WCAG floor.

## `[FD]` frontend-design (Claude plugin)

Claude's official skill for distinctive visual design on new UI. Covers aesthetic direction,
typography choice, the generated-design clusters, a plan → review → build → critique loop,
restraint, and UI copywriting. Biased toward distinctive marketing and editorial pages; says
little about product UX, states or flows.

## `[AD]` artifact-design (Claude built-in)

Claude's fundamentals for Artifact pages: respecting an existing design system, theme tokens
and dark mode, layout with `gap`, consistent repeated elements, selective card styling,
copy, dashboards. Platform-specific rules (CSP, safe-area insets) are not carried over.

## `[STD]` Standards

- WCAG 2.2 (W3C) — contrast, targets, focus, names, motion, reflow.
- Apple Human Interface Guidelines — 44 pt targets, platform conventions.
- Material Design 3 — 48 dp targets, 4/8 grid, elevation in dark theme, motion durations.
- Nielsen's 10 usability heuristics; Fitts's, Hick's and Jakob's laws; Gestalt principles.

## `[J]` Judgment

Senior-designer defaults written for this skill: default scales and durations, container
rules, form patterns, the severity scale, conflict resolutions. They are reasoned, not
evidenced. Override freely when the project's evidence says otherwise.

## Not covered by any source here

Brand strategy and logo design, illustration, native-platform deep dives (watchOS, TV,
automotive), voice UI, game UI, data-visualisation craft (use the `dataviz` skill), and
user research methods. Say so rather than improvising authority.
