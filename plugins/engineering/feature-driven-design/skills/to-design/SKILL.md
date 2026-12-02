---
name: to-design
manual_only: true
disable-model-invocation: true
argument-hint: "[<0NNN-slug> | <feature folder>]"
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-design or names this skill by name. Never trigger it automatically from a feature request or a request for a design. When explicitly invoked, it designs a feature from its approved PRD: follows the app's existing design, writes Design.md and openable HTML mockups, and iterates until the user approves."
---

# `to-design`

Turn an approved PRD into a design the user can see and judge before anything is built.
The feature must feel like the same product as the rest of the app.

User arguments (may be empty): $ARGUMENTS

**Invocation:** on demand only, via `/to-design`. If you are reading this without the user
having explicitly asked for it, stop and handle their request normally.

Design knowledge comes from the `product-design` skill, which ships inside this plugin at
`${CLAUDE_SKILL_DIR}/../product-design/`. Read its `SKILL.md` first; `references/`,
`assets/` and `scripts/` below are in that directory. Every other path below is in the
target repo, the current working directory.

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`${CLAUDE_SKILL_DIR}/../../.agent/skills/config.md` says, and obey it. Never read the
`.agent/config.draft.yml` draft.

## 1. Check the gate

1. Resolve the feature folder: the argument, else the highest `.agent/features/0NNN-*`.
2. Refuse unless its `PRD.md` has `status: approved`. Point the user at
   `/to-product-enforcement` when no PRD exists.
3. If the PRD says `design: none`, stop and name `/to-engineering` as the next step.
4. If `Design.md` exists, this is a revision: update it and the mockups in place, and set
   `status: draft` so it needs approving again.

## 2. Find the existing design

From the `product-design` skill, read `references/states-and-flows.md`, `components.md`,
`accessibility.md` and `ai-tells.md`. Then look for the app's design, in this order:

1. `docs/design-rules.md` (or another `design-rules.md`), a tokens or theme file, the
   component library
2. a design section in `AGENTS.md` or `CLAUDE.md`
3. `Design.md` and `mockups/` in earlier features
4. the running app or its code: real screens, spacing, type, colour, copy tone

When a design exists, follow it. A pattern it doesn't cover may be added; list each one in
`Design.md`. When the app breaks an accessibility floor, follow the floor and say so.

When the design leans on something outside the repo that may have changed since your
training, check it as `${CLAUDE_SKILL_DIR}/../../.agent/skills/research.md` says: the
component library at the version the app installs, the current version of an
accessibility standard or platform guideline the PRD names.

When no design exists, read `references/foundations.md` and write `design-rules.md` from
`assets/design-rules.template.md` into the feature folder. The feature's last task promotes
it to `docs/design-rules.md`.

## 3. Write `Design.md`

Fill `${CLAUDE_SKILL_DIR}/../../.agent/features/templates/DESIGN.md` into the feature folder with `status: draft`.
Every screen traces to the PRD's US, FR and AC ids, and every Must story's flow appears.
The PRD fixes what and why; this file fixes what the user sees. Leave implementation to
`/to-engineering`.

If the PRD turns out wrong or incomplete, stop and tell the user. Never change its meaning
here.

## 4. Build the mockups

Write `mockups/NN-<screen>.html`, one per screen, into the feature folder:

- self-contained: inline CSS and JS, no network, opens from disk
- built from the app's real tokens and components, so it matches what ships: every CSS
  rule is either copied from the app or listed under `## New patterns`
- realistic data, never lorem ipsum
- every state from `Design.md` reachable on the page, by a small state switcher outside
  the design, marked `data-probe-ignore`, with one extra "stress data" state (200-character
  names, long words, maximum list and menu sizes)
- works with scripts off: the state switcher and the states are plain HTML and CSS (radio
  inputs and `:checked`, or `:target`), with the first state showing by default. Script
  may add behaviour on top, never decide what shows. File previews, PR viewers and mail
  clients often open HTML with scripts disabled; a switcher that needs a script then shows
  every state at once, dialogs stacked over the page
- usable at desktop and phone width: every control a click can reach

Serve the mockups from a local server with caching off, so their scripts run and edits
show. After each mockup renders, run `references/layout-check.md` from the `product-design`
skill on every state, stress state included, at desktop and phone width, and fix what it
finds without asking. Then open a copy of each mockup with every `<script>` removed:
the first state alone shows, the probe reports no `covered` or `stacked-dialogs`, and
each switcher option still changes the state. Delete the copy afterwards. Then check it
against `ai-tells.md` and `accessibility.md` before showing it. Tell the user in one
line what the layout check found and fixed.

### Small features

When the PRD says `size: small`, the same steps apply with less output:

- `Design.md` lists each screen and state that changes, with its ids, and any new
  pattern. Leave out sections that would only repeat the existing design.
- One mockup per changed screen. A screen the feature does not change gets none.

## 5. Iterate with the user

Give the user the mockup paths and a short summary: what follows the existing design, what
is new, and each decision you want them to check. Change what they ask until they are
satisfied. Only the user sets `status: approved` and `approved_at`. The one exception is
an auto run of `/to-feature`, where `${CLAUDE_SKILL_DIR}/../../.agent/skills/auto-mode.md` says who judges and
approves.

Next step once approved: `/to-engineering`.
