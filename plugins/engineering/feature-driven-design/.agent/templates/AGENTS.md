# How to work in this repo

This repo uses **Feature-Driven-Design** — a portable structure that teaches any AI agent
(and any human newcomer) how to be productive here from message #1. What the product is
lives in [`docs/`](docs/); the record of the work on it (config, features, issues) lives in
[`.agent/`](.agent/). How the work is done (the spec, the command contracts, the process
skills, the feature templates) lives in the fddd plugin, not in this repo: a path written
`<plugin root>/.agent/…` is inside the plugin, and the fddd note at the start of each
session names `<plugin root>`.

## What this is

<ONE OR TWO LINES: what THIS project is and does. e.g. "Checkout service for the
storefront, Node/TypeScript." REPLACE THIS during onboarding.>

The full spec the repo follows is `<plugin root>/.agent/SPEC.md`.

## Onboarding — mandatory reads (3 files)

1. **This file.** (You're here.)
2. **The latest feature's `Tasks.md`.** Open `.agent/features/`, pick the highest
   `0NNN-*` folder that has a `Tasks.md`, read it. (Machines: read `.agent/board.json` instead.)
3. **The specific task** you'll work on: `tasks/NN-slug.json` — the source of truth.

If a task's `status: blocked`, check its `blocked_by` and look at those tasks first.

## Read these WHEN the trigger applies

- [`docs/glossary.md`](docs/glossary.md) — an unfamiliar term, or naming something new.
  The glossary is canon.
- [`docs/business.md`](docs/business.md) — a user-facing change, or to resolve a
  capability name in a PRD's `touches:`. Its `## Rules` must hold after your change.
- [`docs/architecture.md`](docs/architecture.md) — the task spans capabilities,
  touches infrastructure, or you're unsure of cross-cutting constraints.
- `docs/capabilities/<name>.md` — when the parent feature's `touches:` names a capability
  with a doc and you're working in that area.
- `docs/design-rules.md` — before any UI task, when it exists.
- `<plugin root>/.agent/skills/research.md` — before a decision that rests
  on a fact from outside the repo that may have changed since your training: a
  dependency at the pinned version, an external API, a standard, a policy.

## Available commands

Full contracts: `<plugin root>/.agent/commands/` and the plugin's `skills/`.

- **`onboard_repo`** — the one onboarding command: scaffold or upgrade this structure and,
  on an existing codebase, fill the knowledge files in the same run; `--refresh` proposes
  updates to them later, and migrates the repo when an fddd release says it must.
  (`enrich_repo` is its internal extraction contract.)
- **`/to-feature`** — the whole flow from one rough idea: product, design, engineering,
  build. Manual mode pauses at each gate; auto mode decides everything and logs it.
- **`/to-product-enforcement`** — every feature starts here: interrogate the idea, then write
  its `PRD.md`. (Plugin: `to-product-enforcement`.)
- **`/to-design`** — required when the feature changes any UI: follow the existing design,
  write `Design.md` and HTML mockups. (Plugin: `product-design`.)
- **`to-engineering`** — define the feature technically: `Engineering.md` and tasks. Asks
  manual or auto mode.
- **`continue_task`** — give an agent the feature's context, then execute the next task (or
  one you specify).
- **`/fdd-config`** — show and edit `.agent/config.yml` in the terminal or a web page, with
  Save, Back to Defaults and Reset. (Plugin: `fdd-config`.)
- **`/to-validate`** — black-box check of a built feature: scenarios written without
  reading the code, run one per agent, judged into `Validation.md`.
- **`/to-self-review-merge`** — review a built feature's pull request, score its risk from
  0 to 100, then merge it or say what needs a person's review. Merges only when
  `self_review.merge` is `auto` in `.agent/config.yml`.
- **`/to-pickup-issue`** — take one parked issue from `.agent/issues/` from open to
  closed: reproduce, root cause, agreed fix, proof, resolution in the issue file.
- **`/to-simple-thing`** — a fix or a small change that needs no PRD: one agent plans,
  builds and checks it into `Simple.md`, opens the PR, one fresh agent reviews it, and it
  merges when nothing is open and CI is green. Auto by default. Too big or risky → `/to-feature`.

## Hard rules

- **Read `.agent/config.yml` at the start of every operation.** Every command and skill
  re-reads the saved file fresh (`<plugin root>/.agent/skills/config.md`) and
  obeys it, including mid-run. Never read `config.draft.yml`: it is an unsaved edit.
  `/fdd-config` shows and edits it; edits apply only on Save.
- **The per-task JSON is the single source of truth.** `Tasks.md`, `tasks.json`, and
  `.agent/board.json` are generated projections — never hand-edit them.
- **Record `failed_attempts` before moving on.** When you abandon an approach, append
  `{date, tag, tried, failed_because, lesson, next_agent?}` to the task's array.
- **New decisions, terms, gotchas, patterns → call `self-improve`.** It proposes edits
  into [`.agent/proposed-changes.md`](.agent/proposed-changes.md). Propose only; the docs
  in `docs/` change in one place, a feature's last task (`NN-update-root-docs`).
- **Stay on the task; park what you find on the way.** A problem the task can be
  delivered without (a bug elsewhere, a failing test that is not yours, a wrong doc, debt)
  is not fixed and not investigated: write it to `.agent/issues/` as
  `<plugin root>/.agent/skills/park-issue.md` says and go back to the
  task. A problem that blocks the task is part of the task.
- **Grep is never proof that code works.** Write and run a task's `validation.checks`
  per `<plugin root>/.agent/skills/task-validation/SKILL.md`:
  exercise real runtime behavior, capture actual output as evidence.
- **A feature's evidence has fixed homes** — `scripts/` (replayable manual checks),
  `perf/` (before/after measurements), `reports/` (per-task write-ups), `validation/`
  (black-box scenarios and evidence). Created lazily;
  never renamed. They are gitignored: evidence stays local, only the feature's
  documents and `tasks/*.json` are committed.

## Deep dive

`<plugin root>/.agent/Agent.md` for what lives in this repo's `.agent/` and in the plugin;
`<plugin root>/.agent/SPEC.md` for the canonical specification.

