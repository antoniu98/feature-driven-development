# Auditing an existing app

An audit judges what users see, so it runs against the **running** app. Reading components
in code finds token drift; it can't tell you a screen is confusing. If the app can't be run,
say so up front and label every finding "from code, unverified".

## 1. Scope and context

- What the product is, who uses it, the core job. Ask if not obvious from README, routes and
  copy.
- The project's own design system, if any (`design-rules.md`, tokens, component library).
  Findings are judged against it first, this skill second (`SKILL.md` § Precedence).
- Which flows matter most. Default: sign-up/onboarding, the core job end to end, settings,
  billing, anything destructive.

## 2. Inventory

List every screen (from the router, nav and links) and every major state. This list is the
audit's checklist and its coverage claim; screens not visited are listed as not covered.

## 3. Capture

Open the app in a real browser (Playwright CLI headless, the built-in browser or
Claude-in-Chrome; for mobile apps, the simulator). For each screen:

- Screenshot at desktop and phone width (≈ 1280 and 375), light and dark if supported.
- Walk the core flow as a new user would, start to finish. Note every hesitation point.
- **Break it on purpose** `[L2]`: go offline mid-flow, submit invalid and empty forms, fail a
  payment in test mode, empty every list, paste a 200-character name, load with slow network.
- **Use it for a while** like a real user and note every place it stops feeling like the
  same product `[L2]`.
- Tab through with the keyboard only.
- Run `layout-check.md`'s probe on each screen and state at both widths. In an audit it only
  reports: list what it finds as findings, never fix the app.

Don't log in with real credentials or modify real data without asking; use test accounts and
seed data.

Save screenshots next to the report (e.g. `design-audit/<screen>-<state>.png`) so findings
can reference them.

## 4. Walk the rubric

Per screen, then across screens. Each line points to the rule.

**Intent and structure**
- [ ] The screen's one job is obvious in seconds (`principles.md` §1–2)
- [ ] Nothing on it serves another page's job (no repeated KPI cards) (§2)
- [ ] Container fits content (page / panel / modal) (`components.md` § Containers)

**Hierarchy and restraint**
- [ ] One clear subject; one primary action (`principles.md` §4, `components.md` § Buttons)
- [ ] Button tiers encode importance
- [ ] Every element earns its place (§3)
- [ ] Dense lists/cards compressed: overflow menu, icons, one key number (`components.md` § Cards)

**Foundations**
- [ ] One grid, consistent margins, centred labels (`foundations.md` § Grid)
- [ ] One spacing scale; grouping by proximity (§ Spacing)
- [ ] One family, fixed type scale, balanced title, readable body (§ Typography)
- [ ] Diagram, chart and SVG labels render ≥ 12 px at desktop and phone width (§ Typography)
- [ ] Layout probe clean at 1280, 375 and 320 px with stress data: no text outside its box, nothing past its parent, no sideways page scroll (`layout-check.md`)
- [ ] Muted chrome, colour on data/status/primary, one encoding per dimension (§ Colour)
- [ ] One icon set and style, no emoji UI, icons legible over imagery (§ Icons)
- [ ] One radius language, subtle dividers, elevation by role (§ Radius, § Elevation)
- [ ] Motion only where it informs; reduced motion honoured (§ Motion)

**States** (`states-and-flows.md`)
- [ ] Every applicable row of the states matrix exists and is designed
- [ ] Each step answers: what happened, can I undo, what next
- [ ] Loading shows something immediately
- [ ] Errors say what and how to fix, with the action at hand
- [ ] Destructive actions confirm proportionally, name the object, show the result, offer undo
- [ ] Completion is visible
- [ ] Onboarding is progressive, with one obvious first step and a finish line

**Whole product**
- [ ] Same verb per action everywhere; toasts echo button verbs (`principles.md` §5)
- [ ] Same situation, same pattern across screens
- [ ] Landing page and app share one visual system (`landing-pages.md`)

**Content pages** (docs, lessons, reports, articles — the core job is reading)
- [ ] Reading width ≈ 65–75 characters; body 16 px+, line height 1.4–1.6 (`foundations.md` § Grid, § Typography)
- [ ] A long page (> ~5 screens) has a way back to its contents from deep in the page `[J]`
- [ ] Diagrams the text depends on are legible at phone width, not decorative thumbnails `[J]`
- [ ] Tables and code scroll inside their own box, never the page (`accessibility.md` § Text and layout)

**Accessibility** (`accessibility.md`)
- [ ] Contrast 4.5 : 1 text / 3 : 1 UI in both themes
- [ ] Not colour-only
- [ ] Targets ≥ 24 px web, 44 pt iOS, 48 dp Android
- [ ] Full keyboard path with visible focus
- [ ] Names on icon buttons and fields; link text says where it goes; status announced
- [ ] 200 % zoom and 320 px reflow

**Generated look** (`ai-tells.md`)
- [ ] None of the listed tells present

## 5. Severity

| Severity | Meaning | Example |
|---|---|---|
| **Blocker** | Users can't complete the core job, lose data, or are excluded (accessibility floor broken on a core path) | Delete with no confirm and no undo; form error that clears input; 2.8 : 1 body text |
| **Major** | Users can complete it but hesitate, err, or distrust it | No loading feedback; Delete vs Remove for one action; rating far from title |
| **Minor** | Felt but not blocking; erodes the premium feel | Mixed icon styles; heavy dividers; off-grid elements |
| **Polish** | Craft upgrades beyond fixing | Preset quantities; value tracker; sticky action area |

Rank by severity, then by how many screens or users each affects. Group repeated findings
into one finding with a list of locations: "inconsistent verb (6 screens)" not six findings.

## 6. Write the report

Use `assets/audit-report.template.md`. Every finding states: where (screen + screenshot),
what's wrong in user terms, why it matters, the fix, effort (S / M / L), and the source tag
of the rule it breaks. Lead with the top five; a 60-item flat list gets ignored.

End with what wasn't covered and what was judged from code only.

If the project has no `design-rules.md`, the last recommendation is to create one from the
audit's findings (`assets/design-rules.template.md`), so fixes don't drift back `[L1]`.
