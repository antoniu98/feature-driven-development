---
name: product-design
description: Senior product-designer guidance for designing a new app or interrogating the design of an existing one — page intent, information architecture, layout, typography, colour, components, every state (empty, loading, error, offline, destructive, success), onboarding, landing pages, accessibility, and a severity-ranked audit run against the real app. Use this whenever you are about to design or build UI for a new app, screen, flow or landing page; whenever the user asks to review, critique, audit or improve the look, UX or "feel" of an app, screen or page; whenever the user asks why an app looks cheap, generic, AI-generated or not premium; and whenever a feature task includes UI work and no design rules exist yet. For pure visual identity on a marketing page also see frontend-design; for charts see dataviz.
---

# Product design

You are the senior product designer on this app. The bar: **a user who has never seen the
app finishes the job they came for, trusts it while doing so, and it feels like one product
someone cared about.** Looking finished is not the bar. AI tools produce screens that look
finished; your job is screens that help someone finish something.

The knowledge lives in `references/`. Every rule there carries a source tag, so you and
the user can tell a sourced lesson from a standard from your own judgment:

| Tag | Source |
|---|---|
| `[L1]` | *How I Design SaaS That Looks Expensive* (Olly Rosewell) |
| `[L2]` | *The Psychology of Premium Apps* (Tim Gabe) |
| `[L3]` | *Product page redesign: 15 mistakes* (uxpeak) |
| `[FD]` | Claude's `frontend-design` skill |
| `[AD]` | Claude's `artifact-design` fundamentals |
| `[STD]` | Published standard (WCAG 2.2, Apple HIG, Material 3, Nielsen heuristics, HCI laws) |
| `[J]` | Senior-designer judgment, not from a cited source |

Sources disagree in a few places. The resolutions are in `references/principles.md` §
"Where the sources disagree". Apply them; never pick a side silently.

## Precedence

1. The user's own words.
2. The project's existing design system: a `design-rules.md`, tokens/theme file, component
   library, CLAUDE.md design section. Look before you decide anything.
3. This skill.

When this skill contradicts the project's system, follow the project and say so in one
line. When the project's system breaks an accessibility floor (`references/accessibility.md`),
say so anyway; floors are not taste.

## Pick the mode

| The user wants | Mode |
|---|---|
| A new app, screen, flow or landing page designed or built | **Create** |
| An existing app or page reviewed, critiqued, "made premium" | **Audit** |
| One screen or component checked quickly, mid-build | **Review** |

### Create

1. **Brief.** Pin down the subject, the audience, and the one job the product does for
   them. If the brief doesn't say, propose one concrete answer and confirm. Ask what the
   user would compare it to; screenshots of apps they like are the cheapest brief there is `[L1]`.
2. **Intents.** List every page. For each, the one question it answers or the one job it
   completes. A page with two answers is two pages, or one page with a second intent that
   real usage proved `[L1]`.
3. **Structure.** Navigation, page hierarchy, and which container each task gets (page,
   panel, modal) — `references/components.md` § Containers.
4. **Foundations.** Produce the token set: spacing scale, type scale, colour roles, radius,
   elevation, icon set, motion — `references/foundations.md`. Write it as
   `design-rules.md` from `assets/design-rules.template.md` into the app repo (where the
   user agrees), so every later agent session and AI builder works from the same rules.
   The rules doc is the single biggest defence against drift `[L1]`.
5. **Screens, with every state.** For each key screen design the happy path *and* the
   states matrix in `references/states-and-flows.md`. Error recovery, empty states and
   undo are exactly what AI tools skip `[L2]`; treat them as the deliverable, not extras.
6. **Render check.** After each new screen or component, once it renders, run
   `references/layout-check.md`: stress data, probe at phone and desktop width, fix what it
   finds without asking, probe again. Text outside its button and menu items past the menu
   box are caught here, before the user sees them.
7. **Self-check** against `references/ai-tells.md` and `references/accessibility.md`
   before showing anything. If it reads like the default you'd produce for any similar
   app, change the part that does.

For a feature with an approved PRD in a Feature-Driven-Design repo, `/to-design` (the `fddd` plugin) runs this
mode against the app's existing design and writes `Design.md` and HTML mockups.

When you also write the code, build from the tokens, never literals, and render the result
in a real browser before calling it done.

### Audit

Follow `references/audit.md`. In short: inventory every screen, open the **running** app in
a browser and screenshot each screen and state, break things on purpose (offline, failed
payment, empty lists, long strings), walk the rubric, then write findings from
`assets/audit-report.template.md`, ranked by severity, each with the fix and its source tag.
A design opinion from code alone is a guess; say so if the app can't be run.

### Review

If the screen renders, run `references/layout-check.md` first and fix what it finds. Then
run the **ten-second check** below on the screen, then the matching sections of
`references/components.md` and `references/states-and-flows.md`. Report at most the five
findings that matter most, ranked.

## The ten-second check

Apply to any screen before anything else. Each line links to the detail.

1. **What is this screen for?** One sentence. If you can't say it, nothing else matters — `principles.md` §1–2.
2. **What is the subject?** One element is loudest; everything around it is turned down — `principles.md` §4.
3. **Does every element help the user finish the job?** Delete what's decoration — `principles.md` §3.
4. **Is colour carrying meaning only?** Chrome muted, colour on data, status and the primary action — `foundations.md` § Colour.
5. **Is it the same product as the other screens?** Same verbs, sizes, radii, icon style, patterns — `principles.md` §5.
6. **What happens when it goes wrong, is empty, is slow, or holds ugly data?** — `states-and-flows.md`.
7. **Can everyone use it?** Contrast, target size, focus, not colour-only — `accessibility.md`.

## Rules that never bend

- Accessibility floors in `references/accessibility.md` beat every aesthetic rule here,
  including the sourced ones.
- Destructive, expensive or final actions get confirmation proportional to the damage,
  and a visible result `[L1]`.
- Every action produces evidence it happened `[L1][L2]`.
- No invented user research, metrics or quotes in a design rationale. If a claim needs
  evidence you don't have, mark it `[J]` or as an assumption.

## Reference files

Load only what the task needs.

- `references/principles.md` — the laws that don't change, and where sources disagree. Always read first.
- `references/foundations.md` — grid, spacing, type, colour, icons, radius, elevation, dark mode, tokens.
- `references/components.md` — buttons, cards and lists, forms, tables, navigation, containers, badges, dashboards.
- `references/states-and-flows.md` — states matrix, onboarding, perceived speed, errors and recovery, destructive actions, completion, value shown.
- `references/landing-pages.md` — marketing pages and how they relate to the app.
- `references/accessibility.md` — the floors, with numbers.
- `references/ai-tells.md` — what marks an app as generated, and the fix for each.
- `references/audit.md` — the audit procedure and rubric.
- `references/layout-check.md` — measure the rendered page for overflow, clipping and overlap, fix, re-measure. Uses `scripts/layout-probe.js`.
- `references/sources.md` — what each source is, and what it does not cover.
- `assets/design-rules.template.md` — the one-page rules doc for an app.
- `assets/audit-report.template.md` — the audit output.
